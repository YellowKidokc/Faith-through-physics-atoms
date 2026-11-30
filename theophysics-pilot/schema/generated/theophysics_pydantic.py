"""Pydantic validators for the Theophysics pilot LinkML schema.

Auto-generated from schema/theophysics.yaml via linkml generate json-schema,
then hand-translated to Pydantic because the local linkml pydantic generator
hit a bug with primitive range handling (see BUILD_NOTES.md).
"""

from __future__ import annotations

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, Field


LayerEnum = Literal["physics", "information", "consciousness", "theology"]
GradeEnum = Literal["C0", "C1", "C2", "C3", "C4", "C5", "C6"]
StatusEnum = Literal[
    "unread", "read", "canonized", "disputed", "blocked", "retired", "source_material"
]
EdgeTypeEnum = Literal[
    "derives",
    "supports",
    "challenges",
    "assumes",
    "weaves_to",
    "crosses",
    "grades",
    "contradicts",
    "quotes",
    "formalizes",
    "analogous_to",
    "paper_has_claim",
    "paper_in_series",
    "paper_in_domain",
    "claim_in_domain",
    "series_contains",
    "domain_contains",
    "framework_governs",
    "topic_tagged",
    "source_for",
]


class NodeBase(BaseModel):
    """Base fields shared by all canon-graph node types."""

    model_config = {"populate_by_name": True}

    class_: str = Field(alias="class")
    id: str = Field(description="Canonical URI for the node")
    title: str
    aliases: list[str] = Field(default_factory=list)
    layer: LayerEnum
    grade: GradeEnum
    status: StatusEnum
    created: date
    last_updated: date
    sources: list[str] = Field(default_factory=list)
    corpus_refs: list[str] = Field(
        default_factory=list,
        description="Optional corpus entity references; never authoritative.",
    )


class Work(NodeBase):
    class_: Literal["work"] = Field(alias="class")
    weave_slot: int | None = None
    series: str | None = None


class Claim(NodeBase):
    class_: Literal["claim"] = Field(alias="class")
    statement: str = Field(description="One sentence, atomic claim statement.")


class Receipt(NodeBase):
    class_: Literal["receipt"] = Field(alias="class")
    date_acquired: date
    location: str
    hash: str | None = None


class Testimony(NodeBase):
    class_: Literal["testimony"] = Field(alias="class")
    witness: str
    attested_date: date


class Crossing(NodeBase):
    class_: Literal["crossing"] = Field(alias="class")
    boundary: str = Field(
        description="The two layers/territories the crossing bridges."
    )


class Block(NodeBase):
    class_: Literal["block"] = Field(alias="class")
    overclaim: str = Field(description="Exact phrasing that is FORBIDDEN.")


class Paper(NodeBase):
    class_: Literal["paper"] = Field(alias="class")
    abstract: str | None = None
    publication_date: date | None = None
    doi: str | None = None
    authors: list[str] = Field(default_factory=list)


class SourceDocument(NodeBase):
    class_: Literal["source_document"] = Field(alias="class")
    document_type: str | None = None
    date_acquired: date | None = None
    location: str
    hash: str | None = None


class Series(NodeBase):
    class_: Literal["series"] = Field(alias="class")
    description: str | None = None
    scope: str | None = None


class Domain(NodeBase):
    class_: Literal["domain"] = Field(alias="class")
    description: str | None = None


class Topic(NodeBase):
    class_: Literal["topic"] = Field(alias="class")
    description: str | None = None


class Framework(NodeBase):
    class_: Literal["framework"] = Field(alias="class")
    version: str | None = None
    description: str | None = None


class Edge(BaseModel):
    id: str
    edge_type: EdgeTypeEnum
    from_node: str
    to_node: str
    contract_ref: str | None = None
    confidence: float | None = Field(
        default=None,
        description="Required for analogies; tentative by definition.",
    )
    open: bool | None = Field(
        default=None,
        description="True if the contradicts edge represents an open adversarial thread.",
    )


CanonNode = Annotated[
    Work
    | Claim
    | Receipt
    | Testimony
    | Crossing
    | Block
    | Paper
    | SourceDocument
    | Series
    | Domain
    | Topic
    | Framework,
    Field(discriminator="class_"),
]


class YellowPill(BaseModel):
    """Top-level pill format expected in markdown frontmatter."""

    model_config = {"populate_by_name": True}

    canon: CanonNode
    edges: list[Edge] = Field(default_factory=list)
