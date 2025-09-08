from __future__ import annotations

from dataclasses import dataclass, field
from typing import TypedDict, Any, List

from langgraph.graph import add_messages
from typing_extensions import Annotated


import operator


class OverallState(TypedDict):
    # Existing research agent fields
    messages: Annotated[list, add_messages]
    search_query: Annotated[list, operator.add]
    web_research_result: Annotated[list, operator.add]
    sources_gathered: Annotated[list, operator.add]
    initial_search_query_count: int
    max_research_loops: int
    research_loop_count: int
    reasoning_model: str

    # Ad generation fields
    ad_generation_request: Any  # AdGenerationRequest
    market_context: Any  # MarketContext
    competitor_analysis: List[Any]  # List[CompetitorAnalysis]
    competitive_positioning: Any  # CompetitivePositioning
    ad_concepts: List[Any]  # List[AdConcept]
    generated_ads: List[Any]  # List[GeneratedAd]
    validation_results: List[Any]  # List[ValidationResult]

    # Enhanced market intelligence fields
    product_analysis: Any  # ProductAnalysis
    brand_analysis: Any  # BrandAnalysis
    trend_analysis: Any  # TrendAnalysis
    market_segmentation: Any  # MarketSegmentation
    audience_insights: Any  # AudienceInsights
    content_strategy: Any  # ContentStrategy
    performance_metrics: Any  # PerformanceMetrics
    risk_assessment: Any  # RiskAssessment

    # Analysis workflow tracking
    analysis_status: str
    market_analysis_completed: bool
    competitor_analysis_completed: bool
    trend_analysis_completed: bool
    positioning_analysis_completed: bool
    concept_generation_completed: bool
    ad_generation_completed: bool

    # Metadata
    generation_timestamp: Any  # datetime
    concept_count: int
    successful_generations: int
    total_generations: int
    analysis_duration: float
    error_messages: List[str]


class ReflectionState(TypedDict):
    is_sufficient: bool
    knowledge_gap: str
    follow_up_queries: Annotated[list, operator.add]
    research_loop_count: int
    number_of_ran_queries: int


class Query(TypedDict):
    query: str
    rationale: str


class QueryGenerationState(TypedDict):
    search_query: list[Query]


class WebSearchState(TypedDict):
    search_query: str
    id: str


@dataclass(kw_only=True)
class SearchStateOutput:
    running_summary: str = field(default=None)  # Final report
