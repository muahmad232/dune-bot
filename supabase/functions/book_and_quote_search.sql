-- ============================================================
-- Dune Chatbot — Book Hybrid Search RPC
-- Searches book_chunks + quotes table
-- ============================================================

SET search_path TO dune_rag, public;

CREATE OR REPLACE FUNCTION book_hybrid_search(
    query_text        TEXT,
    query_embedding   VECTOR(384),
    match_count       INT     DEFAULT 10,
    rrf_k             INT     DEFAULT 60,
    -- Optional: restrict to one of the 6 Herbert books (1-6)
    filter_book       INT     DEFAULT NULL
)
RETURNS TABLE (
    id                BIGINT,
    book_title        TEXT,
    book_number       INTEGER,
    chapter           TEXT,
    chunk_text        TEXT,
    is_quote          BOOLEAN,
    related_chunk_ids BIGINT[],
    rrf_score         FLOAT
)
LANGUAGE plpgsql
STABLE
AS $$
DECLARE
    candidate_count INT := match_count * 3;
BEGIN
    RETURN QUERY
    WITH semantic AS (
        SELECT
            bc.id,
            ROW_NUMBER() OVER (ORDER BY bc.embedding <=> query_embedding) AS rank
        FROM book_chunks bc
        WHERE
            (filter_book IS NULL OR bc.book_number = filter_book)
            AND bc.embedding IS NOT NULL
        ORDER BY bc.embedding <=> query_embedding
        LIMIT candidate_count
    ),
    keyword AS (
        SELECT
            bc.id,
            ROW_NUMBER() OVER (
                ORDER BY ts_rank_cd(bc.fts, websearch_to_tsquery('english', query_text)) DESC
            ) AS rank
        FROM book_chunks bc
        WHERE
            bc.fts @@ websearch_to_tsquery('english', query_text)
            AND (filter_book IS NULL OR bc.book_number = filter_book)
        ORDER BY ts_rank_cd(bc.fts, websearch_to_tsquery('english', query_text)) DESC
        LIMIT candidate_count
    ),
    fused AS (
        SELECT
            COALESCE(s.id, k.id) AS chunk_id,
            (
                COALESCE(1.0 / (rrf_k + s.rank), 0.0) +
                COALESCE(1.0 / (rrf_k + k.rank), 0.0)
            )::FLOAT AS score
        FROM semantic s
        FULL OUTER JOIN keyword k ON s.id = k.id
        ORDER BY score DESC
        LIMIT match_count
    )
    SELECT
        bc.id,
        bc.book_title,
        bc.book_number,
        bc.chapter,
        bc.chunk_text,
        bc.is_quote,
        bc.related_chunk_ids,
        f.score AS rrf_score
    FROM fused f
    JOIN book_chunks bc ON bc.id = f.chunk_id
    ORDER BY f.score DESC;
END;
$$;


-- ============================================================
-- Dune Chatbot — Quote Search RPC
-- Semantic + keyword search over the quotes table only.
-- Called when intent classifier detects QUOTE_REQUEST.
-- ============================================================

CREATE OR REPLACE FUNCTION quote_search(
    query_text        TEXT,
    query_embedding   VECTOR(384),
    match_count       INT     DEFAULT 5,
    rrf_k             INT     DEFAULT 60,
    -- Optional: filter by speaker name (partial match)
    filter_speaker    TEXT    DEFAULT NULL,
    -- Optional: filter by book number (1-6)
    filter_book       INT     DEFAULT NULL
)
RETURNS TABLE (
    id          BIGINT,
    speaker     TEXT,
    quote_text  TEXT,
    context     TEXT,
    book_title  TEXT,
    book_number INTEGER,
    chapter     TEXT,
    rrf_score   FLOAT
)
LANGUAGE plpgsql
STABLE
AS $$
DECLARE
    candidate_count INT := match_count * 2;
BEGIN
    RETURN QUERY
    WITH semantic AS (
        SELECT
            q.id,
            ROW_NUMBER() OVER (ORDER BY q.embedding <=> query_embedding) AS rank
        FROM quotes q
        WHERE
            q.embedding IS NOT NULL
            -- Speaker filter: case-insensitive partial match
            AND (filter_speaker IS NULL
                 OR lower(q.speaker) LIKE '%' || lower(filter_speaker) || '%')
            AND (filter_book IS NULL OR q.book_number = filter_book)
        ORDER BY q.embedding <=> query_embedding
        LIMIT candidate_count
    ),
    keyword AS (
        SELECT
            q.id,
            ROW_NUMBER() OVER (
                ORDER BY ts_rank_cd(q.fts, websearch_to_tsquery('english', query_text)) DESC
            ) AS rank
        FROM quotes q
        WHERE
            q.fts @@ websearch_to_tsquery('english', query_text)
            AND (filter_speaker IS NULL
                 OR lower(q.speaker) LIKE '%' || lower(filter_speaker) || '%')
            AND (filter_book IS NULL OR q.book_number = filter_book)
        ORDER BY ts_rank_cd(q.fts, websearch_to_tsquery('english', query_text)) DESC
        LIMIT candidate_count
    ),
    fused AS (
        SELECT
            COALESCE(s.id, k.id) AS qid,
            (
                COALESCE(1.0 / (rrf_k + s.rank), 0.0) +
                COALESCE(1.0 / (rrf_k + k.rank), 0.0)
            )::FLOAT AS score
        FROM semantic s
        FULL OUTER JOIN keyword k ON s.id = k.id
        ORDER BY score DESC
        LIMIT match_count
    )
    SELECT
        q.id,
        q.speaker,
        q.quote_text,
        q.context,
        q.book_title,
        q.book_number,
        q.chapter,
        f.score AS rrf_score
    FROM fused f
    JOIN quotes q ON q.id = f.qid
    ORDER BY f.score DESC;
END;
$$;
