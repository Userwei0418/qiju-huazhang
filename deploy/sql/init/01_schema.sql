-- ============================================================================
-- 栖居华章 (Qiju Huazhang) —— 古器今居 · 咫尺东方
-- Core Database Schema: RBAC + 3D Cultural Assets + DIY Islands + Hybrid RAG/KG
-- ============================================================================

DO $$
BEGIN
    CREATE EXTENSION IF NOT EXISTS vector;
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'pgvector extension not present; using native float8[] cosine_similarity.';
END $$;

CREATE OR REPLACE FUNCTION cosine_similarity(a double precision[], b double precision[])
RETURNS double precision
LANGUAGE plpgsql IMMUTABLE AS $$
DECLARE
    dot double precision := 0.0;
    norm_a double precision := 0.0;
    norm_b double precision := 0.0;
    len int;
    i int;
BEGIN
    IF a IS NULL OR b IS NULL THEN RETURN 0.0; END IF;
    len := LEAST(array_length(a, 1), array_length(b, 1));
    IF len IS NULL OR len = 0 THEN RETURN 0.0; END IF;
    FOR i IN 1..len LOOP
        dot := dot + a[i] * b[i];
        norm_a := norm_a + a[i] * a[i];
        norm_b := norm_b + b[i] * b[i];
    END LOOP;
    IF norm_a = 0.0 OR norm_b = 0.0 THEN RETURN 0.0; END IF;
    RETURN dot / (sqrt(norm_a) * sqrt(norm_b));
END;
$$;

-- 1. User & RBAC
CREATE TABLE IF NOT EXISTS sys_user (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(64) NOT NULL UNIQUE,
    nickname VARCHAR(64) NOT NULL,
    password_hash VARCHAR(128) NOT NULL,
    salt VARCHAR(32) NOT NULL,
    role VARCHAR(24) NOT NULL DEFAULT 'USER',
    avatar_url VARCHAR(255),
    invite_code VARCHAR(24) UNIQUE,
    status SMALLINT NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. Dynasty Chronicle (千秋筑脉)
CREATE TABLE IF NOT EXISTS era_chronicle (
    id BIGSERIAL PRIMARY KEY,
    era_code VARCHAR(32) NOT NULL UNIQUE,
    era_name VARCHAR(64) NOT NULL,
    period_span VARCHAR(64) NOT NULL,
    sort_order INT NOT NULL,
    arch_summary TEXT NOT NULL,
    interior_summary TEXT NOT NULL,
    posture_mode VARCHAR(64) NOT NULL,
    signature_features JSONB NOT NULL DEFAULT '[]'::jsonb,
    preset_scene_json JSONB NOT NULL DEFAULT '{}'::jsonb
);

-- 3. Cultural 3D Artifacts & Mortise Joinery (格物解构 & 方寸筑屿资产池)
CREATE TABLE IF NOT EXISTS cultural_artifact (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(96) NOT NULL,
    category VARCHAR(32) NOT NULL, -- FURNITURE | WINDOW | ARCH_SECTION | DECOR | AI_CRAFT
    era VARCHAR(32) NOT NULL,
    school VARCHAR(48) NOT NULL,
    glb_url VARCHAR(255) NOT NULL,
    bbox_json JSONB NOT NULL DEFAULT '[0.6, 0.8, 0.6]'::jsonb,
    mountable_wall BOOLEAN NOT NULL DEFAULT FALSE,
    puzzle_locked BOOLEAN NOT NULL DEFAULT FALSE,
    summary TEXT NOT NULL,
    craft_detail TEXT NOT NULL,
    tts_monologue TEXT NOT NULL,
    mortise_parts_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    tags JSONB NOT NULL DEFAULT '[]'::jsonb,
    use_count INT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS user_unlock_record (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES sys_user(id) ON DELETE CASCADE,
    artifact_code VARCHAR(64) NOT NULL,
    unlocked_via VARCHAR(32) NOT NULL DEFAULT 'MORTISE_PUZZLE',
    unlocked_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(user_id, artifact_code)
);

-- 4. User DIY Micro-Islands & Archipelago Community (方寸筑屿 & 万家雅集)
CREATE TABLE IF NOT EXISTS user_island (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES sys_user(id) ON DELETE CASCADE,
    author_name VARCHAR(64) NOT NULL,
    title VARCHAR(128) NOT NULL,
    subtitle VARCHAR(255),
    mode VARCHAR(32) NOT NULL DEFAULT 'FLOORPLAN_CUSTOM',
    palette_code VARCHAR(32) NOT NULL DEFAULT 'tianqing',
    solar_term VARCHAR(24) NOT NULL DEFAULT '春分',
    solar_hour NUMERIC(4,2) NOT NULL DEFAULT 15.50,
    area_sqm NUMERIC(6,1) NOT NULL DEFAULT 18.5,
    forked_from_id BIGINT,
    scene_json JSONB NOT NULL,
    story_note TEXT,
    audit_status VARCHAR(24) NOT NULL DEFAULT 'PUBLISHED', -- DRAFT | PENDING | PUBLISHED | REJECTED
    like_count INT NOT NULL DEFAULT 0,
    fork_count INT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_island_status_likes ON user_island(audit_status, like_count DESC);

-- 5. Classical RAG Parent-Child Knowledge Base & 2-Hop Knowledge Graph (营造司南)
CREATE TABLE IF NOT EXISTS kb_document (
    id BIGSERIAL PRIMARY KEY,
    book_title VARCHAR(96) NOT NULL,
    author_dynasty VARCHAR(64) NOT NULL,
    chapter_name VARCHAR(96) NOT NULL,
    domain_tag VARCHAR(48) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS kb_chunk_parent (
    id BIGSERIAL PRIMARY KEY,
    doc_id BIGINT NOT NULL REFERENCES kb_document(id) ON DELETE CASCADE,
    section_title VARCHAR(128) NOT NULL,
    classical_text TEXT NOT NULL,
    vernacular_note TEXT NOT NULL,
    spatial_tags JSONB NOT NULL DEFAULT '[]'::jsonb
);

CREATE TABLE IF NOT EXISTS kb_chunk_child (
    id BIGSERIAL PRIMARY KEY,
    parent_id BIGINT NOT NULL REFERENCES kb_chunk_parent(id) ON DELETE CASCADE,
    chunk_text TEXT NOT NULL,
    keywords VARCHAR(255) NOT NULL,
    tsv tsvector GENERATED ALWAYS AS (to_tsvector('simple', coalesce(chunk_text, '') || ' ' || coalesce(keywords, ''))) STORED,
    embedding double precision[] NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_kb_child_tsv ON kb_chunk_child USING GIN(tsv);

CREATE TABLE IF NOT EXISTS kg_entity (
    id BIGSERIAL PRIMARY KEY,
    entity_key VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(96) NOT NULL,
    entity_type VARCHAR(32) NOT NULL, -- JOINERY | ARTIFACT | PRINCIPLE | BOOK | DEFECT | PALETTE | SCHOOL
    era VARCHAR(32),
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS kg_relation (
    id BIGSERIAL PRIMARY KEY,
    source_key VARCHAR(64) NOT NULL REFERENCES kg_entity(entity_key) ON DELETE CASCADE,
    target_key VARCHAR(64) NOT NULL REFERENCES kg_entity(entity_key) ON DELETE CASCADE,
    relation_type VARCHAR(48) NOT NULL,
    weight NUMERIC(3,2) NOT NULL DEFAULT 1.00
);

CREATE INDEX IF NOT EXISTS idx_kg_rel_src ON kg_relation(source_key);
CREATE INDEX IF NOT EXISTS idx_kg_rel_dst ON kg_relation(target_key);

CREATE TABLE IF NOT EXISTS kg_chunk_entity (
    parent_id BIGINT NOT NULL REFERENCES kb_chunk_parent(id) ON DELETE CASCADE,
    entity_key VARCHAR(64) NOT NULL REFERENCES kg_entity(entity_key) ON DELETE CASCADE,
    PRIMARY KEY (parent_id, entity_key)
);

-- 6. Cultural Geography & Craft School Stats (器脉万象可视化大屏)
CREATE TABLE IF NOT EXISTS regional_school_stat (
    id BIGSERIAL PRIMARY KEY,
    region_name VARCHAR(48) NOT NULL,
    province VARCHAR(32) NOT NULL,
    lng NUMERIC(8,4) NOT NULL,
    lat NUMERIC(8,4) NOT NULL,
    school_name VARCHAR(64) NOT NULL,
    heritage_count INT NOT NULL,
    representative_craft VARCHAR(128) NOT NULL,
    feature_desc TEXT NOT NULL
);

-- 7. Async AI 3D Craft Generation Tasks
CREATE TABLE IF NOT EXISTS ai_craft_task (
    id VARCHAR(64) PRIMARY KEY,
    user_id BIGINT,
    prompt TEXT NOT NULL,
    style_tag VARCHAR(48) NOT NULL DEFAULT '宋明新中式',
    status VARCHAR(24) NOT NULL DEFAULT 'SUCCEEDED',
    progress INT NOT NULL DEFAULT 100,
    result_artifact_code VARCHAR(64),
    result_glb_url VARCHAR(255),
    provider_mode VARCHAR(24) NOT NULL DEFAULT 'PREWARM_CACHE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
