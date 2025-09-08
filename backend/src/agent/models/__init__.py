"""
Data models package for Instagram Ad Generation.

This package contains all the data structures and DTOs used in the ad generation system:
- Request/Response models for API communication
- Analysis models for market and product insights
- Concept and ad generation models
- Validation and export models
- Configuration models
"""

from .ad_models import (
    # Request Models
    AdGenerationRequest,

    # Analysis Models
    ProductAnalysis,
    BrandAnalysis,
    TrendData,
    TrendAnalysis,
    CompetitorAnalysis,
    CompetitivePositioning,
    MarketSegmentation,

    # Context Models
    MarketContext,

    # Concept Models
    AdConcept,

    # Output Models
    GeneratedAd,
    MarketInsights,

    # Response Models
    AdGenerationResponse,
    GenerationStatus,

    # Validation Models
    ValidationResult,

    # Export Models
    ExportFormat,
    ExportResponse,

    # Error Models
    AdGenerationError,

    # Query Models
    SearchQuery,
    WebResearchResult,

    # Configuration Models
    AdGenerationConfig,
)

__all__ = [
    # Request Models
    'AdGenerationRequest',

    # Analysis Models
    'ProductAnalysis',
    'BrandAnalysis',
    'TrendData',
    'TrendAnalysis',
    'CompetitorAnalysis',
    'CompetitivePositioning',
    'MarketSegmentation',

    # Context Models
    'MarketContext',

    # Concept Models
    'AdConcept',

    # Output Models
    'GeneratedAd',
    'MarketInsights',

    # Response Models
    'AdGenerationResponse',
    'GenerationStatus',

    # Validation Models
    'ValidationResult',

    # Export Models
    'ExportFormat',
    'ExportResponse',

    # Error Models
    'AdGenerationError',

    # Query Models
    'SearchQuery',
    'WebResearchResult',

    # Configuration Models
    'AdGenerationConfig',
]
