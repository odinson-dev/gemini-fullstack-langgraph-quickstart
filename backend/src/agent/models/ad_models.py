"""
Data models for Instagram Ad Generation.

This module contains all the data structures and DTOs used throughout
the ad generation workflow, from initial requests to final outputs.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime


# Request Models
@dataclass
class AdGenerationRequest:
    """Request model for ad generation."""
    product_images: Optional[List[bytes]] = None
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    ad_count: int = 3
    brand_guidelines: Optional[str] = None
    target_audience: Optional[str] = None
    market_focus: str = "national"
    aspect_ratio: str = "1:1"

    def __post_init__(self):
        """Validate that either product_images or website_url is provided."""
        if not self.product_images and not self.website_url:
            raise ValueError("Either product_images or website_url must be provided")
        if self.product_images and self.website_url:
            raise ValueError("Cannot provide both product_images and website_url. Choose one.")


# Analysis Models
@dataclass
class ProductAnalysis:
    """Analysis results for product images."""
    product_name: str
    category: str
    target_audience: str
    price_positioning: str
    market_opportunity: str
    subcategory: Optional[str] = None
    price_range: Optional[str] = None
    market_size: Optional[str] = None
    growth_potential: Optional[str] = None
    key_features: List[str] = field(default_factory=list)
    technical_specifications: Dict[str, Any] = field(default_factory=dict)
    audience_demographics: Dict[str, Any] = field(default_factory=dict)
    audience_psychographics: List[str] = field(default_factory=list)
    unique_selling_points: List[str] = field(default_factory=list)
    competitive_advantages: List[str] = field(default_factory=list)
    visual_characteristics: Dict[str, Any] = field(default_factory=dict)
    usage_context: List[str] = field(default_factory=list)
    seasonal_demand: List[str] = field(default_factory=list)
    complementary_products: List[str] = field(default_factory=list)


@dataclass
class BrandAnalysis:
    """Analysis results for brand and website."""
    brand_name: str
    industry: str
    target_audience: str
    brand_positioning: str
    industry_segment: Optional[str] = None
    brand_voice: Optional[str] = None
    mission_statement: Optional[str] = None
    market_position: Optional[str] = None
    brand_awareness: Optional[str] = None
    customer_loyalty: Optional[str] = None
    brand_personality: List[str] = field(default_factory=list)
    audience_segments: List[str] = field(default_factory=list)
    competitors: List[str] = field(default_factory=list)
    competitor_analysis: Dict[str, Any] = field(default_factory=dict)
    brand_values: List[str] = field(default_factory=list)
    visual_identity: Dict[str, Any] = field(default_factory=dict)
    digital_presence: Dict[str, Any] = field(default_factory=dict)
    content_strategy: List[str] = field(default_factory=list)


@dataclass
class TrendData:
    """Market trend information."""
    trend: str
    impact: str
    duration: str
    description: Optional[str] = None
    relevance_score: Optional[float] = None
    adoption_rate: Optional[str] = None
    target_audience_fit: Optional[str] = None
    implementation_difficulty: Optional[str] = None
    expected_roi: Optional[str] = None


@dataclass
class TrendAnalysis:
    """Comprehensive trend analysis."""
    current_trends: List[TrendData] = field(default_factory=list)
    emerging_trends: List[TrendData] = field(default_factory=list)
    seasonal_factors: List[str] = field(default_factory=list)
    platform_specific_trends: Dict[str, List[str]] = field(default_factory=dict)
    consumer_behavior_shifts: List[str] = field(default_factory=list)
    technological_trends: List[str] = field(default_factory=list)
    regulatory_factors: List[str] = field(default_factory=list)
    economic_indicators: Dict[str, Any] = field(default_factory=dict)
    competitive_trend_response: Dict[str, Any] = field(default_factory=dict)
    trend_forecast: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CompetitorAnalysis:
    """Analysis of a specific competitor."""
    competitor_name: str
    website_url: str
    market_share: float
    brand_positioning: str
    target_audience: str
    market_share_trend: Optional[str] = None
    audience_overlap: Optional[float] = None
    pricing_strategy: Optional[str] = None
    customer_satisfaction: Optional[float] = None
    innovation_level: Optional[str] = None
    threat_level: Optional[str] = None
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    opportunities: List[str] = field(default_factory=list)
    threats: List[str] = field(default_factory=list)
    ad_strategies: List[str] = field(default_factory=list)
    content_strategy: List[str] = field(default_factory=list)
    brand_personality: List[str] = field(default_factory=list)
    distribution_channels: List[str] = field(default_factory=list)
    digital_presence: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CompetitivePositioning:
    """Overall competitive positioning insights."""
    unique_value_proposition: str
    market_position: str
    recommended_positioning: str
    positioning_strategy: Optional[str] = None
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    opportunities: List[str] = field(default_factory=list)
    threats: List[str] = field(default_factory=list)
    competitive_advantages: List[str] = field(default_factory=list)
    differentiation_factors: List[str] = field(default_factory=list)
    competitive_gaps: List[str] = field(default_factory=list)
    market_entry_barriers: List[str] = field(default_factory=list)
    sustainable_advantages: List[str] = field(default_factory=list)
    risk_factors: List[str] = field(default_factory=list)
    strategic_recommendations: List[str] = field(default_factory=list)


@dataclass
class MarketSegmentation:
    """Market segmentation data."""
    segments: List[Dict[str, Any]] = field(default_factory=list)
    primary_segment: Optional[str] = None
    secondary_segments: List[str] = field(default_factory=list)
    segment_characteristics: Dict[str, Any] = field(default_factory=dict)
    segment_prioritization: Dict[str, float] = field(default_factory=dict)
    cross_segment_opportunities: List[str] = field(default_factory=list)
    underserved_segments: List[str] = field(default_factory=list)
    segment_growth_rates: Dict[str, str] = field(default_factory=dict)
    segment_profitability: Dict[str, str] = field(default_factory=dict)


# Context Models
@dataclass
class MarketContext:
    """Comprehensive market context for ad generation."""
    product_analysis: Optional[ProductAnalysis] = None
    brand_analysis: Optional[BrandAnalysis] = None
    competitor_analysis: List[CompetitorAnalysis] = field(default_factory=list)
    trend_analysis: Optional[TrendAnalysis] = None
    competitive_positioning: Optional[CompetitivePositioning] = None
    market_segmentation: Optional[MarketSegmentation] = None


# Concept Models
@dataclass
class AdConcept:
    """Generated ad concept with market insights."""
    concept_id: str
    title: str
    description: str
    detailed_concept: str
    visual_approach: str
    cta_suggestion: str
    target_emotion: str
    quality_score: float
    market_relevance_score: float
    competitive_advantage: str
    key_elements: List[str] = field(default_factory=list)
    trend_alignment: List[str] = field(default_factory=list)
    target_segments: List[str] = field(default_factory=list)
    expected_performance: Dict[str, Any] = field(default_factory=dict)
    competitive_differentiation: List[str] = field(default_factory=list)
    platform_optimization: Dict[str, Any] = field(default_factory=dict)
    brand_alignment_score: Optional[float] = None
    innovation_level: Optional[str] = None
    risk_assessment: Optional[str] = None
    market_gap_addressed: Optional[str] = None
    seasonal_relevance: Optional[str] = None


# Output Models
@dataclass
class GeneratedAd:
    """Generated ad with all metadata."""
    id: str
    concept_id: str
    image_url: str
    raw_base64: str
    concept: AdConcept
    market_insights: Optional[Dict[str, Any]] = None
    quality_score: float = 0.0
    generation_timestamp: datetime = field(default_factory=datetime.now)
    aspect_ratio: str = "1:1"
    status: str = "completed"
    performance_predictions: Dict[str, Any] = field(default_factory=dict)
    ab_test_suggestions: List[str] = field(default_factory=list)
    optimization_recommendations: List[str] = field(default_factory=list)
    brand_compliance_score: Optional[float] = None
    market_alignment_score: Optional[float] = None
    trend_resonance_score: Optional[float] = None
    competitor_benchmarking: Dict[str, Any] = field(default_factory=dict)
    audience_engagement_prediction: Optional[float] = None


@dataclass
class MarketInsights:
    """Aggregated market insights for UI display."""
    product_analysis: Optional[ProductAnalysis] = None
    brand_analysis: Optional[BrandAnalysis] = None
    competitor_analysis: List[CompetitorAnalysis] = field(default_factory=list)
    trend_analysis: Optional[TrendAnalysis] = None
    competitive_positioning: Optional[CompetitivePositioning] = None
    market_segmentation: Optional[MarketSegmentation] = None


# Response Models
@dataclass
class AdGenerationResponse:
    """Response model for ad generation."""
    job_id: str
    status: str
    generated_ads: List[GeneratedAd] = field(default_factory=list)
    market_insights: Optional[MarketInsights] = None
    concepts: List[AdConcept] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    estimated_completion: Optional[datetime] = None


@dataclass
class GenerationStatus:
    """Status response for ad generation jobs."""
    job_id: str
    status: str
    progress: int
    current_step: Optional[str] = None
    generated_ads: List[GeneratedAd] = field(default_factory=list)
    market_insights: Optional[MarketInsights] = None
    error_message: Optional[str] = None


# Validation Models
@dataclass
class ValidationResult:
    """Result of ad validation."""
    ad_id: str
    score: float
    issues: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    validation_timestamp: Optional[datetime] = None


# Export Models
@dataclass
class ExportFormat:
    """Export format specification."""
    format_type: str  # 'instagram_post', 'instagram_story', 'png', 'jpg'
    include_metadata: bool = False
    quality: int = 95


@dataclass
class ExportResponse:
    """Response model for ad export."""
    export_url: str
    format: str
    metadata: Optional[Dict[str, Any]] = None
    export_timestamp: datetime = field(default_factory=datetime.now)


# Error Models
@dataclass
class AdGenerationError:
    """Error model for ad generation failures."""
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = field(default_factory=datetime.now)


# Query Models for External APIs
@dataclass
class SearchQuery:
    """Search query for external research."""
    query: str
    rationale: str
    source: str = "google_search"


@dataclass
class WebResearchResult:
    """Result from web research."""
    query: str
    content: str
    sources: List[Dict[str, str]] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


# Advanced Analysis Models
@dataclass
class AudienceInsights:
    """Detailed audience analysis and insights."""
    demographics: Dict[str, Any] = field(default_factory=dict)
    psychographics: List[str] = field(default_factory=list)
    behavioral_patterns: List[str] = field(default_factory=list)
    pain_points: List[str] = field(default_factory=list)
    motivations: List[str] = field(default_factory=list)
    preferred_channels: List[str] = field(default_factory=list)
    content_preferences: List[str] = field(default_factory=list)
    brand_loyalty_level: Optional[str] = None
    purchase_influencers: List[str] = field(default_factory=list)


@dataclass
class ContentStrategy:
    """Content strategy recommendations."""
    recommended_themes: List[str] = field(default_factory=list)
    content_pillars: List[str] = field(default_factory=list)
    messaging_framework: Dict[str, Any] = field(default_factory=dict)
    tone_guidelines: List[str] = field(default_factory=list)
    storytelling_approach: Optional[str] = None
    content_calendar_suggestions: List[str] = field(default_factory=list)


@dataclass
class PerformanceMetrics:
    """Predicted performance metrics for ads."""
    estimated_engagement_rate: Optional[float] = None
    predicted_click_through_rate: Optional[float] = None
    expected_conversion_rate: Optional[float] = None
    audience_reach_potential: Optional[str] = None
    cost_efficiency_score: Optional[float] = None
    competitive_performance_index: Optional[float] = None
    trend_alignment_score: Optional[float] = None
    seasonal_performance_modifier: Optional[float] = None


@dataclass
class RiskAssessment:
    """Risk assessment for ad concepts."""
    overall_risk_level: Optional[str] = None
    brand_risk_factors: List[str] = field(default_factory=list)
    market_risk_factors: List[str] = field(default_factory=list)
    execution_risk_factors: List[str] = field(default_factory=list)
    mitigation_strategies: List[str] = field(default_factory=list)
    risk_probability: Optional[float] = None
    potential_impact: Optional[str] = None


# Configuration Models
@dataclass
class AdGenerationConfig:
    """Configuration for ad generation workflow."""
    max_concurrent_ads: int = 3
    default_aspect_ratio: str = "1:1"
    quality_threshold: float = 0.7
    max_generation_time: int = 300  # seconds
    enable_market_analysis: bool = True
    enable_competitor_analysis: bool = True
    enable_trend_analysis: bool = True
    enable_audience_insights: bool = True
    enable_risk_assessment: bool = True
    enable_performance_prediction: bool = True
