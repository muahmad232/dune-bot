"""
Dune Chatbot — Wiki Scraper
Scrapes dune.fandom.com via the MediaWiki API.

Strategy:
  1. Fetch all category names (list=allcategories)
  2. Filter to lore-relevant categories (skip fan discussions, talk pages, etc.)
  3. For each category, paginate through members (list=categorymembers)
  4. Deduplicate page_ids across categories
  5. Fetch each page's wikitext (action=parse&prop=wikitext) 
  6. Clean wikitext with mwparserfromhell → plain prose + section headers
  7. Yield structured page dicts for the chunker

Rate limiting: 1 req/sec with exponential backoff on 429/503.
Resume support: checks ingestion_log before fetching pages.
"""

from __future__ import annotations

import asyncio
import logging
import re
import time
from dataclasses import dataclass, field
from typing import AsyncIterator

import aiohttp
import mwparserfromhell
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

logger = logging.getLogger(__name__)

WIKI_API = "https://dune.fandom.com/api.php"

# ── Category filtering ────────────────────────────────────────
# These prefixes/substrings indicate NON-lore categories to skip.
# Fandom wikis have many meta/discussion/maintenance categories.
_SKIP_CATEGORY_PATTERNS = re.compile(
    r"(talk|discussion|forum|blog|user|template|help|policy|community"
    r"|maintenance|stub|delete|candidates|wikia|fandom|admin|project"
    r"|category redirect|hidden|navbox|infobox|image|file|media)",
    re.IGNORECASE,
)

# ──────────────────────────────────────────────────────────────

@dataclass
class WikiPage:
    """A single scraped and cleaned wiki page, ready for chunking."""
    page_id: int
    title: str
    url: str
    categories: list[str]
    sections: list[dict]   # [{"heading": str | None, "text": str}, ...]
    raw_wikilinks: list[str]  # [[linked page titles]] for cross-linking


@dataclass
class ScraperStats:
    categories_fetched: int = 0
    pages_discovered: int = 0
    pages_skipped: int = 0     # already in ingestion_log
    pages_fetched: int = 0
    pages_failed: int = 0
    pages_empty: int = 0


class WikiScraper:
    """
    Async wiki scraper with rate limiting, deduplication, and resume support.

    Usage:
        async with WikiScraper(supabase_client) as scraper:
            async for page in scraper.scrape_all():
                # pass to chunker
    """

    def __init__(
        self,
        supabase_client,
        requests_per_second: float = 1.0,
        session: aiohttp.ClientSession | None = None,
    ):
        self.db = supabase_client
        self._delay = 1.0 / max(requests_per_second, 0.1)
        self._session = session
        self._own_session = session is None
        self.stats = ScraperStats()

    async def __aenter__(self):
        if self._own_session:
            self._session = aiohttp.ClientSession(
                headers={"User-Agent": "DuneChatbot/1.0 (educational project)"},
                timeout=aiohttp.ClientTimeout(total=30),
            )
        return self

    async def __aexit__(self, *args):
        if self._own_session and self._session:
            await self._session.close()

    # ──────────────────────────────────────────────────────────
    # Public: main scrape generator
    # ──────────────────────────────────────────────────────────

    async def scrape_all(self) -> AsyncIterator[WikiPage]:
        """
        Full scrape pipeline.
        Yields WikiPage objects ready for chunking.
        """
        logger.info("Fetching all wiki categories...")
        categories = await self._fetch_all_categories()
        lore_categories = [c for c in categories if not _SKIP_CATEGORY_PATTERNS.search(c)]
        self.stats.categories_fetched = len(lore_categories)
        logger.info(
            f"Found {len(categories)} total categories, "
            f"{len(lore_categories)} lore-relevant after filtering."
        )

        # Build deduplicated set of page_ids with their categories
        page_category_map: dict[int, tuple[str, list[str]]] = {}  # page_id → (title, [cats])

        for category in lore_categories:
            members = await self._fetch_category_members(category)
            for member in members:
                pid = member["pageid"]
                title = member["title"]
                if pid in page_category_map:
                    page_category_map[pid][1].append(category)
                else:
                    page_category_map[pid] = (title, [category])

        self.stats.pages_discovered = len(page_category_map)
        logger.info(f"Discovered {self.stats.pages_discovered} unique pages across all categories.")

        # Check ingestion_log to skip already-processed pages
        already_done = await self._get_ingested_page_ids()
        pages_to_fetch = {
            pid: data
            for pid, data in page_category_map.items()
            if str(pid) not in already_done
        }
        self.stats.pages_skipped = len(page_category_map) - len(pages_to_fetch)
        logger.info(
            f"Skipping {self.stats.pages_skipped} already-ingested pages. "
            f"Fetching {len(pages_to_fetch)} new pages."
        )

        # Fetch and parse each page
        for page_id, (title, categories) in pages_to_fetch.items():
            await asyncio.sleep(self._delay)  # rate limit
            try:
                page = await self._fetch_and_parse_page(page_id, title, categories)
                if page is None:
                    self.stats.pages_empty += 1
                    continue
                self.stats.pages_fetched += 1
                yield page
            except Exception as e:
                logger.error(f"Failed to fetch page {page_id} ({title!r}): {e}")
                self.stats.pages_failed += 1
                continue

        logger.info(
            f"Scrape complete. Stats: {self.stats}"
        )

    # ──────────────────────────────────────────────────────────
    # Private: API calls
    # ──────────────────────────────────────────────────────────

    @retry(
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=2, min=2, max=30),
        retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError)),
    )
    async def _api_get(self, params: dict) -> dict:
        """Raw GET request to the MediaWiki API with retry logic."""
        params.setdefault("format", "json")
        params.setdefault("origin", "*")
        assert self._session is not None, "Use as async context manager."

        async with self._session.get(WIKI_API, params=params) as resp:
            if resp.status == 429:
                retry_after = int(resp.headers.get("Retry-After", 10))
                logger.warning(f"Rate limited. Sleeping {retry_after}s.")
                await asyncio.sleep(retry_after)
                raise aiohttp.ClientError("Rate limited")
            resp.raise_for_status()
            return await resp.json()

    async def _fetch_all_categories(self) -> list[str]:
        """Return all category names on the wiki (paginated)."""
        categories: list[str] = []
        cont: dict = {}

        while True:
            params = {
                "action": "query",
                "list": "allcategories",
                "aclimit": "500",
                **cont,
            }
            data = await self._api_get(params)
            for cat in data.get("query", {}).get("allcategories", []):
                categories.append(cat["*"])

            if "continue" not in data:
                break
            cont = data["continue"]
            await asyncio.sleep(self._delay)

        return categories

    async def _fetch_category_members(self, category: str) -> list[dict]:
        """Return all page members of a category (paginated, articles only)."""
        members: list[dict] = []
        cont: dict = {}

        while True:
            params = {
                "action": "query",
                "list": "categorymembers",
                "cmtitle": f"Category:{category}",
                "cmlimit": "500",
                "cmtype": "page",   # articles only, no subcategories/files
                "cmprop": "ids|title",
                **cont,
            }
            data = await self._api_get(params)
            members.extend(data.get("query", {}).get("categorymembers", []))

            if "continue" not in data:
                break
            cont = data["continue"]
            await asyncio.sleep(self._delay)

        return members

    async def _fetch_and_parse_page(
        self,
        page_id: int,
        title: str,
        categories: list[str],
    ) -> WikiPage | None:
        """
        Fetch a page's wikitext and parse it into sections.
        Returns None if the page has no usable content.
        """
        params = {
            "action": "query",
            "pageids": str(page_id),
            "prop": "revisions",
            "rvprop": "content",
            "rvslots": "main",
            "redirects": "1",
        }
        data = await self._api_get(params)

        pages = data.get("query", {}).get("pages", {})
        page_data = pages.get(str(page_id), {})

        # Skip missing, deleted, or redirect-only pages
        if "missing" in page_data or "invalid" in page_data:
            return None

        revisions = page_data.get("revisions", [])
        if not revisions:
            return None

        wikitext = revisions[0].get("slots", {}).get("main", {}).get("*", "")
        if not wikitext or len(wikitext.strip()) < 100:
            return None

        # Skip redirect pages
        if wikitext.strip().lower().startswith("#redirect"):
            return None

        sections, wikilinks = _parse_wikitext(wikitext)

        # Skip pages with no parseable prose
        total_text = " ".join(s["text"] for s in sections)
        if len(total_text.strip()) < 200:
            return None

        url = f"https://dune.fandom.com/wiki/{title.replace(' ', '_')}"

        return WikiPage(
            page_id=page_id,
            title=title,
            url=url,
            categories=categories,
            sections=sections,
            raw_wikilinks=wikilinks,
        )

    async def _get_ingested_page_ids(self) -> set[str]:
        """Query ingestion_log for all wiki pages already marked 'done'."""
        try:
            response = (
                self.db.table("ingestion_log")
                .select("identifier")
                .eq("source", "wiki")
                .eq("status", "done")
                .execute()
            )
            return {row["identifier"] for row in (response.data or [])}
        except Exception as e:
            logger.warning(f"Could not fetch ingestion_log: {e}. Proceeding without resume.")
            return set()


# ──────────────────────────────────────────────────────────────
# Wikitext parser
# ──────────────────────────────────────────────────────────────

def _parse_wikitext(wikitext: str) -> tuple[list[dict], list[str]]:
    """
    Parse MediaWiki wikitext into a list of sections and extract wikilinks.

    Returns:
        sections: [{"heading": str | None, "text": str}, ...]
        wikilinks: [linked page title, ...]  — for cross-chunk linking
    """
    parsed = mwparserfromhell.parse(wikitext)

    # Extract all [[wikilinks]] for related chunk building
    wikilinks: list[str] = []
    for link in parsed.filter_wikilinks():
        target = str(link.title).strip()
        # Skip file/image/category links
        if ":" not in target:
            wikilinks.append(target)

    # Strip wikitext markup to plain text
    plain_text = parsed.strip_code(
        normalize=True,
        collapse=True,
        keep_template_params=False,
    )

    # Split into sections by == Heading == markers
    sections: list[dict] = []
    current_heading: str | None = None
    current_lines: list[str] = []

    for line in plain_text.splitlines():
        heading_match = re.match(r"^={2,4}\s*(.+?)\s*={2,4}$", line)
        if heading_match:
            # Save accumulated text before switching sections
            text = _clean_section_text("\n".join(current_lines))
            if text:
                sections.append({"heading": current_heading, "text": text})
            current_heading = heading_match.group(1).strip()
            current_lines = []
        else:
            current_lines.append(line)

    # Save the last section
    text = _clean_section_text("\n".join(current_lines))
    if text:
        sections.append({"heading": current_heading, "text": text})

    return sections, list(set(wikilinks))  # deduplicate wikilinks


def _clean_section_text(text: str) -> str:
    """
    Remove residual markup artifacts and normalize whitespace.
    """
    # Remove infobox / template remnants (lines that are pure punctuation or keys)
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        # Skip lines that look like template parameters: | key = value
        if re.match(r"^\|", stripped):
            continue
        # Skip lines that are just a category link residue
        if re.match(r"^Category:", stripped, re.IGNORECASE):
            continue
        lines.append(stripped)

    cleaned = " ".join(lines)
    # Collapse multiple spaces
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip()
