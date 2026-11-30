"""Tests for the canon graph query layer."""

from __future__ import annotations

import os

import pytest

from db.client import get_connection
from queries.graph import (
    get_domain_overview,
    get_paper_overview,
    get_series_overview,
    list_nodes,
)


@pytest.mark.skipif(
    os.environ.get("TP_DATABASE_URL") is None,
    reason="Postgres not configured (set TP_DATABASE_URL to run DB gates)",
)
def test_list_nodes_filters_by_class() -> None:
    """list_nodes returns paper nodes when filtered by class."""
    papers = list_nodes(node_class="paper")
    assert papers
    assert all(n.node_class == "paper" for n in papers)


@pytest.mark.skipif(
    os.environ.get("TP_DATABASE_URL") is None,
    reason="Postgres not configured (set TP_DATABASE_URL to run DB gates)",
)
def test_paper_overview_returns_linked_claims() -> None:
    """The Habermas paper overview includes its claims, series, and domain."""
    paper_id = "https://faiththruphysics.com/id/paper-habermas-ch03"
    overview = get_paper_overview(paper_id)
    assert overview["paper"] is not None
    assert overview["paper"]["node_class"] == "paper"
    assert any(c["node_class"] == "claim" for c in overview["claims"])
    assert any(s["node_class"] == "series" for s in overview["series"])
    assert any(d["node_class"] == "domain" for d in overview["domains"])


@pytest.mark.skipif(
    os.environ.get("TP_DATABASE_URL") is None,
    reason="Postgres not configured (set TP_DATABASE_URL to run DB gates)",
)
def test_series_overview_contains_papers_and_claims() -> None:
    """The Resurrection Evidence series contains the Habermas paper and its claims."""
    series_id = "https://faiththruphysics.com/id/series-resurrection-evidence"
    overview = get_series_overview(series_id)
    assert overview["series"] is not None
    assert any(p["node_class"] == "paper" for p in overview["papers"])
    assert any(c["node_class"] == "claim" for c in overview["claims"])


@pytest.mark.skipif(
    os.environ.get("TP_DATABASE_URL") is None,
    reason="Postgres not configured (set TP_DATABASE_URL to run DB gates)",
)
def test_domain_overview_contains_papers_and_claims() -> None:
    """The Historical Theology domain contains papers and claims."""
    domain_id = "https://faiththruphysics.com/id/domain-historical-theology"
    overview = get_domain_overview(domain_id)
    assert overview["domain"] is not None
    assert any(p["node_class"] == "paper" for p in overview["papers"])
    assert any(c["node_class"] == "claim" for c in overview["claims"])
