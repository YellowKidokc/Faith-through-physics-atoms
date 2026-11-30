-- Revert category-level node types and edges.

-- Remove edges that use category-only edge types before narrowing the enum.
DELETE FROM canon_edges
WHERE edge_type IN (
    'paper_has_claim', 'paper_in_series', 'paper_in_domain',
    'claim_in_domain', 'series_contains', 'domain_contains',
    'framework_governs', 'topic_tagged', 'source_for'
);

-- Remove category-level nodes before narrowing the node-class enum.
DELETE FROM canon_nodes
WHERE node_class IN (
    'paper', 'source_document', 'series', 'domain', 'topic', 'framework'
);

ALTER TABLE canon_nodes
    DROP CONSTRAINT IF EXISTS canon_nodes_node_class_check,
    ADD CONSTRAINT canon_nodes_node_class_check
        CHECK (node_class IN (
            'work', 'claim', 'receipt', 'testimony', 'crossing', 'block'
        ));

ALTER TABLE canon_edges
    DROP CONSTRAINT IF EXISTS canon_edges_edge_type_check,
    ADD CONSTRAINT canon_edges_edge_type_check
        CHECK (edge_type IN (
            'derives', 'supports', 'challenges', 'assumes', 'weaves_to',
            'crosses', 'grades', 'contradicts', 'quotes', 'formalizes',
            'analogous_to'
        ));

ALTER TABLE canon_edges
    DROP CONSTRAINT IF EXISTS canon_edges_from_node_fkey,
    DROP CONSTRAINT IF EXISTS canon_edges_to_node_fkey,
    ADD CONSTRAINT canon_edges_from_node_fkey
        FOREIGN KEY (from_node) REFERENCES canon_nodes(id) ON DELETE CASCADE,
    ADD CONSTRAINT canon_edges_to_node_fkey
        FOREIGN KEY (to_node) REFERENCES canon_nodes(id) ON DELETE CASCADE;
