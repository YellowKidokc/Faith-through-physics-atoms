-- Theophysics pilot: canon graph, corpus graph, and link proposals.
-- NOTE: This pilot migration uses VECTOR(384) when pgvector is available and
-- falls back to JSONB otherwise. Production deployments should install pgvector
-- and re-run the migration to get native vector indexes.

DO $$
BEGIN
    CREATE EXTENSION IF NOT EXISTS vector;
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'pgvector extension not available; using JSONB fallback for embeddings';
END $$;

-- Canon graph: typed nodes. Class-specific fields live in payload JSONB.
CREATE TABLE canon_nodes (
    id TEXT PRIMARY KEY,
    node_class TEXT NOT NULL CHECK (node_class IN ('work', 'claim', 'receipt', 'testimony', 'crossing', 'block')),
    title TEXT NOT NULL,
    aliases TEXT[] NOT NULL DEFAULT '{}',
    layer TEXT NOT NULL CHECK (layer IN ('physics', 'information', 'consciousness', 'theology')),
    grade TEXT NOT NULL CHECK (grade IN ('C0', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6')),
    status TEXT NOT NULL CHECK (status IN ('unread', 'read', 'canonized', 'disputed', 'blocked', 'retired', 'source_material')),
    created DATE NOT NULL,
    last_updated DATE NOT NULL,
    sources TEXT[] NOT NULL DEFAULT '{}',
    corpus_refs TEXT[] NOT NULL DEFAULT '{}',
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    source_file TEXT,
    content_hash TEXT NOT NULL,
    inserted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_canon_nodes_class ON canon_nodes(node_class);
CREATE INDEX idx_canon_nodes_status ON canon_nodes(status);
CREATE INDEX idx_canon_nodes_layer ON canon_nodes(layer);

-- Canon graph: typed edges.
CREATE TABLE canon_edges (
    id TEXT PRIMARY KEY,
    edge_type TEXT NOT NULL CHECK (edge_type IN ('derives', 'supports', 'challenges', 'assumes', 'weaves_to', 'crosses', 'grades', 'contradicts', 'quotes', 'formalizes', 'analogous_to')),
    from_node TEXT NOT NULL REFERENCES canon_nodes(id) ON DELETE CASCADE,
    to_node TEXT NOT NULL REFERENCES canon_nodes(id) ON DELETE CASCADE,
    contract_ref TEXT,
    confidence REAL,
    open BOOLEAN DEFAULT FALSE,
    source_file TEXT,
    inserted_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_canon_edges_from ON canon_edges(from_node);
CREATE INDEX idx_canon_edges_to ON canon_edges(to_node);
CREATE INDEX idx_canon_edges_type ON canon_edges(edge_type);

-- Change feed for canon deltas.
CREATE OR REPLACE FUNCTION notify_canon_delta() RETURNS TRIGGER AS $$
BEGIN
    PERFORM pg_notify(
        'canon_delta',
        json_build_object(
            'table', TG_TABLE_NAME,
            'op', TG_OP,
            'id', COALESCE(NEW.id, OLD.id)
        )::text
    );
    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER canon_nodes_delta
    AFTER INSERT OR UPDATE OR DELETE ON canon_nodes
    FOR EACH ROW EXECUTE FUNCTION notify_canon_delta();

CREATE TRIGGER canon_edges_delta
    AFTER INSERT OR UPDATE OR DELETE ON canon_edges
    FOR EACH ROW EXECUTE FUNCTION notify_canon_delta();

-- Corpus graph: free-form entities extracted automatically.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_type WHERE typname = 'vector') THEN
        EXECUTE 'CREATE TABLE corpus_entities (
            id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
            label TEXT NOT NULL,
            kind TEXT NOT NULL,
            source_file TEXT NOT NULL,
            embedding VECTOR(384),
            extracted_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )';
    ELSE
        EXECUTE 'CREATE TABLE corpus_entities (
            id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
            label TEXT NOT NULL,
            kind TEXT NOT NULL,
            source_file TEXT NOT NULL,
            embedding JSONB,
            extracted_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )';
    END IF;
END $$;

CREATE INDEX idx_corpus_entities_label ON corpus_entities(label);
CREATE INDEX idx_corpus_entities_kind ON corpus_entities(kind);

-- Corpus graph: SPO triples.
CREATE TABLE corpus_triples (
    id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    subject TEXT NOT NULL,
    predicate TEXT NOT NULL,
    object TEXT NOT NULL,
    source_file TEXT NOT NULL,
    confidence REAL,
    extracted_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_corpus_triples_spo ON corpus_triples(subject, predicate, object);

-- Corpus graph: chunks with embeddings.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_type WHERE typname = 'vector') THEN
        EXECUTE 'CREATE TABLE corpus_chunks (
            id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
            source_file TEXT NOT NULL,
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            embedding VECTOR(384),
            UNIQUE(source_file, chunk_index)
        )';
    ELSE
        EXECUTE 'CREATE TABLE corpus_chunks (
            id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
            source_file TEXT NOT NULL,
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            embedding JSONB,
            UNIQUE(source_file, chunk_index)
        )';
    END IF;
END $$;

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_type WHERE typname = 'vector') THEN
        EXECUTE 'CREATE INDEX idx_corpus_chunks_embedding ON corpus_chunks USING ivfflat (embedding vector_cosine_ops)';
    ELSE
        EXECUTE 'CREATE INDEX idx_corpus_chunks_source ON corpus_chunks(source_file)';
    END IF;
END $$;

-- Bridge: proposals from corpus entities to canon nodes. Never auto-promoted.
CREATE TABLE link_proposals (
    id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    canon_node_id TEXT NOT NULL REFERENCES canon_nodes(id) ON DELETE CASCADE,
    corpus_entity_id TEXT NOT NULL REFERENCES corpus_entities(id) ON DELETE CASCADE,
    score REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'rejected')),
    proposed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    decided_at TIMESTAMPTZ,
    UNIQUE(canon_node_id, corpus_entity_id)
);

CREATE INDEX idx_link_proposals_node ON link_proposals(canon_node_id);
CREATE INDEX idx_link_proposals_entity ON link_proposals(corpus_entity_id);

-- Sync state for CocoIndex / external consumers.
CREATE TABLE sync_state (
    key TEXT PRIMARY KEY,
    value JSONB NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
