-- Expand the canon graph to include category-level node types and edges.

ALTER TABLE canon_nodes
    DROP CONSTRAINT IF EXISTS canon_nodes_node_class_check,
    ADD CONSTRAINT canon_nodes_node_class_check
        CHECK (node_class IN (
            'work', 'claim', 'receipt', 'testimony', 'crossing', 'block',
            'paper', 'source_document', 'series', 'domain', 'topic', 'framework'
        ));

ALTER TABLE canon_edges
    DROP CONSTRAINT IF EXISTS canon_edges_edge_type_check,
    ADD CONSTRAINT canon_edges_edge_type_check
        CHECK (edge_type IN (
            'derives', 'supports', 'challenges', 'assumes', 'weaves_to',
            'crosses', 'grades', 'contradicts', 'quotes', 'formalizes',
            'analogous_to', 'paper_has_claim', 'paper_in_series',
            'paper_in_domain', 'claim_in_domain', 'series_contains',
            'domain_contains', 'framework_governs', 'topic_tagged', 'source_for'
        ));

-- Drop foreign-key constraints so Flow A can insert edges in any order.
-- Integrity is enforced by the pill validator and, in production, by a
-- separate dangling-edge audit.
ALTER TABLE canon_edges
    DROP CONSTRAINT IF EXISTS canon_edges_from_node_fkey,
    DROP CONSTRAINT IF EXISTS canon_edges_to_node_fkey;
