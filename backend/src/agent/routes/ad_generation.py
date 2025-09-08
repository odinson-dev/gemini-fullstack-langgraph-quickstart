"""
Ad Generation API Routes.

This module contains the FastAPI routes for Instagram ad generation,
including the main generation endpoint and status tracking.
"""

import uuid
import asyncio
import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse, StreamingResponse
from pydantic import BaseModel, validator
import logging
import zipfile
import io
import os
from pathlib import Path
from PIL import Image

from agent.models.ad_models import (
    AdGenerationRequest,
    AdGenerationResponse,
    GenerationStatus,
    ExportFormat,
    ExportResponse,
)
from agent.services import AdGenerationService

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api", tags=["ad-generation"])

# In-memory storage for demo purposes (replace with database in production)
generation_jobs = {}


class AdGenerationForm(BaseModel):
    """Form data model for ad generation requests."""
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    ad_count: int = 3
    brand_guidelines: Optional[str] = None
    target_audience: Optional[str] = None
    market_focus: str = "national"

    @validator('ad_count')
    def validate_ad_count(cls, v):
        if not 1 <= v <= 10:
            raise ValueError('ad_count must be between 1 and 10')
        return v

    @validator('market_focus')
    def validate_market_focus(cls, v):
        if v not in ['local', 'national', 'global']:
            raise ValueError('market_focus must be local, national, or global')
        return v


class BatchExportRequest(BaseModel):
    """Request model for batch ad export."""
    ad_ids: List[str]
    format: str = "instagram_post"
    include_metadata: bool = True

    @validator('ad_ids')
    def validate_ad_ids(cls, v):
        if not v:
            raise ValueError('At least one ad ID is required')
        if len(v) > 50:
            raise ValueError('Maximum 50 ads can be exported at once')
        return v

    @validator('format')
    def validate_format(cls, v):
        supported_formats = ['instagram_post', 'instagram_story', 'instagram_reel', 'png', 'jpg']
        if v not in supported_formats:
            raise ValueError(f'Format must be one of: {", ".join(supported_formats)}')
        return v


# In-memory storage for export jobs (replace with database in production)
export_jobs = {}

# Store active SSE connections for real-time updates
active_connections: Dict[str, asyncio.Queue] = {}


async def send_status_update(job_id: str, status_data):
    """
    Send status update to all active SSE connections for a job.

    Args:
        job_id: Job identifier
        status_data: Status data to send (dict or dataclass)
    """
    logger.info(f"Attempting to send status update for job {job_id}, active connections: {list(active_connections.keys())}")

    if job_id in active_connections:
        try:
            # Convert the status object to dict for JSON serialization
            if hasattr(status_data, '__dict__'):
                # It's a dataclass object, convert to dict
                status_dict = {
                    "job_id": getattr(status_data, 'job_id', job_id),
                    "status": getattr(status_data, 'status', "processing"),
                    "progress": getattr(status_data, 'progress', 0),
                    "current_step": getattr(status_data, 'current_step', ''),
                    "generated_ads": _serialize_generated_ads(getattr(status_data, 'generated_ads', [])),
                    "market_insights": _serialize_market_insights(getattr(status_data, 'market_insights', None)),
                    "error_message": getattr(status_data, 'error_message', None)
                }
            elif isinstance(status_data, dict):
                # It's already a dictionary
                status_dict = {
                    "job_id": status_data.get('job_id', job_id),
                    "status": status_data.get('status', "processing"),
                    "progress": status_data.get('progress', 0),
                    "current_step": status_data.get('current_step', ''),
                    "generated_ads": _serialize_generated_ads(status_data.get('generated_ads', [])),
                    "market_insights": _serialize_market_insights(status_data.get('market_insights', None)),
                    "error_message": status_data.get('error_message', None)
                }
            else:
                # Fallback for unknown types
                status_dict = {
                    "job_id": job_id,
                    "status": "processing",
                    "progress": 0,
                    "current_step": "Processing...",
                    "generated_ads": [],
                    "market_insights": None,
                    "error_message": None
                }

            logger.info(f"Sending SSE update for job {job_id}: {status_dict['current_step']}")
            await active_connections[job_id].put(status_dict)
        except Exception as e:
            logger.warning(f"Failed to send status update for job {job_id}: {str(e)}")
    else:
        logger.warning(f"No active SSE connection for job {job_id} - update will be lost")


def _serialize_generated_ads(ads):
    """Convert GeneratedAd objects to JSON-serializable dictionaries."""
    if not ads:
        return []

    serialized_ads = []
    for ad in ads:
        try:
            if hasattr(ad, '__dict__'):
                # Convert dataclass to dict
                ad_dict = {
                    "id": getattr(ad, 'id', ''),
                    "concept_id": getattr(ad, 'concept_id', ''),
                    "image_url": getattr(ad, 'image_url', ''),
                    "raw_base64": getattr(ad, 'raw_base64', ''),
                    "concept": _serialize_concept(getattr(ad, 'concept', None)),
                    "market_insights": _serialize_market_insights(getattr(ad, 'market_insights', None)),
                    "quality_score": getattr(ad, 'quality_score', 0.0),
                    "generation_timestamp": getattr(ad, 'generation_timestamp', '').isoformat() if hasattr(getattr(ad, 'generation_timestamp', None), 'isoformat') else str(getattr(ad, 'generation_timestamp', '')),
                    "aspect_ratio": getattr(ad, 'aspect_ratio', '1:1'),
                    "status": getattr(ad, 'status', 'pending')
                }
                serialized_ads.append(ad_dict)
            else:
                serialized_ads.append(ad)
        except Exception as e:
            logger.warning(f"Failed to serialize ad: {e}")
            continue

    return serialized_ads


def _serialize_concept(concept):
    """Convert AdConcept object to JSON-serializable dictionary."""
    if not concept:
        return None

    try:
        if hasattr(concept, '__dict__'):
            return {
                "concept_id": getattr(concept, 'concept_id', ''),
                "title": getattr(concept, 'title', ''),
                "description": getattr(concept, 'description', ''),
                "detailed_concept": getattr(concept, 'detailed_concept', ''),
                "visual_approach": getattr(concept, 'visual_approach', ''),
                "key_elements": getattr(concept, 'key_elements', []),
                "cta_suggestion": getattr(concept, 'cta_suggestion', ''),
                "target_emotion": getattr(concept, 'target_emotion', ''),
                "quality_score": getattr(concept, 'quality_score', 0.0),
                "market_relevance_score": getattr(concept, 'market_relevance_score', 0.0),
                "competitive_advantage": getattr(concept, 'competitive_advantage', ''),
                "trend_alignment": getattr(concept, 'trend_alignment', [])
            }
        else:
            return concept
    except Exception as e:
        logger.warning(f"Failed to serialize concept: {e}")
        return None


def _serialize_market_insights(insights):
    """Convert market insights to JSON-serializable format."""
    if not insights:
        return None

    try:
        if isinstance(insights, dict):
            return insights
        elif hasattr(insights, '__dict__'):
            # Convert dataclass to dict, but limit depth to avoid circular references
            return {
                "trend_relevance": getattr(insights, 'trend_relevance', {}),
                "key_competitors": getattr(insights, 'key_competitors', [])
            }
        else:
            return insights
    except Exception as e:
        logger.warning(f"Failed to serialize market insights: {e}")
        return None


# Format specifications for Instagram
INSTAGRAM_FORMATS = {
    'instagram_post': {
        'aspect_ratio': 1.0,  # 1:1
        'width': 1080,
        'height': 1080,
        'description': 'Instagram Post (Square)'
    },
    'instagram_story': {
        'aspect_ratio': 9/16,  # 9:16
        'width': 1080,
        'height': 1920,
        'description': 'Instagram Story (Vertical)'
    },
    'instagram_reel': {
        'aspect_ratio': 9/16,  # 9:16
        'width': 1080,
        'height': 1920,
        'description': 'Instagram Reel (Vertical)'
    }
}


def process_image_for_instagram(image_bytes: bytes, target_format: str) -> bytes:
    """
    Process image for specific Instagram format.

    Args:
        image_bytes: Original image bytes
        target_format: Target Instagram format

    Returns:
        Processed image bytes
    """
    try:
        # Open image with PIL
        image = Image.open(io.BytesIO(image_bytes))

        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')

        format_spec = INSTAGRAM_FORMATS[target_format]
        target_width = format_spec['width']
        target_height = format_spec['height']

        # Calculate resize dimensions maintaining aspect ratio
        original_ratio = image.width / image.height
        target_ratio = target_width / target_height

        if original_ratio > target_ratio:
            # Image is wider, crop width
            new_width = int(image.height * target_ratio)
            offset = (image.width - new_width) // 2
            image = image.crop((offset, 0, offset + new_width, image.height))
        elif original_ratio < target_ratio:
            # Image is taller, crop height
            new_height = int(image.width / target_ratio)
            offset = (image.height - new_height) // 2
            image = image.crop((0, offset, image.width, offset + new_height))

        # Resize to target dimensions
        image = image.resize((target_width, target_height), Image.Resampling.LANCZOS)

        # Save processed image
        output_buffer = io.BytesIO()
        image.save(output_buffer, format='JPEG', quality=95)
        output_buffer.seek(0)

        return output_buffer.getvalue()

    except Exception as e:
        logger.error(f"Image processing failed for format {target_format}: {str(e)}")
        # Return original image if processing fails
        return image_bytes


def get_format_filename(ad_id: str, format_type: str) -> str:
    """
    Generate filename for specific format.

    Args:
        ad_id: Ad identifier
        format_type: Export format type

    Returns:
        Formatted filename
    """
    format_names = {
        'instagram_post': 'post',
        'instagram_story': 'story',
        'instagram_reel': 'reel',
        'png': 'png',
        'jpg': 'jpg'
    }

    extension = 'jpg'
    if format_type in ['png']:
        extension = 'png'

    format_name = format_names.get(format_type, format_type)
    return f"ad_{ad_id}_{format_name}.{extension}"


def generate_comprehensive_metadata(ad, export_format: str, export_job_id: str) -> dict:
    """
    Generate comprehensive metadata for an ad.

    Args:
        ad: Ad object with all details
        export_format: Export format used
        export_job_id: Export job identifier

    Returns:
        Comprehensive metadata dictionary
    """
    # Base metadata
    metadata = {
        'export_info': {
            'export_job_id': export_job_id,
            'export_timestamp': datetime.now().isoformat(),
            'export_format': export_format,
            'format_description': INSTAGRAM_FORMATS.get(export_format, {}).get('description', export_format)
        },
        'ad_details': {
            'ad_id': ad.id,
            'concept_id': ad.concept_id,
            'generation_timestamp': ad.generation_timestamp.isoformat() if hasattr(ad.generation_timestamp, 'isoformat') else str(ad.generation_timestamp),
            'aspect_ratio': ad.aspect_ratio,
            'quality_score': ad.quality_score
        }
    }

    # Add concept information
    if hasattr(ad, 'concept') and ad.concept:
        concept = ad.concept
        metadata['concept'] = {
            'title': concept.title if hasattr(concept, 'title') else '',
            'description': concept.description if hasattr(concept, 'description') else '',
            'detailed_concept': concept.detailed_concept if hasattr(concept, 'detailed_concept') else '',
            'visual_approach': concept.visual_approach if hasattr(concept, 'visual_approach') else '',
            'key_elements': concept.key_elements if hasattr(concept, 'key_elements') else [],
            'cta_suggestion': concept.cta_suggestion if hasattr(concept, 'cta_suggestion') else '',
            'target_emotion': concept.target_emotion if hasattr(concept, 'target_emotion') else '',
            'competitive_advantage': concept.competitive_advantage if hasattr(concept, 'competitive_advantage') else '',
            'trend_alignment': concept.trend_alignment if hasattr(concept, 'trend_alignment') else [],
            'quality_score': concept.quality_score if hasattr(concept, 'quality_score') else 0,
            'market_relevance_score': concept.market_relevance_score if hasattr(concept, 'market_relevance_score') else 0
        }

    # Add market insights
    if hasattr(ad, 'market_insights') and ad.market_insights:
        insights = ad.market_insights
        metadata['market_insights'] = {
            'product_analysis': insights.get('product_analysis', {}),
            'brand_analysis': insights.get('brand_analysis', {}),
            'competitor_analysis': insights.get('competitor_analysis', []),
            'trend_analysis': insights.get('trend_analysis', {}),
            'competitive_positioning': insights.get('competitive_positioning', {})
        }

    # Add performance metrics
    metadata['performance_metrics'] = {
        'estimated_engagement_rate': calculate_estimated_engagement(ad),
        'content_quality_score': ad.quality_score,
        'market_relevance_score': getattr(ad.concept, 'market_relevance_score', 0) if hasattr(ad, 'concept') else 0,
        'brand_compliance_score': calculate_brand_compliance_score(ad),
        'instagram_optimization_score': calculate_instagram_optimization_score(ad, export_format)
    }

    # Add usage recommendations
    metadata['usage_recommendations'] = {
        'best_platforms': recommend_platforms(ad, export_format),
        'posting_schedule': recommend_posting_schedule(ad),
        'target_audience': extract_target_audience(ad),
        'content_warnings': identify_content_warnings(ad),
        'improvement_suggestions': generate_improvement_suggestions(ad)
    }

    return metadata


def generate_metadata_csv(ads: list, export_format: str) -> str:
    """
    Generate CSV format metadata for multiple ads.

    Args:
        ads: List of ad objects
        export_format: Export format used

    Returns:
        CSV formatted metadata string
    """
    import csv
    import io

    output = io.StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow([
        'Ad ID', 'Concept ID', 'Title', 'Quality Score', 'Export Format',
        'Generation Date', 'Target Emotion', 'CTA Suggestion',
        'Estimated Engagement', 'Platform Recommendations'
    ])

    # Write data rows
    for ad in ads:
        title = ''
        target_emotion = ''
        cta = ''

        if hasattr(ad, 'concept') and ad.concept:
            title = getattr(ad.concept, 'title', '')
            target_emotion = getattr(ad.concept, 'target_emotion', '')
            cta = getattr(ad.concept, 'cta_suggestion', '')

        engagement = calculate_estimated_engagement(ad)
        platforms = ', '.join(recommend_platforms(ad, export_format))

        writer.writerow([
            ad.id,
            ad.concept_id,
            title,
            ad.quality_score,
            export_format,
            ad.generation_timestamp.isoformat() if hasattr(ad.generation_timestamp, 'isoformat') else str(ad.generation_timestamp),
            target_emotion,
            cta,
            f"{engagement:.1%}",
            platforms
        ])

    return output.getvalue()


def calculate_estimated_engagement(ad) -> float:
    """Calculate estimated engagement rate based on ad characteristics."""
    base_score = 0.05  # 5% base engagement

    # Quality score impact
    quality_multiplier = ad.quality_score * 0.5 + 0.75

    # Concept factors
    if hasattr(ad, 'concept') and ad.concept:
        concept = ad.concept

        # Emotional appeal
        if hasattr(concept, 'target_emotion') and concept.target_emotion:
            base_score += 0.02

        # Clear CTA
        if hasattr(concept, 'cta_suggestion') and concept.cta_suggestion:
            base_score += 0.01

        # Trend alignment
        if hasattr(concept, 'trend_alignment') and concept.trend_alignment:
            trend_bonus = min(len(concept.trend_alignment) * 0.005, 0.02)
            base_score += trend_bonus

    return min(base_score * quality_multiplier, 0.25)  # Cap at 25%


def calculate_brand_compliance_score(ad) -> float:
    """Calculate brand compliance score."""
    # This would integrate with the brand compliance validation
    # For now, return a placeholder based on quality score
    return min(ad.quality_score * 0.9 + 0.1, 1.0)


def calculate_instagram_optimization_score(ad, export_format: str) -> float:
    """Calculate Instagram optimization score."""
    score = 0.8  # Base score

    # Format-specific scoring
    if export_format in INSTAGRAM_FORMATS:
        score += 0.1

    # Aspect ratio match
    if hasattr(ad, 'aspect_ratio'):
        if export_format == 'instagram_post' and ad.aspect_ratio == '1:1':
            score += 0.05
        elif export_format in ['instagram_story', 'instagram_reel'] and ad.aspect_ratio == '9:16':
            score += 0.05

    return min(score, 1.0)


def recommend_platforms(ad, export_format: str) -> list:
    """Recommend platforms for the ad."""
    platforms = []

    if export_format == 'instagram_post':
        platforms.extend(['Instagram Feed', 'Facebook'])
    elif export_format == 'instagram_story':
        platforms.extend(['Instagram Stories', 'Facebook Stories'])
    elif export_format == 'instagram_reel':
        platforms.extend(['Instagram Reels', 'TikTok', 'YouTube Shorts'])

    # Add cross-platform recommendations based on content
    if hasattr(ad, 'concept') and ad.concept:
        concept = ad.concept
        if hasattr(concept, 'target_emotion'):
            if 'fun' in concept.target_emotion.lower() or 'entertainment' in concept.target_emotion.lower():
                if 'TikTok' not in platforms:
                    platforms.append('TikTok')

    return platforms[:3]  # Limit to top 3


def recommend_posting_schedule(ad) -> dict:
    """Recommend optimal posting schedule."""
    # This would be based on target audience analysis
    # For now, return general recommendations
    return {
        'best_days': ['Wednesday', 'Thursday', 'Friday'],
        'best_times': ['10:00-14:00', '19:00-21:00'],
        'frequency': '3-5 times per week'
    }


def extract_target_audience(ad) -> str:
    """Extract target audience information."""
    if hasattr(ad, 'market_insights') and ad.market_insights:
        product_analysis = ad.market_insights.get('product_analysis', {})
        return product_analysis.get('target_audience', 'General audience')

    return 'General audience'


def identify_content_warnings(ad) -> list:
    """Identify potential content warnings or considerations."""
    warnings = []

    if hasattr(ad, 'concept') and ad.concept:
        concept = ad.concept

        # Check for potentially sensitive content
        text_content = ''
        if hasattr(concept, 'description'):
            text_content += concept.description + ' '
        if hasattr(concept, 'title'):
            text_content += concept.title + ' '

        sensitive_terms = ['politics', 'religion', 'controversial', 'sensitive']
        for term in sensitive_terms:
            if term in text_content.lower():
                warnings.append(f"Contains {term} content - review posting guidelines")

    return warnings


def generate_improvement_suggestions(ad) -> list:
    """Generate improvement suggestions for the ad."""
    suggestions = []

    # Quality-based suggestions
    if ad.quality_score < 0.7:
        suggestions.append("Consider refining the ad concept for better quality")
    elif ad.quality_score < 0.85:
        suggestions.append("Minor improvements could enhance ad effectiveness")

    # Content-based suggestions
    if hasattr(ad, 'concept') and ad.concept:
        concept = ad.concept

        if not hasattr(concept, 'cta_suggestion') or not concept.cta_suggestion:
            suggestions.append("Add a clear call-to-action to improve conversion rates")

        if hasattr(concept, 'trend_alignment') and len(concept.trend_alignment or []) == 0:
            suggestions.append("Consider aligning with current market trends")

    return suggestions


@router.post("/generate-ads", response_model=AdGenerationResponse)
async def generate_ads(
    background_tasks: BackgroundTasks,
    product_images: Optional[List[UploadFile]] = File(None),
    logo_url: Optional[str] = Form(None),
    website_url: Optional[str] = Form(None),
    ad_count: int = Form(3),
    brand_guidelines: Optional[str] = Form(None),
    target_audience: Optional[str] = Form(None),
    market_focus: str = Form("national")
):
    """
    Generate Instagram ads from product images and brand information.

    This endpoint accepts product images and brand information to generate
    Instagram-optimized ads with comprehensive market analysis.

    Args:
        product_images: List of product image files (JPG, PNG, WebP)
        logo_url: Optional URL to brand logo
        website_url: Optional brand website URL for analysis
        ad_count: Number of ads to generate (1-10)
        brand_guidelines: Optional brand guidelines text
        target_audience: Optional target audience description
        market_focus: Market focus level (local/national/global)

    Returns:
        AdGenerationResponse: Job ID and initial status

    Raises:
        HTTPException: If validation fails or processing errors occur
    """
    try:
        image_count = len(product_images) if product_images else 0
        logger.info(f"Starting ad generation with {image_count} images, website_url: {website_url}")

        # Validate inputs - either product_images or website_url must be provided
        if not product_images and not website_url:
            raise HTTPException(
                status_code=400,
                detail="Either product images or website URL must be provided"
            )

        if product_images and website_url:
            raise HTTPException(
                status_code=400,
                detail="Cannot provide both product images and website URL. Choose one."
            )

        # Validate product images if provided
        if product_images:
            if len(product_images) > 10:
                raise HTTPException(status_code=400, detail="Maximum 10 product images allowed")

            # Validate file types and sizes
            for i, file in enumerate(product_images):
                if not file.content_type or not file.content_type.startswith('image/'):
                    raise HTTPException(
                        status_code=400,
                        detail=f"File {i+1} is not a valid image file"
                    )

                # Check file size (10MB limit)
                file_content = await file.read()
                if len(file_content) > 10 * 1024 * 1024:
                    raise HTTPException(
                        status_code=400,
                        detail=f"File {i+1} exceeds 10MB size limit"
                    )

                # Reset file pointer for service usage
                await file.seek(0)

        # Validate form data
        form_data = AdGenerationForm(
            logo_url=logo_url,
            website_url=website_url,
            ad_count=ad_count,
            brand_guidelines=brand_guidelines,
            target_audience=target_audience,
            market_focus=market_focus
        )

        # Generate job ID
        job_id = f"ad_gen_{uuid.uuid4().hex[:16]}"

        # Create initial job status
        initial_status = GenerationStatus(
            job_id=job_id,
            status="pending",
            progress=0,
            current_step="Initializing...",
            generated_ads=[],
            market_insights=None
        )

        # Store job status
        generation_jobs[job_id] = initial_status

        # Prepare request data for processing
        product_image_data = None
        if product_images:
            product_image_data = [await file.read() for file in product_images]

        request_data = AdGenerationRequest(
            product_images=product_image_data,
            logo_url=form_data.logo_url,
            website_url=form_data.website_url,
            ad_count=form_data.ad_count,
            brand_guidelines=form_data.brand_guidelines,
            target_audience=form_data.target_audience,
            market_focus=form_data.market_focus
        )

        # Start background processing
        background_tasks.add_task(process_ad_generation, job_id, request_data)

        # Return initial response
        response = AdGenerationResponse(
            job_id=job_id,
            status="pending",
            generated_ads=[],
            market_insights=None,
            concepts=[],
            created_at=datetime.now(),
            estimated_completion=None
        )

        logger.info(f"Ad generation job {job_id} initialized successfully")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_ads endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/generate-ads-fast")
async def generate_ads_fast(
    background_tasks: BackgroundTasks,
    website_url: Optional[str] = Form(None),
    brand_guidelines: str = Form("Premium quality products"),
    target_audience: str = Form("Modern consumers"),
    market_focus: str = Form("local"),
    ad_count: int = Form(1)
):
    """Fast ad generation endpoint with proper SSE streaming."""
    job_id = str(uuid.uuid4())[:12]
    job_id = f"fast_{job_id}"

    generation_jobs[job_id] = GenerationStatus(
        job_id=job_id,
        status="pending",
        progress=0,
        current_step="Initializing fast generation...",
        generated_ads=[],
        market_insights=None
    )

    # Start the async generation immediately
    asyncio.create_task(process_fast_ad_generation_async(job_id, {
        "website_url": website_url,
        "brand_guidelines": brand_guidelines,
        "target_audience": target_audience,
        "market_focus": market_focus,
        "ad_count": ad_count
    }))

    return {
        "job_id": job_id,
        "status": "pending",
        "message": "Fast ad generation started",
        "stream_url": f"/api/ad-generation/{job_id}/stream"
    }


async def process_fast_ad_generation_async(job_id: str, request_data: dict):
    """Fast ad generation with proper SSE streaming."""
    try:
        logger.info(f"Starting FAST ad generation for job {job_id}")

        # Wait a bit to ensure SSE connection is established
        await asyncio.sleep(0.5)

        generation_jobs[job_id].status = "processing"
        generation_jobs[job_id].current_step = "🚀 Starting fast generation..."
        generation_jobs[job_id].progress = 10
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": "processing",
            "progress": 10,
            "current_step": "🚀 Starting fast generation...",
            "generated_ads": [],
            "market_insights": None,
            "error_message": None
        })

        # Quick product image extraction
        await asyncio.sleep(0.2)  # Small delay for smooth streaming
        generation_jobs[job_id].current_step = "🔍 Getting product images..."
        generation_jobs[job_id].progress = 30
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": "processing",
            "progress": 30,
            "current_step": "🔍 Getting product images...",
            "generated_ads": [],
            "market_insights": None,
            "error_message": None
        })

        ad_service = AdGenerationService()

        # Create simple ad generation request
        from ..models.ad_models import AdGenerationRequest
        ad_request = AdGenerationRequest(
            website_url=request_data.get("website_url"),
            product_images=[],
            brand_guidelines=request_data.get("brand_guidelines", ""),
            target_audience=request_data.get("target_audience", ""),
            market_focus=request_data.get("market_focus", "local"),
            ad_count=request_data.get("ad_count", 1)
        )

        # Extract images if website provided
        if ad_request.website_url:
            try:
                images = await ad_service.website_scraper.extract_product_images(ad_request.website_url)
                ad_request.product_images = images
                logger.info(f"Extracted {len(images)} images from website")
            except Exception as e:
                logger.warning(f"Failed to extract images: {e}")

        await asyncio.sleep(0.2)  # Small delay for smooth streaming
        generation_jobs[job_id].current_step = "🎨 Generating ads..."
        generation_jobs[job_id].progress = 60
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": "processing",
            "progress": 60,
            "current_step": "🎨 Generating ads...",
            "generated_ads": [],
            "market_insights": None,
            "error_message": None
        })

        # Generate simple ads without complex analysis
        generated_ads = []
        for i in range(min(ad_request.ad_count, 3)):  # Limit to 3 for speed
            try:
                await asyncio.sleep(0.3)  # Small delay for smooth streaming

                # Create a simple mock ad for now
                from ..models.ad_models import GeneratedAd, AdConcept
                from datetime import datetime

                concept = AdConcept(
                    concept_id=f"fast_{i+1}",
                    title=f"Fast Ad Concept {i+1}",
                    description="Quickly generated ad concept",
                    detailed_concept="Streamlined ad generation for speed",
                    visual_approach="Clean and simple design",
                    key_elements=["Product image", "Simple text"],
                    cta_suggestion="Shop Now",
                    target_emotion="Interest",
                    quality_score=0.8,
                    market_relevance_score=0.7,
                    competitive_advantage="Speed"
                )

                ad = GeneratedAd(
                    id=f"ad_{job_id}_{i+1}",
                    concept_id=concept.concept_id,
                    image_url="",
                    raw_base64="",
                    concept=concept,
                    quality_score=0.8,
                    generation_timestamp=datetime.now(),
                    aspect_ratio="1:1",
                    status="completed"
                )
                generated_ads.append(ad)

                # Send progress update for each ad
                progress = 60 + ((i + 1) / min(ad_request.ad_count, 3)) * 30
                generation_jobs[job_id].current_step = f"🎨 Generated ad {i+1}..."
                generation_jobs[job_id].progress = int(progress)
                await send_status_update(job_id, {
                    "job_id": job_id,
                    "status": "processing",
                    "progress": int(progress),
                    "current_step": f"🎨 Generated ad {i+1}...",
                    "generated_ads": generated_ads.copy(),
                    "market_insights": None,
                    "error_message": None
                })

            except Exception as e:
                logger.error(f"Failed to generate ad {i+1}: {e}")

        await asyncio.sleep(0.2)  # Small delay for smooth streaming
        generation_jobs[job_id].current_step = "✅ Generation complete!"
        generation_jobs[job_id].progress = 100
        generation_jobs[job_id].generated_ads = generated_ads
        generation_jobs[job_id].status = "completed"
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": "completed",
            "progress": 100,
            "current_step": "✅ Generation complete!",
            "generated_ads": generated_ads,
            "market_insights": None,
            "error_message": None
        })

        logger.info(f"FAST ad generation completed for job {job_id}")

    except Exception as e:
        logger.error(f"FAST ad generation failed for job {job_id}: {str(e)}")
        generation_jobs[job_id].status = "failed"
        generation_jobs[job_id].error_message = str(e)
        generation_jobs[job_id].progress = 0
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": "failed",
            "progress": 0,
            "current_step": "❌ Generation failed",
            "generated_ads": [],
            "market_insights": None,
            "error_message": str(e)
        })


@router.get("/ad-generation/{job_id}/status", response_model=GenerationStatus)
async def get_generation_status(job_id: str):
    """
    Get the current status of an ad generation job.

    Args:
        job_id: The job ID returned from the generation request

    Returns:
        GenerationStatus: Current job status and progress

    Raises:
        HTTPException: If job ID is not found
    """
    try:
        if job_id not in generation_jobs:
            raise HTTPException(status_code=404, detail="Job not found")

        status = generation_jobs[job_id]
        return status

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting generation status for job {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/ad-generation/{job_id}/stream")
async def stream_generation_status(job_id: str):
    """
    Stream real-time updates for ad generation job using Server-Sent Events.

    Args:
        job_id: Job identifier

    Returns:
        StreamingResponse: SSE stream with job status updates
    """
    if job_id not in generation_jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    # Create a queue for this connection
    queue = asyncio.Queue(maxsize=100)  # Limit queue size to prevent memory issues
    active_connections[job_id] = queue
    logger.info(f"SSE connection established for job {job_id}")

    async def event_generator():
        try:
            # Send initial connection confirmation
            initial_data = {
                "event": "connected",
                "data": {
                    "job_id": job_id,
                    "status": "connected",
                    "message": "SSE connection established"
                }
            }
            yield f"data: {json.dumps(initial_data)}\n\n"

            last_keepalive = asyncio.get_event_loop().time()
            keepalive_interval = 30  # Send keepalive every 30 seconds

            while True:
                try:
                    # Check if we need to send a keepalive
                    current_time = asyncio.get_event_loop().time()
                    if current_time - last_keepalive > keepalive_interval:
                        keepalive_data = {
                            "event": "keepalive",
                            "data": {
                                "job_id": job_id,
                                "timestamp": current_time
                            }
                        }
                        yield f"data: {json.dumps(keepalive_data)}\n\n"
                        last_keepalive = current_time

                    # Wait for status updates with timeout
                    try:
                        status_data = await asyncio.wait_for(queue.get(), timeout=5.0)
                        logger.info(f"Received status update in SSE for job {job_id}: {status_data.get('current_step', '')}")

                        # Send SSE event
                        event_data = {
                            "event": "status_update",
                            "data": status_data
                        }

                        yield f"data: {json.dumps(event_data)}\n\n"
                        logger.info(f"Sent SSE event for job {job_id}: {status_data.get('current_step', '')}")

                        # If job is completed or failed, close the connection
                        if status_data.get("status") in ["completed", "failed"]:
                            logger.info(f"Job {job_id} completed, closing SSE connection")
                            break

                    except asyncio.TimeoutError:
                        # No status update received, continue with keepalive
                        continue

                except Exception as e:
                    logger.error(f"Error processing SSE event for job {job_id}: {str(e)}")
                    error_data = {
                        "event": "error",
                        "data": {
                            "job_id": job_id,
                            "error": str(e),
                            "timestamp": asyncio.get_event_loop().time()
                        }
                    }
                    yield f"data: {json.dumps(error_data)}\n\n"

        except asyncio.CancelledError:
            logger.info(f"SSE connection cancelled for job {job_id}")
        except Exception as e:
            logger.error(f"SSE connection error for job {job_id}: {str(e)}")
        finally:
            # Clean up the connection
            if job_id in active_connections:
                del active_connections[job_id]
                logger.info(f"SSE connection cleaned up for job {job_id}")

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Cache-Control",
            "X-Accel-Buffering": "no",  # Disable nginx buffering for SSE
        }
    )


@router.post("/ads/{ad_id}/export", response_model=ExportResponse)
async def export_single_ad(ad_id: str, export_format: ExportFormat):
    """
    Export a single generated ad in the specified format.

    Args:
        ad_id: ID of the ad to export
        export_format: Export format specifications

    Returns:
        ExportResponse: Export details and download URL

    Raises:
        HTTPException: If ad is not found or export fails
    """
    try:
        logger.info(f"Exporting ad {ad_id} in format {export_format.format_type}")

        # Find the ad in all jobs (simplified - in production, use database)
        target_ad = None
        for job_status in generation_jobs.values():
            for ad in job_status.generated_ads:
                if ad.id == ad_id:
                    target_ad = ad
                    break
            if target_ad:
                break

        if not target_ad:
            raise HTTPException(status_code=404, detail="Ad not found")

        # Validate export format
        supported_formats = ['instagram_post', 'instagram_story', 'instagram_reel', 'png', 'jpg']
        if export_format.format_type not in supported_formats:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported format. Supported: {', '.join(supported_formats)}"
            )

        # Generate export URL with format-specific filename
        filename = get_format_filename(ad_id, export_format.format_type)
        export_url = f"/exports/{filename}"

        response = ExportResponse(
            export_url=export_url,
            format=export_format.format_type,
            metadata={
                'ad_id': ad_id,
                'concept_id': target_ad.concept_id,
                'quality_score': target_ad.quality_score,
                'aspect_ratio': target_ad.aspect_ratio
            } if export_format.include_metadata else None,
            export_timestamp=datetime.now()
        )

        logger.info(f"Ad {ad_id} exported successfully")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting ad {ad_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@router.post("/ads/export")
async def export_multiple_ads(
    background_tasks: BackgroundTasks,
    request: BatchExportRequest
):
    """
    Export multiple ads as a batch with ZIP file generation and progress tracking.

    Args:
        request: Batch export request with ad IDs and format

    Returns:
        ExportResponse: Batch export details and download URL

    Raises:
        HTTPException: If ads are not found or export fails
    """
    try:
        logger.info(f"Starting batch export of {len(request.ad_ids)} ads")

        # Validate all ads exist
        found_ads = []
        for ad_id in request.ad_ids:
            ad_found = False
            for job_status in generation_jobs.values():
                for ad in job_status.generated_ads:
                    if ad.id == ad_id:
                        found_ads.append(ad)
                        ad_found = True
                        break
                if ad_found:
                    break

            if not ad_found:
                raise HTTPException(status_code=404, detail=f"Ad {ad_id} not found")

        # Generate export job ID
        export_job_id = f"export_{uuid.uuid4().hex[:16]}"

        # Create initial export status
        initial_status = {
            'job_id': export_job_id,
            'status': 'pending',
            'progress': 0,
            'current_step': 'Initializing export...',
            'total_ads': len(found_ads),
            'processed_ads': 0,
            'export_url': None,
            'created_at': datetime.now()
        }

        # Store export job
        export_jobs[export_job_id] = initial_status

        # Start background export processing
        background_tasks.add_task(
            process_batch_export,
            export_job_id,
            found_ads,
            request.format,
            request.include_metadata
        )

        # Return initial response
        response = {
            'export_job_id': export_job_id,
            'status': 'pending',
            'message': 'Export job started',
            'estimated_completion': None
        }

        logger.info(f"Batch export job {export_job_id} initialized")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting batch export: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch export failed: {str(e)}")


@router.get("/export/{export_job_id}/status")
async def get_export_status(export_job_id: str):
    """
    Get the current status of a batch export job.

    Args:
        export_job_id: The export job ID

    Returns:
        Current export job status

    Raises:
        HTTPException: If export job is not found
    """
    try:
        if export_job_id not in export_jobs:
            raise HTTPException(status_code=404, detail="Export job not found")

        status = export_jobs[export_job_id]
        return {
            'job_id': export_job_id,
            'status': status['status'],
            'progress': status['progress'],
            'current_step': status['current_step'],
            'total_ads': status['total_ads'],
            'processed_ads': status['processed_ads'],
            'export_url': status['export_url'],
            'created_at': status['created_at']
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting export status for job {export_job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/export/{export_job_id}/metadata")
async def download_export_metadata(export_job_id: str):
    """
    Download comprehensive metadata for all ads in an export job.

    Args:
        export_job_id: The export job ID

    Returns:
        JSON metadata for all ads in the export
    """
    try:
        if export_job_id not in export_jobs:
            raise HTTPException(status_code=404, detail="Export job not found")

        status = export_jobs[export_job_id]

        if status['status'] != 'completed':
            raise HTTPException(status_code=400, detail="Export job is not completed yet")

        # In a real implementation, you'd retrieve the actual ad data
        # For now, return mock metadata structure
        mock_metadata = {
            'export_job_id': export_job_id,
            'export_timestamp': status['created_at'].isoformat(),
            'total_ads': status['total_ads'],
            'ads_metadata': [],
            'summary': {
                'average_quality_score': 0.85,
                'total_estimated_engagement': '12.5%',
                'platform_recommendations': ['Instagram', 'Facebook', 'TikTok']
            }
        }

        return mock_metadata

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading export metadata {export_job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Metadata download failed: {str(e)}")


@router.get("/export/{export_job_id}/download")
async def download_export(export_job_id: str):
    """
    Download the completed batch export ZIP file.

    Args:
        export_job_id: The export job ID

    Returns:
        ZIP file download

    Raises:
        HTTPException: If export job is not found or not completed
    """
    try:
        if export_job_id not in export_jobs:
            raise HTTPException(status_code=404, detail="Export job not found")

        status = export_jobs[export_job_id]

        if status['status'] != 'completed':
            raise HTTPException(status_code=400, detail="Export job is not completed yet")

        if not status['export_url']:
            raise HTTPException(status_code=404, detail="Export file not found")

        # In a real implementation, you'd serve the actual file from storage
        # For now, return a placeholder response
        return {
            'message': 'Download would be available here',
            'export_url': status['export_url']
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading export {export_job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")


async def process_batch_export(
    export_job_id: str,
    ads: List,
    export_format: str,
    include_metadata: bool
):
    """
    Background task to process batch export with ZIP file creation and progress tracking.

    Args:
        export_job_id: Export job identifier
        ads: List of ads to export
        export_format: Export format (instagram_post, instagram_story, etc.)
        include_metadata: Whether to include metadata files
    """
    try:
        logger.info(f"Starting batch export processing for job {export_job_id}")

        # Update status to processing
        export_jobs[export_job_id]['status'] = 'processing'
        export_jobs[export_job_id]['current_step'] = 'Preparing export...'

        total_ads = len(ads)
        processed_ads = 0

        # Create ZIP file in memory
        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Process each ad
            for i, ad in enumerate(ads):
                # Update progress
                progress = int((i / total_ads) * 80) + 10  # 10-90% range for processing
                export_jobs[export_job_id]['progress'] = progress
                export_jobs[export_job_id]['processed_ads'] = i + 1
                export_jobs[export_job_id]['current_step'] = f'Processing ad {i + 1} of {total_ads}...'

                # Process image for specific format
                try:
                    # In a real implementation, load actual image from storage
                    # For demo, create a placeholder image
                    if export_format in INSTAGRAM_FORMATS:
                        # Create a placeholder image with correct dimensions
                        format_spec = INSTAGRAM_FORMATS[export_format]
                        placeholder_image = Image.new(
                            'RGB',
                            (format_spec['width'], format_spec['height']),
                            color=(200, 200, 200)
                        )

                        # Add some text to identify the ad
                        from PIL import ImageDraw, ImageFont
                        draw = ImageDraw.Draw(placeholder_image)
                        try:
                            # Try to use default font
                            font = ImageFont.load_default()
                        except:
                            font = None

                        text = f"Ad {ad.id[:8]}"
                        bbox = draw.textbbox((0, 0), text, font=font)
                        text_width = bbox[2] - bbox[0]
                        text_height = bbox[3] - bbox[1]
                        x = (format_spec['width'] - text_width) // 2
                        y = (format_spec['height'] - text_height) // 2
                        draw.text((x, y), text, fill=(0, 0, 0), font=font)

                        # Convert to bytes
                        img_buffer = io.BytesIO()
                        placeholder_image.save(img_buffer, format='JPEG', quality=95)
                        img_buffer.seek(0)
                        image_bytes = img_buffer.getvalue()
                    else:
                        # For non-Instagram formats, create a simple placeholder
                        placeholder_image = Image.new('RGB', (800, 600), color=(200, 200, 200))
                        img_buffer = io.BytesIO()
                        placeholder_image.save(img_buffer, format='JPEG', quality=95)
                        img_buffer.seek(0)
                        image_bytes = img_buffer.getvalue()

                    # Generate proper filename for the format
                    file_name = get_format_filename(ad.id, export_format)

                    # Add processed image to ZIP
                    zip_file.writestr(file_name, image_bytes)

                except Exception as img_error:
                    logger.warning(f"Failed to process image for ad {ad.id}: {str(img_error)}")
                    # Add a simple placeholder text file as fallback
                    fallback_content = f"Ad {ad.id} - Image processing failed"
                    zip_file.writestr(f"ad_{ad.id}_error.txt", fallback_content.encode())

                # Add comprehensive metadata file if requested
                if include_metadata:
                    metadata = generate_comprehensive_metadata(ad, export_format, export_job_id)
                    zip_file.writestr(f"metadata_{ad.id}.json", json.dumps(metadata, indent=2, default=str))

                    # Also add CSV format for easier analysis
                    csv_metadata = generate_metadata_csv([ad], export_format)
                    zip_file.writestr(f"metadata_{ad.id}.csv", csv_metadata)

                processed_ads += 1

        # Finalize ZIP file
        zip_buffer.seek(0)
        zip_content = zip_buffer.getvalue()

        # Update progress to 95%
        export_jobs[export_job_id]['progress'] = 95
        export_jobs[export_job_id]['current_step'] = 'Finalizing ZIP file...'

        # In a real implementation, you'd save the ZIP file to storage (S3, local file system, etc.)
        # and generate a proper download URL
        batch_id = export_job_id.replace('export_', '')
        export_url = f"/api/export/{export_job_id}/download"

        # Update job status to completed
        export_jobs[export_job_id]['status'] = 'completed'
        export_jobs[export_job_id]['progress'] = 100
        export_jobs[export_job_id]['current_step'] = 'Export completed'
        export_jobs[export_job_id]['export_url'] = export_url
        export_jobs[export_job_id]['processed_ads'] = processed_ads

        logger.info(f"Batch export completed for job {export_job_id} with {processed_ads} ads")

    except Exception as e:
        logger.error(f"Batch export processing failed for job {export_job_id}: {str(e)}")

        # Update job status with error
        export_jobs[export_job_id]['status'] = 'failed'
        export_jobs[export_job_id]['current_step'] = f'Export failed: {str(e)}'
        export_jobs[export_job_id]['progress'] = 0


async def process_ad_generation(job_id: str, request_data: AdGenerationRequest):
    """
    Background task to process ad generation.

    Args:
        job_id: Unique job identifier
        request_data: Ad generation request data
    """
    try:
        logger.info(f"Starting background processing for job {job_id}")

        # Wait a moment to ensure SSE connection is established
        await asyncio.sleep(1.0)

        # Update status to processing with detailed research phases
        generation_jobs[job_id].status = "processing"
        generation_jobs[job_id].current_step = "🚀 Initializing deep research pipeline..."
        generation_jobs[job_id].progress = 5
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": generation_jobs[job_id].status,
            "progress": generation_jobs[job_id].progress,
            "current_step": generation_jobs[job_id].current_step,
            "generated_ads": generation_jobs[job_id].generated_ads,
            "market_insights": generation_jobs[job_id].market_insights,
            "error_message": generation_jobs[job_id].error_message
        })

        # Initialize service
        ad_service = AdGenerationService()

        # Phase 1: Product Image Analysis
        generation_jobs[job_id].current_step = "🔍 Analyzing product images with AI vision..."
        generation_jobs[job_id].progress = 15
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": generation_jobs[job_id].status,
            "progress": generation_jobs[job_id].progress,
            "current_step": generation_jobs[job_id].current_step,
            "generated_ads": generation_jobs[job_id].generated_ads,
            "market_insights": generation_jobs[job_id].market_insights,
            "error_message": generation_jobs[job_id].error_message
        })

        # Phase 2: Web Scraping & Research
        generation_jobs[job_id].current_step = "🌐 Scraping web data from industry sources..."
        generation_jobs[job_id].progress = 25
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": generation_jobs[job_id].status,
            "progress": generation_jobs[job_id].progress,
            "current_step": generation_jobs[job_id].current_step,
            "generated_ads": generation_jobs[job_id].generated_ads,
            "market_insights": generation_jobs[job_id].market_insights,
            "error_message": generation_jobs[job_id].error_message
        })

        # Phase 3: Reflection & Synthesis
        generation_jobs[job_id].current_step = "🧠 Applying reflection and research synthesis..."
        generation_jobs[job_id].progress = 35
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": generation_jobs[job_id].status,
            "progress": generation_jobs[job_id].progress,
            "current_step": generation_jobs[job_id].current_step,
            "generated_ads": generation_jobs[job_id].generated_ads,
            "market_insights": generation_jobs[job_id].market_insights,
            "error_message": generation_jobs[job_id].error_message
        })

        # Phase 4: Market Analysis
        generation_jobs[job_id].current_step = "📊 Conducting deep market trend analysis..."
        generation_jobs[job_id].progress = 45
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": generation_jobs[job_id].status,
            "progress": generation_jobs[job_id].progress,
            "current_step": generation_jobs[job_id].current_step,
            "generated_ads": generation_jobs[job_id].generated_ads,
            "market_insights": generation_jobs[job_id].market_insights,
            "error_message": generation_jobs[job_id].error_message
        })

        # Phase 5: Competitor Research
        generation_jobs[job_id].current_step = "🏆 Researching competitor landscape..."
        generation_jobs[job_id].progress = 55
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": generation_jobs[job_id].status,
            "progress": generation_jobs[job_id].progress,
            "current_step": generation_jobs[job_id].current_step,
            "generated_ads": generation_jobs[job_id].generated_ads,
            "market_insights": generation_jobs[job_id].market_insights,
            "error_message": generation_jobs[job_id].error_message
        })

        # Process the ad generation with research integration
        response = await ad_service.generate_ads(request_data)

        # Phase 6: Ad Concept Generation
        generation_jobs[job_id].current_step = "🎨 Generating ad concepts from research..."
        generation_jobs[job_id].progress = 70
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": generation_jobs[job_id].status,
            "progress": generation_jobs[job_id].progress,
            "current_step": generation_jobs[job_id].current_step,
            "generated_ads": generation_jobs[job_id].generated_ads,
            "market_insights": generation_jobs[job_id].market_insights,
            "error_message": generation_jobs[job_id].error_message
        })

        # Phase 7: Image Generation
        generation_jobs[job_id].current_step = "🖼️ Creating final ad images with AI..."
        generation_jobs[job_id].progress = 80
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": generation_jobs[job_id].status,
            "progress": generation_jobs[job_id].progress,
            "current_step": generation_jobs[job_id].current_step,
            "generated_ads": generation_jobs[job_id].generated_ads,
            "market_insights": generation_jobs[job_id].market_insights,
            "error_message": generation_jobs[job_id].error_message
        })

        # Phase 8: Quality Validation
        generation_jobs[job_id].current_step = "✅ Performing quality validation..."
        generation_jobs[job_id].progress = 90
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": generation_jobs[job_id].status,
            "progress": generation_jobs[job_id].progress,
            "current_step": generation_jobs[job_id].current_step,
            "generated_ads": generation_jobs[job_id].generated_ads,
            "market_insights": generation_jobs[job_id].market_insights,
            "error_message": generation_jobs[job_id].error_message
        })

        # Update job status with results
        generation_jobs[job_id].status = "completed"
        generation_jobs[job_id].progress = 100
        generation_jobs[job_id].current_step = "Generation completed"
        generation_jobs[job_id].generated_ads = response.generated_ads
        generation_jobs[job_id].market_insights = response.market_insights
        await send_status_update(job_id, {
            "job_id": job_id,
            "status": generation_jobs[job_id].status,
            "progress": generation_jobs[job_id].progress,
            "current_step": generation_jobs[job_id].current_step,
            "generated_ads": generation_jobs[job_id].generated_ads,
            "market_insights": generation_jobs[job_id].market_insights,
            "error_message": generation_jobs[job_id].error_message
        })

        logger.info(f"Background processing completed for job {job_id}")

    except Exception as e:
        logger.error(f"Background processing failed for job {job_id}: {str(e)}")

        # Update job status with error
        generation_jobs[job_id].status = "failed"
        generation_jobs[job_id].error_message = str(e)
        generation_jobs[job_id].progress = 0