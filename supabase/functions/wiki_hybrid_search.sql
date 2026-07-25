-- ============================================================
-- Dune Chatbot — Wiki Hybrid Search RPC
-- Combines HNSW semantic search + GIN keyword search
-- Fused via Reciprocal Rank Fusion (RRF)
-- ============================================================

SET search_path TO dune_rag, public;

CREATE OR REPLACE FUNCTION wiki_hybrid_search(
    query_text        TEXT,
    query_embedding   VECTOR(384),
    match_count       INT     DEFAULT 10,
    rrf_k             INT     DEFAULT 60,
    -- Optional: filter to specific wiki categories
    -- e.g. ARRAY['Characters', 'Atreides']
    filter_categories TEXT[]  DEFAULT NULL
)
RETURNS TABLE (
    id                BIGINT,
    page_title        TEXT,
    section           TEXT,
    chunk_text        TEXT,
    url               TEXT,
    categories        TEXT[],
    related_chunk_ids BIGINT[],
    rrf_score         FLOAT,
    semantic_rank     INT,
    keyword_rank      INT
)
LANGUAGE plpgsql
STABLE  -- marks function as non-modifying for query planner optimization
AS $$
DECLARE
    candidate_count INT := match_count * 3; -- fetch 3× for reranker to prune
BEGIN
    RETURN QUERY
    WITH semantic AS (
        -- HNSW approximate nearest-neighbor search (cosine distance)
        SELECT
            wc.id,
            ROW_NUMBER() OVER (ORDER BY wc.embedding <=> query_embedding) AS rank
        FROM wiki_chunks wc
        WHERE
            -- Category filter: only if provided (NULL = no filter)
            (filter_categories IS NULL OR wc.categories && filter_categories)
            -- Only rows that have an embedding (skip partially ingested rows)
            AND wc.embedding IS NOT NULL
        ORDER BY wc.embedding <=> query_embedding
        LIMIT candidate_count
    ),
    keyword AS (
        -- GIN-indexed full-text search using websearch syntax
        -- websearch_to_tsquery handles natural language better than plainto_tsquery
        SELECT
            wc.id,
            ROW_NUMBER() OVER (
                ORDER BY ts_rank_cd(wc.fts, websearch_to_tsquery('english', query_text)) DESC
            ) AS rank
        FROM wiki_chunks wc
        WHERE
            wc.fts @@ websearch_to_tsquery('english', query_text)
            AND (filter_categories IS NULL OR wc.categories && filter_categories)
        ORDER BY ts_rank_cd(wc.fts, websearch_to_tsquery('english', query_text)) DESC
        LIMIT candidate_count
    ),
    fused AS (
        -- Reciprocal Rank Fusion: score = 1/(k+rank_semantic) + 1/(k+rank_keyword)
        -- Higher rrf_k = smoother blending (less sensitivity to rank 1 vs rank 2)
        SELECT
            COALESCE(s.id, k.id) AS chunk_id,
            (
                COALESCE(1.0 / (rrf_k + s.rank), 0.0) +
                COALESCE(1.0 / (rrf_k + k.rank), 0.0)
            )::FLOAT            AS score,
            s.rank::INT         AS sem_rank,
            k.rank::INT         AS kw_rank
        FROM semantic s
        FULL OUTER JOIN keyword k ON s.id = k.id
        ORDER BY score DESC
        LIMIT match_count
    )
    SELECT
        wc.id,
        wc.page_title,
        wc.section,
        wc.chunk_text,
        wc.url,
        wc.categories,
        wc.related_chunk_ids,
        f.score         AS rrf_score,
        f.sem_rank      AS semantic_rank,
        f.kw_rank       AS keyword_rank
    FROM fused f
    JOIN wiki_chunks wc ON wc.id = f.chunk_id
    ORDER BY f.score DESC;
END;
$$;
