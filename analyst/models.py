"""Data contracts shared by the evidence-grounded intake and its API adapter."""
from __future__ import annotations
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Evidence(StrictModel):
    document_id: str
    page: int | None = Field(default=None, ge=1)
    location: str | None = None
    quote: str = Field(min_length=1, max_length=4000)
    source: Literal['document', 'analyst'] = 'document'
    extraction: str | None = None
    confirmed_path: str | None = None


class IntakeField(StrictModel):
    path: str = Field(min_length=1, max_length=120)
    original_source_path: str | None = None
    label: str = Field(default='', max_length=160)
    value: Any = None
    state: Literal['document_supported', 'analyst_confirmed', 'unresolved', 'conflicted'] = 'unresolved'
    evidence: list[Evidence] = Field(default_factory=list, max_length=8)
    confidence: Literal['high', 'medium', 'low', 'unknown'] = 'unknown'


class FinancingSlot(StrictModel):
    instrument: str
    amount_usd: float | None = Field(default=None, gt=0, le=10_000_000_000)
    tenor_years: float | None = Field(default=None, gt=0, le=50)
    currency: str | None = None
    source_slot_index: int | None = Field(default=None, ge=0, le=5)


class Deal(StrictModel):
    name: str = Field(default='Opportunity', max_length=180)
    country: str | None = None
    sectors: list[str] = Field(default_factory=list, max_length=6)
    slots: list[FinancingSlot] = Field(default_factory=list, max_length=6)


class Question(StrictModel):
    id: str
    path: str
    original_source_path: str | None = None
    question: str = Field(max_length=800)
    options: list[str] = Field(default_factory=list, max_length=8)


class Conflict(StrictModel):
    path: str
    original_source_path: str | None = None
    description: str = Field(max_length=1200)
    evidence: list[Evidence] = Field(default_factory=list, max_length=8)


class Intake(StrictModel):
    summary: str = Field(default='', max_length=4000)
    deal: Deal = Field(default_factory=Deal)
    fields: list[IntakeField] = Field(default_factory=list, max_length=80)
    questions: list[Question] = Field(default_factory=list, max_length=30)
    conflicts: list[Conflict] = Field(default_factory=list, max_length=30)
    warnings: list[str] = Field(default_factory=list, max_length=60)
    question_batch: list[Question] = Field(default_factory=list, max_length=3)
