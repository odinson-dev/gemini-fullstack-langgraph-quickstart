"""
LangGraph nodes for Instagram Ad Generation.

This module contains all the LangGraph nodes for the ad generation workflow:
- market_analysis_node: Product, brand, and market analysis
- competitive_intelligence_node: Competitor analysis and positioning
- trend_research_node: Current trend analysis
- concept_generation_node: AI-powered ad concept creation
- ad_generation_node: Parallel ad image generation
- quality_validation_node: Comprehensive quality validation
"""

import asyncio
from datetime import datetime
from typing import Dict, Any, List
import logging

from langchain_core.runnables import RunnableConfig

from agent.models.ad_models import (
    MarketContext,
    AdConcept,
    GeneratedAd,
    AdGenerationRequest,
    ValidationResult
)
from agent.services import (
    MarketAnalysisService,
    CompetitiveIntelligenceService,
    AdGenerationService,
    QualityValidationService
)

logger = logging.getLogger(__name__)


async def market_analysis_node(state: Dict[str, Any], config: RunnableConfig) -> Dict[str, Any]:
    """
    LangGraph node that performs integrated market analysis.

    Analyzes product images, brand website, and initial market trends
    to establish comprehensive market context for ad generation.

    Args:
        state: Current graph state containing ad generation request
        config: Configuration for the runnable

    Returns:
        Dictionary with market context and analysis results
    """
    logger.info("Starting market analysis node")

    try:
        # Extract request from state
        request = state.get("ad_generation_request")
        if not request:
            raise ValueError("No ad generation request found in state")

        # Initialize services
        market_service = MarketAnalysisService()

        # Perform integrated analysis
        market_context = await _perform_integrated_market_analysis(request, market_service)

        return {
            "market_context": market_context,
            "analysis_timestamp": datetime.now(),
            "analysis_status": "completed",
            "market_analysis_completed": True
        }

    except Exception as e:
        logger.error(f"Market analysis failed: {str(e)}")
        return {
            "analysis_status": "failed",
            "error": str(e),
            "market_analysis_completed": False
        }


async def _perform_integrated_market_analysis(
    request: AdGenerationRequest,
    market_service: MarketAnalysisService
) -> MarketContext:
    """
    Perform integrated market analysis including product, brand, and trends.

    Args:
        request: Ad generation request
        market_service: Market analysis service instance

    Returns:
        Comprehensive market context
    """
    # Analyze product images
    if request.product_images:
        product_analysis = await market_service.analyze_product(request.product_images)
    else:
        product_analysis = None

    # Analyze brand from website
    if request.website_url:
        brand_analysis = await market_service.analyze_brand(
            request.website_url,
            None  # Logo data would come from URL processing
        )
    else:
        brand_analysis = None

    # Analyze market trends
    product_category = product_analysis.category if product_analysis else "general"
    trend_analysis = await market_service.analyze_market_trends(product_category)

    return MarketContext(
        product_analysis=product_analysis,
        brand_analysis=brand_analysis,
        trend_analysis=trend_analysis,
        competitor_analysis=[],  # Will be populated by competitive intelligence node
        competitive_positioning=None,  # Will be populated by competitive intelligence node
        market_segmentation=None
    )


async def competitive_intelligence_node(state: Dict[str, Any], config: RunnableConfig) -> Dict[str, Any]:
    """
    LangGraph node that gathers and analyzes competitive intelligence.

    Identifies competitors, analyzes their strategies, and generates
    competitive positioning insights.

    Args:
        state: Current graph state containing market context
        config: Configuration for the runnable

    Returns:
        Dictionary with competitor analysis and positioning
    """
    logger.info("Starting competitive intelligence node")

    try:
        market_context = state.get("market_context")
        if not market_context:
            raise ValueError("No market context found in state")

        # Initialize service
        competitor_service = CompetitiveIntelligenceService()

        # Get brand and product info for competitor identification
        brand_name = (market_context.brand_analysis.brand_name
                     if market_context.brand_analysis else "Unknown Brand")
        product_category = (market_context.product_analysis.category
                           if market_context.product_analysis else "general")

        # Analyze competitors
        competitor_analyses = await competitor_service.analyze_competitors(
            brand_name, product_category
        )

        # Generate competitive positioning
        competitive_positioning = await competitor_service.generate_competitive_positioning(
            market_context.brand_analysis, competitor_analyses
        )

        # Update market context with competitor data
        updated_market_context = MarketContext(
            **market_context.__dict__,
            competitor_analysis=competitor_analyses,
            competitive_positioning=competitive_positioning
        )

        return {
            "market_context": updated_market_context,
            "competitor_analysis": competitor_analyses,
            "competitive_positioning": competitive_positioning,
            "competitive_intelligence_completed": True
        }

    except Exception as e:
        logger.error(f"Competitive intelligence analysis failed: {str(e)}")
        return {
            "competitive_intelligence_status": "failed",
            "error": str(e),
            "competitive_intelligence_completed": False
        }


async def trend_research_node(state: Dict[str, Any], config: RunnableConfig) -> Dict[str, Any]:
    """
    LangGraph node that researches current Instagram and market trends.

    Focuses on platform-specific trends and consumer behavior shifts
    relevant to the product category and target audience.

    Args:
        state: Current graph state containing market context
        config: Configuration for the runnable

    Returns:
        Dictionary with updated trend analysis
    """
    logger.info("Starting trend research node")

    try:
        market_context = state.get("market_context")
        if not market_context:
            raise ValueError("No market context found in state")

        # Initialize service
        market_service = MarketAnalysisService()

        # Get enhanced trend analysis (could include Instagram-specific research)
        product_category = (market_context.product_analysis.category
                           if market_context.product_analysis else "general")

        # Enhanced trend analysis with Instagram focus
        enhanced_trends = await _research_instagram_trends(market_service, product_category)

        # Update market context
        updated_market_context = MarketContext(
            **market_context.__dict__,
            trend_analysis=enhanced_trends
        )

        return {
            "market_context": updated_market_context,
            "trend_research_completed": True,
            "instagram_trends_researched": True
        }

    except Exception as e:
        logger.error(f"Trend research failed: {str(e)}")
        return {
            "trend_research_status": "failed",
            "error": str(e),
            "trend_research_completed": False
        }


async def _research_instagram_trends(market_service: MarketAnalysisService, category: str):
    """
    Research Instagram-specific trends for the product category.

    Args:
        market_service: Market analysis service
        category: Product category

    Returns:
        Enhanced trend analysis
    """
    # Get base trend analysis
    base_trends = await market_service.analyze_market_trends(category)

    # Enhance with Instagram-specific insights (placeholder for now)
    # This would integrate with Instagram API or trend research services
    instagram_specific_trends = {
        "instagram": [
            "User-generated content campaigns",
            "Short-form video content",
            "Influencer collaborations",
            "Behind-the-scenes content",
            "Interactive stories"
        ]
    }

    # Update platform-specific trends
    updated_platform_trends = {
        **base_trends.platform_specific_trends,
        **instagram_specific_trends
    }

    # Create enhanced trend analysis
    from agent.models.ad_models import TrendAnalysis
    enhanced_trends = TrendAnalysis(
        current_trends=base_trends.current_trends,
        emerging_trends=base_trends.emerging_trends,
        seasonal_factors=base_trends.seasonal_factors,
        platform_specific_trends=updated_platform_trends,
        consumer_behavior_shifts=base_trends.consumer_behavior_shifts
    )

    return enhanced_trends


async def concept_generation_node(state: Dict[str, Any], config: RunnableConfig) -> Dict[str, Any]:
    """
    LangGraph node that generates AI-powered ad concepts.

    Creates diverse ad concepts informed by market analysis,
    competitive positioning, and current trends.

    Args:
        state: Current graph state containing market context
        config: Configuration for the runnable

    Returns:
        Dictionary with generated ad concepts
    """
    logger.info("Starting concept generation node")

    try:
        market_context = state.get("market_context")
        request = state.get("ad_generation_request")

        if not market_context:
            raise ValueError("No market context found in state")
        if not request:
            raise ValueError("No ad generation request found in state")

        # Initialize service
        ad_service = AdGenerationService()

        # Generate concepts with market intelligence
        concepts = await ad_service._generate_concepts_with_market_intelligence(
            market_context=market_context,
            ad_count=request.ad_count
        )

        return {
            "ad_concepts": concepts,
            "concept_generation_timestamp": datetime.now(),
            "concept_count": len(concepts),
            "concept_generation_completed": True
        }

    except Exception as e:
        logger.error(f"Concept generation failed: {str(e)}")
        return {
            "concept_generation_status": "failed",
            "error": str(e),
            "concept_generation_completed": False
        }


async def ad_generation_node(state: Dict[str, Any], config: RunnableConfig) -> Dict[str, Any]:
    """
    LangGraph node that generates ads in parallel.

    Creates Instagram-ready ad images for each concept using
    market-driven creative decisions and brand consistency.

    Args:
        state: Current graph state containing concepts and market context
        config: Configuration for the runnable

    Returns:
        Dictionary with generated ads
    """
    logger.info("Starting ad generation node")

    try:
        concepts = state.get("ad_concepts", [])
        market_context = state.get("market_context")

        if not concepts:
            raise ValueError("No ad concepts found in state")

        # Initialize service
        ad_service = AdGenerationService()

        # Generate ads in parallel
        generated_ads = await ad_service._generate_ads_parallel(concepts, market_context)

        return {
            "generated_ads": generated_ads,
            "ad_generation_timestamp": datetime.now(),
            "successful_generations": len([ad for ad in generated_ads if ad.status == "completed"]),
            "failed_generations": len([ad for ad in generated_ads if ad.status == "failed"]),
            "ad_generation_completed": True
        }

    except Exception as e:
        logger.error(f"Ad generation failed: {str(e)}")
        return {
            "ad_generation_status": "failed",
            "error": str(e),
            "ad_generation_completed": False
        }


async def quality_validation_node(state: Dict[str, Any], config: RunnableConfig) -> Dict[str, Any]:
    """
    LangGraph node that performs comprehensive quality validation.

    Validates brand compliance, content quality, Instagram optimization,
    and market relevance for all generated ads.

    Args:
        state: Current graph state containing generated ads and context
        config: Configuration for the runnable

    Returns:
        Dictionary with validation results
    """
    logger.info("Starting quality validation node")

    try:
        generated_ads = state.get("generated_ads", [])
        market_context = state.get("market_context")
        request = state.get("ad_generation_request")

        if not generated_ads:
            logger.warning("No generated ads found for validation")
            return {"quality_validation_completed": True, "validation_results": []}

        # Initialize service
        validation_service = QualityValidationService()

        # Prepare brand guidelines
        brand_guidelines = None
        if request and request.brand_guidelines:
            brand_guidelines = {"guidelines": request.brand_guidelines}

        # Validate all ads
        validation_results = []
        for ad in generated_ads:
            if ad.status == "completed":  # Only validate successfully generated ads
                result = await validation_service.validate_ad_comprehensive(
                    ad, brand_guidelines, market_context.__dict__ if market_context else None
                )
                validation_results.append(result)

        # Calculate overall quality metrics
        if validation_results:
            avg_score = sum(result.score for result in validation_results) / len(validation_results)
            high_quality_ads = len([r for r in validation_results if r.score >= 0.8])
        else:
            avg_score = 0.0
            high_quality_ads = 0

        return {
            "validation_results": validation_results,
            "quality_scores": [result.score for result in validation_results],
            "average_quality_score": avg_score,
            "high_quality_ads_count": high_quality_ads,
            "validation_timestamp": datetime.now(),
            "quality_validation_completed": True
        }

    except Exception as e:
        logger.error(f"Quality validation failed: {str(e)}")
        return {
            "quality_validation_status": "failed",
            "error": str(e),
            "quality_validation_completed": False
        }
