"""
Ad Generation Service - Main orchestration service for Instagram ad generation.

This service coordinates the entire ad generation workflow, integrating market analysis,
competitive intelligence, concept generation, and ad creation.
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import asyncio
import logging
import os
import json
import uuid

import google.genai as genai

from ..models.ad_models import (
    AdGenerationRequest,
    MarketContext,
    AdConcept,
    GeneratedAd,
    AdGenerationResponse,
    ProductAnalysis,
    BrandAnalysis,
    CompetitorAnalysis,
    TrendAnalysis,
    CompetitivePositioning,
    MarketSegmentation,
    TrendData
)
from .website_scraper_service import WebsiteScraperService

logger = logging.getLogger(__name__)


@dataclass
class AdGenerationService:
    """
    Main service for orchestrating Instagram ad generation workflow.

    This service integrates market analysis, competitive intelligence,
    concept generation, and ad creation into a cohesive workflow.
    """

    def __init__(self, model_manager=None, api_key=None):
        """
        Initialize the Ad Generation Service.

        Args:
            model_manager: Optional model manager for external API integrations
            api_key: Optional Gemini API key (will use env var if not provided)
        """
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            logger.warning("No Google API key found. Set GOOGLE_API_KEY environment variable.")

        if self.api_key:
            self.gemini_client = genai.Client(api_key=self.api_key)
        else:
            self.gemini_client = None

        self.model_manager = model_manager
        self.market_analyzer = None  # Will be initialized with MarketAnalysisService
        self.competitor_service = None  # Will be initialized with CompetitiveIntelligenceService
        self.image_processor = None  # Will be initialized with ImageProcessingService
        self.quality_validator = None  # Will be initialized with QualityValidationService
        self.website_scraper = WebsiteScraperService(api_key=self.api_key)

    async def generate_ads(self, request: AdGenerationRequest) -> AdGenerationResponse:
        """
        Main orchestration method for ad generation.

        Args:
            request: Ad generation request containing product images/website URL and parameters

        Returns:
            AdGenerationResponse: Response containing generated ads and metadata
        """
        # Handle website URL input - extract product images automatically
        if request.website_url and not request.product_images:
            logger.info(f"Extracting product images from website: {request.website_url}")
            extracted_images = await self.website_scraper.extract_product_images(
                request.website_url,
                max_images=request.ad_count * 2  # Get more images than needed
            )

            if not extracted_images:
                raise ValueError(f"Could not extract any product images from {request.website_url}")

            # Update request with extracted images
            request.product_images = extracted_images
            logger.info(f"Extracted {len(extracted_images)} product images from website")

        if not request.product_images:
            raise ValueError("No product images available for ad generation")

        logger.info(f"Starting ad generation for {len(request.product_images)} product images")

        try:
            # Step 1: Analyze market context
            market_context = await self._analyze_market_context(request)

            # Step 2: Generate ad concepts
            concepts = await self._generate_concepts(market_context)

            # Step 3: Generate ads from concepts
            generated_ads = await self._generate_ads_parallel(concepts, market_context, request.product_images)

            # Step 4: Validate and return results
            response = AdGenerationResponse(
                job_id=f"ad_gen_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                status="completed",
                generated_ads=generated_ads,
                market_insights=market_context,
                concepts=concepts,
                created_at=datetime.now()
            )

            logger.info(f"Ad generation completed successfully. Generated {len(generated_ads)} ads")
            return response

        except Exception as e:
            logger.error(f"Ad generation failed: {str(e)}")
            raise

    async def _analyze_market_context(self, request: AdGenerationRequest) -> MarketContext:
        """
        Analyze market context including products, brand, and competitive landscape.

        Args:
            request: Ad generation request

        Returns:
            MarketContext: Comprehensive market analysis
        """
        logger.info("Analyzing market context...")

        try:
            # Step 1: Analyze product from images
            product_analysis = await self._analyze_product(request.product_images)

            # Step 2: Analyze brand from website/logo
            brand_analysis = await self._analyze_brand(request.website_url, request.logo_url)

            # Step 3: Research competitors
            competitor_analysis = await self._research_competitors(product_analysis, brand_analysis)

            # Step 4: Analyze market trends
            trend_analysis = await self._analyze_market_trends(product_analysis)

            # Step 5: Determine competitive positioning
            competitive_positioning = await self._analyze_competitive_positioning(
                product_analysis, brand_analysis, competitor_analysis
            )

            # Step 6: Segment market
            market_segmentation = await self._segment_market(product_analysis, trend_analysis)

            return MarketContext(
                product_analysis=product_analysis,
                brand_analysis=brand_analysis,
                competitor_analysis=competitor_analysis,
                trend_analysis=trend_analysis,
                competitive_positioning=competitive_positioning,
                market_segmentation=market_segmentation
            )

        except Exception as e:
            logger.error(f"Market context analysis failed: {str(e)}")
            # Return basic market context on failure
            return MarketContext(
                product_analysis=None,
                brand_analysis=None,
                competitor_analysis=[],
                trend_analysis=None,
                competitive_positioning=None,
                market_segmentation=None
            )

    async def _generate_concepts(self, market_context: MarketContext) -> List[AdConcept]:
        """
        Generate ad concepts based on market analysis.

        Args:
            market_context: Analyzed market context

        Returns:
            List[AdConcept]: Generated ad concepts
        """
        logger.info("Generating ad concepts...")

        if not self.gemini_client:
            logger.warning("Gemini client not available, returning placeholder concepts")
            return self._get_placeholder_concepts()

        try:
            # Extract key insights from market context
            product_info = self._extract_product_info(market_context)
            brand_info = self._extract_brand_info(market_context)
            competitor_info = self._extract_competitor_info(market_context)
            trend_info = self._extract_trend_info(market_context)

            # Generate ad concepts using AI with enhanced market intelligence
            concepts_data = await self._generate_concepts_with_ai(
                product_info, brand_info, competitor_info, trend_info, market_context
            )

            # Convert to AdConcept objects with enhanced market intelligence
            concepts = []
            for concept_data in concepts_data:
                # Ensure we have all required fields with defaults
                performance_pred = concept_data.get("performance_prediction", {})
                if not isinstance(performance_pred, dict):
                    performance_pred = {"engagement_rate": 0.08, "click_rate": 0.03}

                concept = AdConcept(
                    concept_id=str(uuid.uuid4()),
                    title=concept_data.get("title", "Generated Concept")[:50],  # Limit title length
                    description=concept_data.get("description", ""),
                    detailed_concept=concept_data.get("detailed_concept", concept_data.get("description", "")),
                    visual_approach=concept_data.get("visual_approach", "Clean, modern design with product focus"),
                    key_elements=concept_data.get("key_elements", ["Product image", "Brand elements", "Clear messaging"]),
                    cta_suggestion=concept_data.get("cta_suggestion", "Learn More"),
                    target_emotion=concept_data.get("target_emotion", "Interest"),
                    quality_score=0.85,  # Higher default score for detailed concepts
                    market_relevance_score=0.9,  # Higher market relevance for AI-generated concepts
                    competitive_advantage=concept_data.get("competitive_advantage", "Unique product positioning"),
                    trend_alignment=concept_data.get("trend_alignment", []),
                    target_segments=[],  # Will be filled from market analysis
                    brand_alignment_score=8.5,
                    innovation_level="Medium",
                    risk_assessment={"level": "Low", "factors": []},
                    expected_performance=performance_pred,
                    competitive_differentiation=[],
                    market_gap_addressed="",
                    seasonal_relevance="",
                    platform_optimization={"instagram": "Optimized for feed and stories"}
                )
                concepts.append(concept)

            logger.info(f"Generated {len(concepts)} ad concepts")
            return concepts

        except Exception as e:
            logger.error(f"Concept generation failed: {str(e)}")
            return self._get_placeholder_concepts()

    def _extract_product_info(self, market_context: MarketContext) -> Dict[str, Any]:
        """Extract product information from market context."""
        if not market_context.product_analysis:
            return {}

        product = market_context.product_analysis
        return {
            "name": product.product_name,
            "category": product.category,
            "features": product.key_features,
            "target_audience": product.target_audience,
            "unique_selling_points": product.unique_selling_points,
            "price_positioning": product.price_positioning,
            "visual_characteristics": product.visual_characteristics,
            "market_opportunity": product.market_opportunity
        }

    def _extract_brand_info(self, market_context: MarketContext) -> Dict[str, Any]:
        """Extract brand information from market context."""
        if not market_context.brand_analysis:
            return {}

        brand = market_context.brand_analysis
        return {
            "name": brand.brand_name,
            "industry": brand.industry,
            "personality": brand.brand_personality,
            "values": brand.brand_values,
            "positioning": brand.brand_positioning,
            "visual_identity": brand.visual_identity
        }

    def _extract_competitor_info(self, market_context: MarketContext) -> List[Dict[str, Any]]:
        """Extract competitor information from market context."""
        if not market_context.competitor_analysis:
            return []

        competitors = []
        for comp in market_context.competitor_analysis[:3]:  # Limit to top 3
            competitors.append({
                "name": comp.competitor_name,
                "strengths": comp.strengths,
                "positioning": comp.brand_positioning,
                "target_audience": comp.target_audience
            })

        return competitors

    def _extract_trend_info(self, market_context: MarketContext) -> Dict[str, Any]:
        """Extract trend information from market context."""
        if not market_context.trend_analysis:
            return {}

        trends = market_context.trend_analysis
        return {
            "current_trends": [t.trend for t in trends.current_trends[:3]],
            "emerging_trends": [t.trend for t in trends.emerging_trends[:2]],
            "platform_trends": trends.platform_specific_trends.get("instagram", []),
            "consumer_shifts": trends.consumer_behavior_shifts[:3]
        }

    async def _generate_concepts_with_ai(self, product_info: Dict, brand_info: Dict,
                                       competitor_info: List[Dict], trend_info: Dict,
                                       market_context) -> List[Dict]:
        """Generate ad concepts using Gemini AI."""
        try:
            # Extract comprehensive market intelligence
            positioning_info = ""
            if market_context.competitive_positioning:
                positioning = market_context.competitive_positioning
                positioning_info = f"""
COMPETITIVE POSITIONING:
- Unique Value Proposition: {positioning.unique_value_proposition}
- Market Position: {positioning.market_position}
- Competitive Advantages: {', '.join(positioning.competitive_advantages)}
- Recommended Positioning: {positioning.recommended_positioning}"""

            segmentation_info = ""
            if market_context.market_segmentation:
                segmentation = market_context.market_segmentation
                segmentation_info = f"""
MARKET SEGMENTATION:
- Primary Segment: {segmentation.primary_segment}
- Secondary Segments: {', '.join(segmentation.secondary_segments or [])}
- Key Characteristics: {segmentation.segment_characteristics}"""

            prompt = f"""Generate 3 detailed, market-driven Instagram ad concepts that leverage comprehensive market intelligence.

PRODUCT: {json.dumps(product_info, indent=1)}
BRAND: {json.dumps(brand_info, indent=1)}
COMPETITORS: {json.dumps(competitor_info[:2], indent=1) if competitor_info else 'None identified'}
TRENDS: {json.dumps(trend_info, indent=1)}

Create concepts that:
1. **Differentiate from competitors** using unique product features
2. **Align with current trends** for maximum relevance
3. **Connect emotionally** with target audience
4. **Drive specific actions** with clear CTAs
5. **Look stunning on Instagram** with visual-first approach

For each concept provide:
{{
  "title": "Catchy name (30 chars max)",
  "description": "What makes this concept compelling and unique",
  "detailed_concept": "Step-by-step execution strategy (200+ words)",
  "visual_approach": "Specific visual elements and composition",
  "key_elements": ["3-5 strategic visual/text elements"],
  "cta_suggestion": "Exact call-to-action button text",
  "target_emotion": "Primary emotion to evoke",
  "competitive_advantage": "How this beats competitors",
  "trend_alignment": ["2-3 current trends leveraged"],
  "performance_prediction": {{"engagement_rate": 0.12, "click_rate": 0.04}}
}}

Return ONLY a valid JSON array of 3 concepts:"""

            # Use async method for better performance
            response = await self.gemini_client.aio.models.generate_content(
                model='gemini-2.0-flash-exp',  # More reliable model
                contents=prompt,
                config={
                    "temperature": 0.8,  # Higher creativity for concepts
                    "max_output_tokens": 4000,  # More space for detailed concepts
                }
            )
            analysis_text = response.text

            # Parse JSON response
            json_start = analysis_text.find('[')
            json_end = analysis_text.rfind(']') + 1

            if json_start != -1 and json_end > json_start:
                concepts_data = json.loads(analysis_text[json_start:json_end])
                return concepts_data
            else:
                # Fallback parsing
                return self._parse_concepts_from_text(analysis_text)

        except Exception as e:
            logger.error(f"AI concept generation failed: {str(e)}")
            return self._get_placeholder_concept_data()

    def _parse_concepts_from_text(self, text: str) -> List[Dict]:
        """Fallback parsing of concepts from text response."""
        # Simple parsing for when JSON fails
        concepts = []
        sections = text.split('\n\n')

        current_concept = {}
        for section in sections:
            if 'Title:' in section or 'Concept' in section.lower():
                if current_concept and current_concept.get('title'):
                    concepts.append(current_concept)
                current_concept = {}

            lines = section.split('\n')
            for line in lines:
                if 'Title:' in line:
                    current_concept['title'] = line.split('Title:', 1)[1].strip()
                elif 'Description:' in line:
                    current_concept['description'] = line.split('Description:', 1)[1].strip()
                elif 'Visual Approach:' in line:
                    current_concept['visual_approach'] = line.split('Visual Approach:', 1)[1].strip()
                elif 'CTA:' in line:
                    current_concept['cta_suggestion'] = line.split('CTA:', 1)[1].strip()

        if current_concept:
            concepts.append(current_concept)

        return concepts if concepts else self._get_placeholder_concept_data()

    def _get_placeholder_concept_data(self) -> List[Dict]:
        """Get placeholder concept data."""
        return [
            {
                "title": "Product Showcase",
                "description": "Clean, professional product display",
                "detailed_concept": "Show the product in its best light with minimal distractions",
                "visual_approach": "Minimalist layout with product focus",
                "key_elements": ["Product image", "Brand logo", "Simple background"],
                "cta_suggestion": "Shop Now",
                "target_emotion": "Trust",
                "competitive_advantage": "Professional presentation",
                "trend_alignment": ["Clean aesthetics", "Minimalist design"]
            },
            {
                "title": "Lifestyle Integration",
                "description": "Show product in real-life context",
                "detailed_concept": "Demonstrate how the product fits into daily life",
                "visual_approach": "Lifestyle photography with natural settings",
                "key_elements": ["People using product", "Real environments", "Authentic moments"],
                "cta_suggestion": "Experience the Difference",
                "target_emotion": "Aspiration",
                "competitive_advantage": "Authentic storytelling",
                "trend_alignment": ["User-generated content", "Authenticity"]
            }
        ]

    def _format_risk_assessment(self, risk_data) -> Optional[str]:
        """Format risk assessment data to string."""
        if not risk_data:
            return None
        if isinstance(risk_data, str):
            return risk_data
        if isinstance(risk_data, dict):
            level = risk_data.get("level", "Low")
            factors = risk_data.get("factors", [])
            if isinstance(factors, list):
                factors_str = ", ".join(factors)
                return f"Level: {level}, Factors: {factors_str}"
            else:
                return f"Level: {level}"
        return str(risk_data)

    def _format_competitive_differentiation(self, diff_data) -> List[str]:
        """Format competitive differentiation data to list."""
        if not diff_data:
            return []
        if isinstance(diff_data, list):
            return diff_data
        if isinstance(diff_data, str):
            return [diff_data]
        if isinstance(diff_data, dict):
            return list(diff_data.values())
        return [str(diff_data)]

    def _get_placeholder_concepts(self) -> List[AdConcept]:
        """Get placeholder AdConcept objects."""
        placeholder_data = self._get_placeholder_concept_data()
        concepts = []

        for data in placeholder_data:
            concept = AdConcept(
                concept_id=str(uuid.uuid4()),
                title=data["title"],
                description=data["description"],
                detailed_concept=data["detailed_concept"],
                visual_approach=data["visual_approach"],
                key_elements=data["key_elements"],
                cta_suggestion=data["cta_suggestion"],
                target_emotion=data["target_emotion"],
                quality_score=0.7,
                market_relevance_score=0.7,
                competitive_advantage=data["competitive_advantage"],
                trend_alignment=data["trend_alignment"]
            )
            concepts.append(concept)

        return concepts

    async def _analyze_product(self, product_images: List[bytes]) -> ProductAnalysis:
        """
        Analyze product from images using Gemini Vision.

        Args:
            product_images: List of product image bytes

        Returns:
            ProductAnalysis: Comprehensive product analysis
        """
        if not product_images:
            return ProductAnalysis(
                product_name="Unknown Product",
                category="General",
                key_features=[],
                target_audience="General audience",
                price_positioning="Medium",
                unique_selling_points=[],
                visual_characteristics={},
                market_opportunity="General market"
            )

        try:
            # Use first image for analysis (can be enhanced to analyze multiple)
            image_data = product_images[0]

            if not self.gemini_client:
                logger.warning("Gemini client not available for product analysis")
                return ProductAnalysis(
                    product_name="Analyzed Product",
                    category="Consumer Goods",
                    key_features=["Quality product", "Visual appeal"],
                    target_audience="General consumers",
                    price_positioning="Medium",
                    unique_selling_points=["Quality craftsmanship"],
                    visual_characteristics={"style": "Modern", "colors": "Various"},
                    market_opportunity="Growing market segment"
                )

            # Analyze product using Gemini Vision
            prompt = """Analyze this product image and provide detailed insights:

1. Product Name: What is the main product?
2. Category: What product category does this belong to?
3. Key Features: List 3-5 key features visible in the image
4. Target Audience: Who would be interested in this product?
5. Unique Selling Points: What makes this product special?
6. Visual Characteristics: Describe colors, style, materials, etc.
7. Market Opportunity: What market segment does this target?

Format as JSON:
{
    "product_name": "string",
    "category": "string",
    "key_features": ["feature1", "feature2"],
    "target_audience": "string",
    "unique_selling_points": ["usp1", "usp2"],
    "visual_characteristics": {"color": "value", "style": "value"},
    "market_opportunity": "string"
}"""

            # Convert bytes to base64 for Gemini
            import base64
            image_b64 = base64.b64encode(image_data).decode()

            import google.genai as genai

            response = self.gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=[
                    prompt,
                    genai.types.Part.from_bytes(data=image_data, mime_type="image/jpeg")
                ]
            )

            analysis_text = response.text

            # Parse JSON response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                product_data = json.loads(analysis_text[json_start:json_end])

                return ProductAnalysis(
                    product_name=product_data.get("product_name", "Analyzed Product"),
                    category=product_data.get("category", "Consumer Goods"),
                    key_features=product_data.get("key_features", ["Quality features"]),
                    target_audience=product_data.get("target_audience", "General audience"),
                    price_positioning="Medium",  # Can be enhanced
                    unique_selling_points=product_data.get("unique_selling_points", ["Quality product"]),
                    visual_characteristics=product_data.get("visual_characteristics", {"style": "Modern"}),
                    market_opportunity=product_data.get("market_opportunity", "Growing market")
                )
            else:
                # Fallback analysis
                return ProductAnalysis(
                    product_name="Product Analysis",
                    category="Consumer Goods",
                    key_features=["High quality", "Appealing design"],
                    target_audience="Target consumers",
                    price_positioning="Medium",
                    unique_selling_points=["Quality craftsmanship"],
                    visual_characteristics={"style": "Modern", "appeal": "High"},
                    market_opportunity="Target market segment"
                )

        except Exception as e:
            logger.error(f"Product analysis failed: {str(e)}")
            return ProductAnalysis(
                product_name="Product",
                category="General",
                key_features=["Quality product"],
                target_audience="General audience",
                price_positioning="Medium",
                unique_selling_points=["Good value"],
                visual_characteristics={"style": "Standard"},
                market_opportunity="General market"
            )

    async def _analyze_brand(self, website_url: Optional[str], logo_url: Optional[str]) -> Optional[BrandAnalysis]:
        """
        Analyze brand from website and logo.

        Args:
            website_url: Brand website URL
            logo_url: Brand logo URL

        Returns:
            BrandAnalysis: Comprehensive brand analysis
        """
        try:
            brand_info = {
                "brand_name": "Brand Analysis",
                "industry": "General Industry",
                "brand_personality": ["Professional", "Trustworthy"],
                "target_audience": "General audience",
                "competitors": ["Major competitors"],
                "brand_values": ["Quality", "Innovation"],
                "visual_identity": {"colors": "Brand colors", "style": "Modern"},
                "brand_positioning": "Market leader",
                "brand_values": ["Quality", "Customer satisfaction"],
                "visual_identity": {"logo_style": "Modern", "color_palette": "Professional"}
            }

            if website_url and self.gemini_client:
                # Analyze website content
                prompt = f"""Analyze the brand from this website: {website_url}

Provide insights on:
1. Brand name and industry
2. Brand personality traits (3-5 traits)
3. Target audience description
4. Brand values and positioning
5. Visual identity characteristics

Format as JSON with these keys: brand_name, industry, brand_personality, target_audience, brand_values, brand_positioning, visual_identity"""

                try:
                    # Use async method for better performance
                    response = await self.gemini_client.aio.models.generate_content(
                        model='gemini-2.0-flash-exp',  # More reliable model
                        contents=prompt,
                        config={
                            "temperature": 0.8,  # Higher creativity for concepts
                            "max_output_tokens": 4000,  # More space for detailed concepts
                        }
                    )
                    website_analysis = response.text

                    # Parse and merge with brand_info
                    json_start = website_analysis.find('{')
                    json_end = website_analysis.rfind('}') + 1

                    if json_start != -1 and json_end > json_start:
                        website_data = json.loads(website_analysis[json_start:json_end])
                        brand_info.update(website_data)
                except Exception as e:
                    logger.warning(f"Website analysis failed: {str(e)}")

            # Handle brand_values properly - ensure it's a list
            brand_values = brand_info.get("brand_values", ["Quality"])
            if isinstance(brand_values, dict):
                brand_values = list(brand_values.values())
            elif not isinstance(brand_values, list):
                brand_values = ["Quality"]

            # Handle target_audience properly - ensure it's a string
            target_audience = brand_info.get("target_audience", "General audience")
            if isinstance(target_audience, dict):
                demographics = target_audience.get("demographics", "General audience")
                psychographics = target_audience.get("psychographics", "")
                target_audience = f"{demographics}. {psychographics}"

            return BrandAnalysis(
                brand_name=brand_info.get("brand_name", "Brand"),
                industry=brand_info.get("industry", "General"),
                brand_personality=brand_info.get("brand_personality", ["Professional"]),
                target_audience=target_audience,
                competitors=brand_info.get("competitors", ["Competitors"]),
                brand_values=brand_values,
                visual_identity=brand_info.get("visual_identity", {"style": "Modern"}),
                brand_positioning=brand_info.get("brand_positioning", "Market player")
            )

        except Exception as e:
            logger.error(f"Brand analysis failed: {str(e)}")
            return None

    async def _research_competitors(self, product_analysis: Optional[ProductAnalysis],
                                  brand_analysis: Optional[BrandAnalysis]) -> List[CompetitorAnalysis]:
        """
        Research and analyze competitors.

        Args:
            product_analysis: Product analysis results
            brand_analysis: Brand analysis results

        Returns:
            List[CompetitorAnalysis]: List of competitor analyses
        """
        try:
            if not self.gemini_client:
                return [
                    CompetitorAnalysis(
                        competitor_name="Major Competitor",
                        website_url="https://competitor.com",
                        market_share=0.25,
                        strengths=["Strong brand recognition", "Wide distribution"],
                        weaknesses=["Higher pricing"],
                        ad_strategies=["Digital marketing focus"],
                        brand_positioning="Market leader",
                        target_audience="Premium segment"
                    )
                ]

            # Generate competitor research prompt
            category = product_analysis.category if product_analysis else "consumer goods"
            brand_name = brand_analysis.brand_name if brand_analysis else "the brand"

            prompt = f"""Research competitors for a {category} brand similar to {brand_name}.

Identify 2-3 main competitors and analyze:
1. Competitor name and basic info
2. Market share estimation
3. Key strengths and weaknesses
4. Advertising strategies they use
5. Brand positioning
6. Target audience

Format as JSON array:
[{{
    "competitor_name": "string",
    "market_share": 0.25,
    "strengths": ["strength1"],
    "weaknesses": ["weakness1"],
    "ad_strategies": ["strategy1"],
    "brand_positioning": "string",
    "target_audience": "string"
}}]"""

            # Use async method for better performance
            response = await self.gemini_client.aio.models.generate_content(
                model='gemini-2.0-flash-exp',  # More reliable model
                contents=prompt,
                config={
                    "temperature": 0.8,  # Higher creativity for concepts
                    "max_output_tokens": 4000,  # More space for detailed concepts
                }
            )
            analysis_text = response.text

            # Parse JSON response
            json_start = analysis_text.find('[')
            json_end = analysis_text.rfind(']') + 1

            if json_start != -1 and json_end > json_start:
                competitors_data = json.loads(analysis_text[json_start:json_end])

                competitors = []
                for comp_data in competitors_data[:3]:  # Limit to top 3
                    competitor = CompetitorAnalysis(
                        competitor_name=comp_data.get("competitor_name", "Competitor"),
                        website_url=f"https://{comp_data.get('competitor_name', 'competitor').lower().replace(' ', '')}.com",
                        market_share=comp_data.get("market_share", 0.2),
                        strengths=comp_data.get("strengths", ["Strong presence"]),
                        weaknesses=comp_data.get("weaknesses", ["Some limitations"]),
                        ad_strategies=comp_data.get("ad_strategies", ["Digital marketing"]),
                        brand_positioning=comp_data.get("brand_positioning", "Market player"),
                        target_audience=comp_data.get("target_audience", "General audience")
                    )
                    competitors.append(competitor)

                return competitors
            else:
                # Fallback competitors
                return [
                    CompetitorAnalysis(
                        competitor_name="Primary Competitor",
                        website_url="https://competitor1.com",
                        market_share=0.25,
                        strengths=["Brand recognition", "Distribution"],
                        weaknesses=["Higher prices"],
                        ad_strategies=["Social media marketing"],
                        brand_positioning="Premium brand",
                        target_audience="Premium consumers"
                    )
                ]

        except Exception as e:
            logger.error(f"Competitor research failed: {str(e)}")
            return []

    async def _analyze_market_trends(self, product_analysis: Optional[ProductAnalysis]) -> Optional[TrendAnalysis]:
        """
        Analyze current market trends.

        Args:
            product_analysis: Product analysis results

        Returns:
            TrendAnalysis: Market trend analysis
        """
        try:
            if not self.gemini_client:
                return TrendAnalysis(
                    current_trends=[
                        TrendData(trend="Sustainable products", impact="High", duration="Long-term"),
                        TrendData(trend="Digital marketing", impact="High", duration="Ongoing")
                    ],
                    emerging_trends=[
                        TrendData(trend="AI personalization", impact="Medium", duration="Emerging")
                    ],
                    seasonal_factors=["Holiday shopping seasons"],
                    platform_specific_trends={"instagram": ["Short-form video", "User-generated content"]},
                    consumer_behavior_shifts=["Preference for authentic content", "Mobile-first shopping"]
                )

            category = product_analysis.category if product_analysis else "consumer products"

            prompt = f"""Analyze current market trends for {category} industry.

Identify:
1. Current trends (3-5 most relevant)
2. Emerging trends (2-3 upcoming)
3. Seasonal factors affecting the market
4. Instagram-specific trends
5. Consumer behavior shifts

For each trend include: trend name, impact level, and duration.

Format as JSON:
{{
    "current_trends": [{{"trend": "string", "impact": "High/Medium/Low", "duration": "Long-term/Ongoing/Emerging"}}],
    "emerging_trends": [...],
    "seasonal_factors": ["factor1", "factor2"],
    "platform_specific_trends": {{"instagram": ["trend1", "trend2"]}},
    "consumer_behavior_shifts": ["shift1", "shift2"]
}}"""

            # Use async method for better performance
            response = await self.gemini_client.aio.models.generate_content(
                model='gemini-2.0-flash-exp',  # More reliable model
                contents=prompt,
                config={
                    "temperature": 0.8,  # Higher creativity for concepts
                    "max_output_tokens": 4000,  # More space for detailed concepts
                }
            )
            analysis_text = response.text

            # Parse JSON response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                trends_data = json.loads(analysis_text[json_start:json_end])

                current_trends = [
                    TrendData(
                        trend=trend.get("trend", "Market trend"),
                        impact=trend.get("impact", "Medium"),
                        duration=trend.get("duration", "Ongoing")
                    ) for trend in trends_data.get("current_trends", [])
                ]

                emerging_trends = [
                    TrendData(
                        trend=trend.get("trend", "Emerging trend"),
                        impact=trend.get("impact", "Medium"),
                        duration=trend.get("duration", "Emerging")
                    ) for trend in trends_data.get("emerging_trends", [])
                ]

                return TrendAnalysis(
                    current_trends=current_trends,
                    emerging_trends=emerging_trends,
                    seasonal_factors=trends_data.get("seasonal_factors", []),
                    platform_specific_trends=trends_data.get("platform_specific_trends", {"instagram": []}),
                    consumer_behavior_shifts=trends_data.get("consumer_behavior_shifts", [])
                )
            else:
                # Fallback trend analysis
                return TrendAnalysis(
                    current_trends=[
                        TrendData(trend="Digital transformation", impact="High", duration="Long-term"),
                        TrendData(trend="Sustainability focus", impact="High", duration="Ongoing")
                    ],
                    emerging_trends=[
                        TrendData(trend="AI integration", impact="Medium", duration="Emerging")
                    ],
                    seasonal_factors=["Holiday seasons", "Back-to-school"],
                    platform_specific_trends={"instagram": ["Reels", "Stories", "Shoppable posts"]},
                    consumer_behavior_shifts=["Mobile commerce growth", "Authentic content preference"]
                )

        except Exception as e:
            logger.error(f"Trend analysis failed: {str(e)}")
            return None

    async def _analyze_competitive_positioning(self, product_analysis: Optional[ProductAnalysis],
                                             brand_analysis: Optional[BrandAnalysis],
                                             competitors: List[CompetitorAnalysis]) -> Optional[CompetitivePositioning]:
        """
        Analyze competitive positioning using SWOT analysis.

        Args:
            product_analysis: Product analysis results
            brand_analysis: Brand analysis results
            competitors: List of competitor analyses

        Returns:
            CompetitivePositioning: SWOT-based positioning analysis
        """
        try:
            if not self.gemini_client:
                return CompetitivePositioning(
                    strengths=["Quality product", "Unique features"],
                    weaknesses=["New market entry"],
                    opportunities=["Growing market", "Digital trends"],
                    threats=["Established competitors"],
                    unique_value_proposition="High-quality innovative product",
                    competitive_advantages=["Superior quality", "Better user experience"],
                    market_position="Challenger brand",
                    recommended_positioning="Quality-focused differentiator"
                )

            # Prepare competitor summary
            competitor_summary = ""
            for comp in competitors[:3]:
                competitor_summary += f"- {comp.competitor_name}: {comp.brand_positioning} (market share: {comp.market_share})\n"

            prompt = f"""Analyze competitive positioning for a {product_analysis.category if product_analysis else 'consumer'} product.

Competitor Overview:
{competitor_summary}

Provide SWOT analysis and positioning insights:

1. Strengths (internal positive factors)
2. Weaknesses (internal negative factors)
3. Opportunities (external positive factors)
4. Threats (external negative factors)
5. Unique Value Proposition (what makes this product special)
6. Competitive Advantages (key differentiators)
7. Market Position (leader/follower/challenger)
8. Recommended Positioning Strategy

Format as JSON with these keys: strengths, weaknesses, opportunities, threats, unique_value_proposition, competitive_advantages, market_position, recommended_positioning

Each array field should contain 2-4 items."""

            # Use async method for better performance
            response = await self.gemini_client.aio.models.generate_content(
                model='gemini-2.0-flash-exp',  # More reliable model
                contents=prompt,
                config={
                    "temperature": 0.8,  # Higher creativity for concepts
                    "max_output_tokens": 4000,  # More space for detailed concepts
                }
            )
            analysis_text = response.text

            # Parse JSON response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                positioning_data = json.loads(analysis_text[json_start:json_end])

                # Handle data type conversions
                unique_value_proposition = positioning_data.get("unique_value_proposition", "Quality product offering")
                if isinstance(unique_value_proposition, list):
                    unique_value_proposition = " ".join(unique_value_proposition)

                recommended_positioning = positioning_data.get("recommended_positioning", "Quality differentiator")
                if isinstance(recommended_positioning, list):
                    recommended_positioning = " ".join(recommended_positioning)

                return CompetitivePositioning(
                    strengths=positioning_data.get("strengths", ["Quality focus"]),
                    weaknesses=positioning_data.get("weaknesses", ["Market awareness"]),
                    opportunities=positioning_data.get("opportunities", ["Market growth"]),
                    threats=positioning_data.get("threats", ["Competition"]),
                    unique_value_proposition=unique_value_proposition,
                    competitive_advantages=positioning_data.get("competitive_advantages", ["Product quality"]),
                    market_position=positioning_data.get("market_position", "Challenger"),
                    recommended_positioning=recommended_positioning
                )
            else:
                # Fallback positioning
                return CompetitivePositioning(
                    strengths=["Product quality", "Innovation"],
                    weaknesses=["Brand awareness"],
                    opportunities=["Market growth", "Digital channels"],
                    threats=["Established competitors"],
                    unique_value_proposition="Superior quality and innovation",
                    competitive_advantages=["Quality focus", "Customer experience"],
                    market_position="Challenger brand",
                    recommended_positioning="Quality and innovation leader"
                )

        except Exception as e:
            logger.error(f"Competitive positioning analysis failed: {str(e)}")
            return None

    async def _segment_market(self, product_analysis: Optional[ProductAnalysis],
                            trend_analysis: Optional[TrendAnalysis]) -> Optional[MarketSegmentation]:
        """
        Segment the market based on product and trend analysis.

        Args:
            product_analysis: Product analysis results
            trend_analysis: Trend analysis results

        Returns:
            MarketSegmentation: Market segmentation analysis
        """
        try:
            segments = [
                {
                    "segment_name": "Primary Target",
                    "characteristics": ["Core customers", "High engagement"],
                    "size": "Large",
                    "growth_potential": "High"
                },
                {
                    "segment_name": "Secondary Market",
                    "characteristics": ["Adjacent customers", "Medium engagement"],
                    "size": "Medium",
                    "growth_potential": "Medium"
                }
            ]

            return MarketSegmentation(
                segments=segments,
                primary_segment="Primary Target",
                segment_characteristics={
                    "demographics": "Target age groups and interests",
                    "behaviors": "Purchase patterns and preferences",
                    "needs": "Customer requirements and pain points"
                }
            )

        except Exception as e:
            logger.error(f"Market segmentation failed: {str(e)}")
            return None

    async def _generate_ads_parallel(self, concepts: List[AdConcept], market_context: MarketContext, product_images: Optional[List[bytes]] = None) -> List[GeneratedAd]:
        """
        Generate ads from concepts in parallel with enhanced concurrency control.

        Args:
            concepts: Ad concepts to generate ads for
            market_context: Market context for informed generation
            product_images: Original product images for reference in ad generation

        Returns:
            List[GeneratedAd]: Generated ad instances
        """
        logger.info(f"Generating {len(concepts)} ads in parallel...")

        if not concepts:
            return []

        # Implement optimized batch processing
        batch_size = min(len(concepts), 2)  # Process max 2 ads concurrently for stability
        generated_ads = []

        for i in range(0, len(concepts), batch_size):
            batch_concepts = concepts[i:i + batch_size]
            logger.info(f"Processing batch {i//batch_size + 1} with {len(batch_concepts)} concepts")

            # Create tasks for current batch
            tasks = []
            for concept in batch_concepts:
                task = self._generate_single_ad_with_retry(concept, market_context, product_images, max_retries=1)
                tasks.append(task)

            # Execute batch concurrently with timeout protection
            try:
                results = await asyncio.wait_for(
                    asyncio.gather(*tasks, return_exceptions=True),
                    timeout=60.0  # 1 minute timeout per batch
                )
            except asyncio.TimeoutError:
                logger.warning(f"Batch {i//batch_size + 1} timed out, using fallback ads")
                results = [Exception("Batch timeout") for _ in batch_concepts]

            # Process results
            for j, result in enumerate(results):
                concept_idx = i + j
                if isinstance(result, Exception):
                    logger.error(f"Failed to generate ad for concept {concept_idx}: {str(result)}")
                    # Create a failed ad placeholder
                    failed_ad = self._create_failed_ad(concepts[concept_idx])
                    generated_ads.append(failed_ad)
                else:
                    generated_ads.append(result)

            # Minimal delay between batches to prevent API throttling
            if i + batch_size < len(concepts):
                await asyncio.sleep(0.2)

        logger.info(f"Completed parallel generation of {len(generated_ads)} ads")
        return generated_ads

    def _create_failed_ad(self, concept: AdConcept) -> GeneratedAd:
        """Create a placeholder ad when generation fails."""
        return GeneratedAd(
            id=f"failed_{concept.concept_id}_{uuid.uuid4().hex[:8]}",
            concept_id=concept.concept_id,
            image_url="",  # No image generated
            raw_base64="",  # No base64 data
            concept=concept,
            market_insights=None,
            quality_score=0.0,
            generation_timestamp=datetime.now(),
            aspect_ratio="1:1",
            status="failed"
        )

    async def generate_multiple_ads_with_progress(self, concepts: List[AdConcept],
                                                 market_context: MarketContext,
                                                 progress_callback=None) -> List[GeneratedAd]:
        """
        Generate multiple ads with progress tracking and enhanced error handling.

        Args:
            concepts: Ad concepts to generate
            market_context: Market context
            progress_callback: Optional callback function for progress updates

        Returns:
            List of generated ads
        """
        logger.info(f"Starting multi-ad generation for {len(concepts)} concepts")

        total_concepts = len(concepts)
        generated_ads = []
        successful_generations = 0
        failed_generations = 0

        # Update initial progress
        if progress_callback:
            await progress_callback(0, total_concepts, "Starting ad generation...")

        # Process in smaller batches for better progress tracking
        batch_size = 2

        for i in range(0, total_concepts, batch_size):
            batch_concepts = concepts[i:i + batch_size]
            batch_start_idx = i

            if progress_callback:
                await progress_callback(
                    successful_generations,
                    total_concepts,
                    f"Processing concepts {batch_start_idx + 1}-{min(batch_start_idx + batch_size, total_concepts)}..."
                )

            # Generate batch
            batch_tasks = []
            for concept in batch_concepts:
                task = self._generate_single_ad_with_retry(concept, market_context)
                batch_tasks.append(task)

            # Execute batch with timeout protection
            try:
                results = await asyncio.wait_for(
                    asyncio.gather(*batch_tasks, return_exceptions=True),
                    timeout=120.0  # 2 minute timeout per batch
                )
            except asyncio.TimeoutError:
                logger.warning(f"Batch {i//batch_size + 1} timed out, creating failed ads")
                results = [Exception("Generation timeout") for _ in batch_concepts]

            # Process batch results
            for j, result in enumerate(results):
                concept_idx = batch_start_idx + j

                if isinstance(result, Exception):
                    logger.error(f"Failed to generate ad for concept {concept_idx}: {str(result)}")
                    failed_ad = self._create_failed_ad(concepts[concept_idx])
                    generated_ads.append(failed_ad)
                    failed_generations += 1
                else:
                    generated_ads.append(result)
                    successful_generations += 1

            # Update progress after each batch
            if progress_callback:
                await progress_callback(
                    successful_generations,
                    total_concepts,
                    f"Completed {successful_generations}/{total_concepts} ads"
                )

        # Final progress update
        if progress_callback:
            await progress_callback(
                successful_generations,
                total_concepts,
                f"Generation complete: {successful_generations} successful, {failed_generations} failed"
            )

        logger.info(f"Multi-ad generation completed: {successful_generations}/{total_concepts} successful")
        return generated_ads

    async def _generate_single_ad_with_retry(self, concept: AdConcept, market_context: MarketContext,
                                           product_images: Optional[List[bytes]] = None, max_retries: int = 2) -> GeneratedAd:
        """
        Generate a single ad with retry logic for reliability.

        Args:
            concept: Ad concept
            market_context: Market context
            product_images: Original product images for reference
            max_retries: Maximum number of retry attempts

        Returns:
            Generated ad
        """
        last_exception = None

        for attempt in range(max_retries + 1):
            try:
                return await self._generate_single_ad(concept, market_context, product_images)
            except Exception as e:
                last_exception = e
                if attempt < max_retries:
                    logger.warning(f"Ad generation attempt {attempt + 1} failed for concept {concept.concept_id}: {str(e)}")
                    # Exponential backoff
                    await asyncio.sleep(2 ** attempt)
                else:
                    logger.error(f"All {max_retries + 1} attempts failed for concept {concept.concept_id}")

        # If all retries failed, raise the last exception
        raise last_exception

    async def _generate_single_ad(self, concept: AdConcept, market_context: MarketContext, product_images: Optional[List[bytes]] = None) -> GeneratedAd:
        """
        Generate a single ad from a concept with optimized image generation.

        Args:
            concept: Ad concept to generate
            market_context: Market context
            product_images: Original product images for reference

        Returns:
            GeneratedAd: Generated ad instance with real image
        """
        logger.info(f"Generating ad for concept: {concept.title}")

        try:
            # Use shared image processing service instance for better performance
            if not hasattr(self, 'image_service') or self.image_service is None:
                from agent.services import ImageProcessingService
                self.image_service = ImageProcessingService()

            # Generate the ad image with timeout protection
            try:
                generated_image = await asyncio.wait_for(
                    self.image_service.generate_ad_image(concept, "1:1", product_images),
                    timeout=30.0  # 30 second timeout per image
                )
            except asyncio.TimeoutError:
                logger.warning(f"Image generation timed out for concept {concept.title}, using placeholder")
                generated_image = self.image_service._get_placeholder_generated_image(concept, "1:1")

            # Quick quality assessment (simplified for speed)
            quality_score = 0.8 if generated_image.get("base64_data") else 0.6

            # Extract relevant market insights for this ad
            market_insights = self._extract_relevant_insights(concept, market_context)

            ad_id = f"ad_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{abs(hash(concept.title)) % 1000}"

            return GeneratedAd(
                id=ad_id,
                concept_id=concept.concept_id,
                image_url=generated_image.get("image_url", ""),
                raw_base64=generated_image.get("base64_data", ""),
                concept=concept,
                market_insights=market_insights,
                quality_score=quality_score,
                generation_timestamp=datetime.now(),
                aspect_ratio="1:1",
                status="completed"
            )

        except Exception as e:
            logger.error(f"Failed to generate ad for concept {concept.title}: {str(e)}")

            # Return failed ad with concept data
            ad_id = f"ad_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{abs(hash(concept.title)) % 1000}"
            return GeneratedAd(
                id=ad_id,
                concept_id=concept.concept_id,
                image_url="",
                raw_base64="",
                concept=concept,
                market_insights=None,
                quality_score=0.0,
                generation_timestamp=datetime.now(),
                aspect_ratio="1:1",
                status="failed",
                error_message=str(e)
            )

    async def _calculate_ad_quality(self, concept: AdConcept, generated_image: Dict[str, Any], market_context: MarketContext) -> float:
        """Calculate the quality score of a generated ad."""
        try:
            from agent.services import QualityValidationService
            quality_service = QualityValidationService()

            # Create a mock ad object for quality validation
            mock_ad = type('MockAd', (), {
                'id': f"mock_{concept.concept_id}",
                'concept': concept,
                'image_url': generated_image.get('image_url', ''),
                'raw_base64': generated_image.get('base64_data', ''),
                'concept_id': concept.concept_id,
                'status': 'completed'
            })()

            validation_result = await quality_service.validate_ad_comprehensive(mock_ad, None, market_context)
            return validation_result.overall_score

        except Exception as e:
            logger.warning(f"Quality calculation failed: {str(e)}")
            return 0.7  # Default medium quality score

    def _extract_relevant_insights(self, concept: AdConcept, market_context: MarketContext) -> Dict[str, Any]:
        """Extract relevant market insights for the specific ad concept."""
        try:
            insights = {}

            # Extract relevant trend information
            if market_context.trend_analysis:
                trend_analysis = market_context.trend_analysis
                insights['trend_relevance'] = {
                    'current_stage': getattr(trend_analysis, 'current_stage', 'Unknown'),
                    'impact_level': getattr(trend_analysis, 'impact', 'Medium'),
                    'social_media_relevance': getattr(trend_analysis, 'social_media_relevance', 'Moderate')
                }

            # Extract relevant competitor information
            if market_context.competitor_analysis:
                top_competitors = market_context.competitor_analysis[:3]
                insights['key_competitors'] = [
                    {
                        'name': getattr(comp, 'competitor_name', 'Unknown'),
                        'market_share': getattr(comp, 'market_share', 0),
                        'strengths': getattr(comp, 'strengths', [])[:2]
                    } for comp in top_competitors
                ]

            return insights

        except Exception as e:
            logger.warning(f"Failed to extract insights: {str(e)}")
            return {}

    def _generate_performance_predictions(self, concept: AdConcept, market_context: MarketContext) -> Dict[str, Any]:
        """Generate performance predictions for the ad."""
        return {
            'estimated_engagement_rate': 0.08,
            'predicted_conversion_rate': 0.03,
            'target_audience_reach': 'Medium',
            'seasonal_performance': 'Consistent'
        }

    def _generate_ab_test_suggestions(self, concept: AdConcept) -> List[str]:
        """Generate A/B test suggestions for the ad."""
        return [
            "Test different CTA placements",
            "Compare color variations",
            "Test alternative headlines",
            "Compare different image compositions"
        ]

    def _generate_optimization_recommendations(self, concept: AdConcept, quality_score: float) -> List[str]:
        """Generate optimization recommendations based on quality score."""
        recommendations = []

        if quality_score < 0.6:
            recommendations.extend([
                "Improve image composition and visual hierarchy",
                "Enhance text readability and contrast",
                "Strengthen call-to-action visibility"
            ])
        elif quality_score < 0.8:
            recommendations.extend([
                "Refine color scheme for better brand alignment",
                "Optimize text length and messaging clarity"
            ])
        else:
            recommendations.append("Ad quality is excellent - focus on testing and scaling")

        return recommendations

    async def get_generation_status(self, job_id: str) -> Dict[str, Any]:
        """
        Get the status of an ad generation job.

        Args:
            job_id: Job identifier

        Returns:
            Dict containing job status and progress
        """
        # Placeholder implementation - will be replaced with actual status tracking
        return {
            "job_id": job_id,
            "status": "completed",
            "progress": 100,
            "generated_ads": []
        }
