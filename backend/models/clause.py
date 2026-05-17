"""Pydantic models for clause and report data structures."""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class RiskLevel(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NEUTRAL = "neutral"


class SigningRecommendation(str, Enum):
    SIGN_AS_IS = "SIGN_AS_IS"
    NEGOTIATE_FIRST = "NEGOTIATE_FIRST"
    DO_NOT_SIGN = "DO_NOT_SIGN"


class ClauseCategory(str, Enum):
    INTELLECTUAL_PROPERTY = "intellectual_property"
    NON_COMPETE = "non_compete"
    LIABILITY = "liability"
    TERMINATION = "termination"
    PAYMENT = "payment"
    PRIVACY_DATA = "privacy_data"
    ARBITRATION = "arbitration"
    RENEWAL_AUTO = "renewal_auto"
    INDEMNIFICATION = "indemnification"
    CONFIDENTIALITY = "confidentiality"
    GOVERNING_LAW = "governing_law"
    OTHER = "other"


class Clause(BaseModel):
    clause_id: str
    title: str
    original_text: str
    plain_english: str
    category: str
    risk_level: str
    risk_score: int = Field(ge=0, le=100)
    risk_reasoning: str = ""
    red_flags: list[str] = []
    affected_rights: list[str] = []
    negotiation_tips: list[str] = []
    industry_standard: str = ""
    scenario_consequences: str = ""


class DocumentSummary(BaseModel):
    document_type: str = ""
    overall_risk_score: int = Field(ge=0, le=100, default=0)
    overall_risk_level: str = "neutral"
    executive_summary: str = ""
    top_3_concerns: list[str] = []
    signing_recommendation: str = "NEGOTIATE_FIRST"
    signing_reasoning: str = ""


class AnalysisResult(BaseModel):
    clauses: list[Clause] = []
    summary: DocumentSummary = DocumentSummary()
    risk_breakdown: dict = {}
