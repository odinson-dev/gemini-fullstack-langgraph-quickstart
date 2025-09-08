"""
Market Analysis Service - Analyzes products, brands, and market trends.

This service uses AI vision and web research to understand products,
analyze brand positioning, and identify market opportunities.
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass
import logging
import os
import json
import base64
from io import BytesIO

import google.genai as genai
from PIL import Image
import requests
from bs4 import BeautifulSoup
import re

from ..models.ad_models import ProductAnalysis, BrandAnalysis, TrendAnalysis

logger = logging.getLogger(__name__)


@dataclass
class MarketAnalysisService:
    """
    Service for comprehensive market analysis including product, brand, and trend analysis.
    """

    def __init__(self, gemini_client=None, api_key=None):
        """
        Initialize the Market Analysis Service.

        Args:
            gemini_client: Optional Gemini API client for AI-powered analysis
            api_key: Optional Gemini API key (will use env var if not provided)
        """
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            logger.warning("No Google API key found. Set GOOGLE_API_KEY environment variable.")

        if gemini_client:
            self.gemini_client = gemini_client
        else:
            if self.api_key:
                # API key is passed directly to Client
                self.gemini_client = genai.Client(api_key=self.api_key)
                self.vision_client = genai.Client(api_key=self.api_key)  # For vision tasks
            else:
                self.gemini_client = None
                self.vision_client = None

    async def analyze_product(self, product_images: List[bytes]) -> ProductAnalysis:
        """
        Analyze product images using AI vision to extract features and target audience.

        Args:
            product_images: List of product image data

        Returns:
            ProductAnalysis: Comprehensive product analysis
        """
        logger.info(f"Analyzing {len(product_images)} product images")

        if not self.vision_client:
            logger.warning("Gemini vision client not available, returning placeholder analysis")
            return self._get_placeholder_product_analysis()

        try:
            # Prepare images for analysis
            image_parts = []
            for i, image_data in enumerate(product_images[:3]):  # Limit to first 3 images
                try:
                    # Convert bytes to PIL Image
                    image = Image.open(BytesIO(image_data))

                    # Convert to base64 for Gemini
                    buffered = BytesIO()
                    image.save(buffered, format="JPEG")
                    img_base64 = base64.b64encode(buffered.getvalue()).decode()

                    image_parts.append({
                        "mime_type": "image/jpeg",
                        "data": img_base64
                    })
                except Exception as e:
                    logger.warning(f"Failed to process image {i}: {str(e)}")
                    continue

            if not image_parts:
                logger.warning("No valid images found, returning placeholder")
                return self._get_placeholder_product_analysis()

            # Create comprehensive product analysis prompt
            prompt = self._get_product_analysis_prompt()

            # Prepare content for Gemini
            contents = [prompt]
            for img_part in image_parts:
                contents.append(img_part)

            # Generate analysis
            response = self.vision_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=contents
            )
            analysis_text = response.text

            # Parse the analysis into structured data
            return self._parse_product_analysis(analysis_text)

        except Exception as e:
            logger.error(f"Product analysis failed: {str(e)}")
            return self._get_placeholder_product_analysis()

    def _get_product_analysis_prompt(self) -> str:
        """Get the prompt for product analysis."""
        return """Analyze this product image(s) and provide a comprehensive analysis for creating effective Instagram advertisements. Focus on:

1. **Product Identification**:
   - What is the main product shown?
   - What category does it belong to?
   - What is the product's primary function or purpose?

2. **Key Features & Benefits**:
   - List the most prominent physical features
   - Identify unique selling points
   - What benefits would appeal to customers?

3. **Target Audience**:
   - Who would be most interested in this product?
   - Age range, gender, lifestyle, interests
   - What problems does this product solve for them?

4. **Price Positioning**:
   - Would this be considered budget, mid-range, or premium?
   - What price range would customers expect?

5. **Visual Characteristics**:
   - Colors, shapes, textures, styling
   - Overall aesthetic and design elements
   - How would you describe the visual appeal?

6. **Market Opportunity**:
   - Why would this product work well on Instagram?
   - What kind of engagement would it generate?
   - Any unique angles for marketing?

Please provide detailed, specific answers that would be useful for creating compelling Instagram ad copy and visuals. Be creative and insightful in your analysis.

Format your response as a JSON object with these exact keys:
{
  "product_name": "string",
  "category": "string",
  "key_features": ["array", "of", "features"],
  "target_audience": "string",
  "price_positioning": "string",
  "unique_selling_points": ["array", "of", "points"],
  "visual_characteristics": {"color": "description", "style": "description", etc.},
  "market_opportunity": "string"
}"""

    def _parse_product_analysis(self, analysis_text: str) -> ProductAnalysis:
        """Parse the AI analysis into ProductAnalysis dataclass."""
        try:
            # Try to extract JSON from the response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                json_str = analysis_text[json_start:json_end]
                analysis_data = json.loads(json_str)

                return ProductAnalysis(
                    product_name=analysis_data.get("product_name", "Unknown Product"),
                    category=analysis_data.get("category", "General"),
                    key_features=analysis_data.get("key_features", []),
                    target_audience=analysis_data.get("target_audience", "General audience"),
                    price_positioning=analysis_data.get("price_positioning", "Mid-range"),
                    unique_selling_points=analysis_data.get("unique_selling_points", []),
                    visual_characteristics=analysis_data.get("visual_characteristics", {}),
                    market_opportunity=analysis_data.get("market_opportunity", "High potential for Instagram marketing")
                )
            else:
                # Fallback parsing if JSON not found
                logger.warning("Could not parse JSON from analysis, using fallback")
                return self._get_placeholder_product_analysis()

        except Exception as e:
            logger.error(f"Failed to parse product analysis: {str(e)}")
            return self._get_placeholder_product_analysis()

    def _get_placeholder_product_analysis(self) -> ProductAnalysis:
        """Get placeholder product analysis when AI analysis fails."""
        return ProductAnalysis(
            product_name="Analyzed Product",
            category="Consumer Goods",
            key_features=["High quality", "Modern design", "Practical functionality"],
            target_audience="Young professionals and families",
            price_positioning="Mid-range",
            unique_selling_points=["Quality craftsmanship", "Versatile use", "Modern aesthetics"],
            visual_characteristics={"style": "Modern and clean", "colors": "Neutral tones"},
            market_opportunity="Strong potential for lifestyle and product demonstration content"
        )

    async def analyze_brand(self, website_url: str, logo_data: Optional[bytes] = None) -> BrandAnalysis:
        """
        Analyze brand from website and logo to understand positioning and personality.

        Args:
            website_url: Brand website URL
            logo_data: Optional logo image data

        Returns:
            BrandAnalysis: Comprehensive brand analysis
        """
        logger.info(f"Analyzing brand from website: {website_url}")

        try:
            # Scrape website content
            website_content = await self._scrape_website(website_url)

            # Analyze logo if provided
            logo_analysis = {}
            if logo_data and self.vision_client:
                logo_analysis = await self._analyze_logo(logo_data)

            # Use Gemini to analyze brand from website content and logo
            if self.gemini_client:
                brand_analysis = await self._analyze_brand_with_ai(website_content, logo_analysis)
                return brand_analysis
            else:
                logger.warning("Gemini client not available, using basic analysis")
                return self._analyze_brand_basic(website_content, logo_analysis)

        except Exception as e:
            logger.error(f"Brand analysis failed: {str(e)}")
            return self._get_placeholder_brand_analysis()

    async def _scrape_website(self, url: str) -> Dict[str, Any]:
        """Scrape website content for brand analysis."""
        try:
            # Ensure URL has protocol
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }

            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract key information
            title = soup.title.string if soup.title else ""
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            description = meta_desc['content'] if meta_desc else ""

            # Extract main headings and content
            headings = [h.get_text().strip() for h in soup.find_all(['h1', 'h2', 'h3'])][:10]
            paragraphs = [p.get_text().strip() for p in soup.find_all('p') if len(p.get_text().strip()) > 50][:5]

            # Extract brand name from title or domain
            brand_name = self._extract_brand_name(url, title)

            return {
                'url': url,
                'title': title,
                'description': description,
                'headings': headings,
                'paragraphs': paragraphs,
                'brand_name': brand_name,
                'full_text': ' '.join(headings + paragraphs)
            }

        except Exception as e:
            logger.warning(f"Failed to scrape website {url}: {str(e)}")
            return {
                'url': url,
                'title': '',
                'description': '',
                'headings': [],
                'paragraphs': [],
                'brand_name': self._extract_brand_name(url, ''),
                'full_text': ''
            }

    def _extract_brand_name(self, url: str, title: str) -> str:
        """Extract brand name from URL or title."""
        # Try to get domain name
        domain_match = re.search(r'https?://(?:www\.)?([^./]+)', url)
        if domain_match:
            domain = domain_match.group(1)
            # Convert domain to title case
            return ' '.join(word.capitalize() for word in domain.split('-'))

        # Fallback to title-based extraction
        if title:
            # Take first few words of title
            words = title.split()[:3]
            return ' '.join(words)

        return "Unknown Brand"

    async def _analyze_logo(self, logo_data: bytes) -> Dict[str, Any]:
        """Analyze logo using Gemini Vision."""
        try:
            # Convert logo to base64
            image = Image.open(BytesIO(logo_data))
            buffered = BytesIO()
            image.save(buffered, format="PNG")
            logo_base64 = base64.b64encode(buffered.getvalue()).decode()

            prompt = """Analyze this logo and provide insights for brand positioning:

1. **Visual Style**: Describe the overall aesthetic (modern, classic, minimalist, etc.)
2. **Color Scheme**: List main colors and their psychological impact
3. **Typography**: If text is visible, describe the font style
4. **Brand Personality**: What personality traits does the logo convey?
5. **Target Audience**: What demographic does this logo appeal to?

Format as JSON:
{
  "visual_style": "description",
  "colors": ["color1", "color2"],
  "typography": "description",
  "personality": ["trait1", "trait2"],
  "target_demographic": "description"
}"""

            import google.genai as genai

            response = self.vision_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=[
                prompt,
                genai.types.Part.from_bytes(data=buffered.getvalue(), mime_type="image/png")
            ])

            # Parse JSON response
            analysis_text = response.text
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                return json.loads(analysis_text[json_start:json_end])

            return {}

        except Exception as e:
            logger.warning(f"Logo analysis failed: {str(e)}")
            return {}

    async def _analyze_brand_with_ai(self, website_content: Dict[str, Any], logo_analysis: Dict[str, Any]) -> BrandAnalysis:
        """Use Gemini to analyze brand from website content and logo."""
        try:
            prompt = f"""Analyze this brand based on the website content and logo analysis provided:

WEBSITE CONTENT:
Title: {website_content.get('title', '')}
Description: {website_content.get('description', '')}
Headings: {', '.join(website_content.get('headings', []))}
Content: {website_content.get('full_text', '')[:1000]}...

LOGO ANALYSIS:
{json.dumps(logo_analysis, indent=2)}

Based on this information, provide a comprehensive brand analysis:

1. **Brand Name**: Extract or confirm the brand name
2. **Industry**: What industry is this brand in?
3. **Brand Personality**: What personality traits does the brand convey?
4. **Target Audience**: Who is the primary target audience?
5. **Brand Values**: What values does the brand promote?
6. **Competitors**: Who are the main competitors?
7. **Brand Positioning**: How does the brand position itself?

Format as JSON:
{{
  "brand_name": "string",
  "industry": "string",
  "brand_personality": ["trait1", "trait2"],
  "target_audience": "string",
  "brand_values": ["value1", "value2"],
  "competitors": ["competitor1", "competitor2"],
  "brand_positioning": "string",
  "visual_identity": {{"colors": ["color1"], "style": "description"}}
}}"""

            response = self.gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            analysis_text = response.text

            # Parse JSON response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                analysis_data = json.loads(analysis_text[json_start:json_end])

                return BrandAnalysis(
                    brand_name=analysis_data.get("brand_name", website_content.get("brand_name", "Unknown Brand")),
                    industry=analysis_data.get("industry", "General"),
                    brand_personality=analysis_data.get("brand_personality", ["Professional"]),
                    target_audience=analysis_data.get("target_audience", "General audience"),
                    competitors=analysis_data.get("competitors", []),
                    brand_values=analysis_data.get("brand_values", ["Quality"]),
                    visual_identity=analysis_data.get("visual_identity", {}),
                    brand_positioning=analysis_data.get("brand_positioning", "Market competitor")
                )

        except Exception as e:
            logger.error(f"AI brand analysis failed: {str(e)}")

        # Fallback to basic analysis
        return self._analyze_brand_basic(website_content, logo_analysis)

    def _analyze_brand_basic(self, website_content: Dict[str, Any], logo_analysis: Dict[str, Any]) -> BrandAnalysis:
        """Basic brand analysis without AI."""
        brand_name = website_content.get("brand_name", "Unknown Brand")

        # Extract industry from content
        content = website_content.get('full_text', '').lower()
        industries = {
            'technology': ['tech', 'software', 'digital', 'app', 'platform'],
            'fashion': ['fashion', 'clothing', 'wear', 'style'],
            'food': ['food', 'restaurant', 'cuisine', 'dining'],
            'health': ['health', 'fitness', 'wellness', 'medical'],
            'beauty': ['beauty', 'cosmetics', 'skincare', 'makeup']
        }

        industry = "General"
        for ind, keywords in industries.items():
            if any(keyword in content for keyword in keywords):
                industry = ind.capitalize()
                break

        return BrandAnalysis(
            brand_name=brand_name,
            industry=industry,
            brand_personality=["Professional", "Reliable"],
            target_audience="General consumers",
            competitors=[],
            brand_values=["Quality", "Innovation"],
            visual_identity=logo_analysis,
            brand_positioning="Established brand in the market"
        )

    def _get_placeholder_brand_analysis(self) -> BrandAnalysis:
        """Get placeholder brand analysis when analysis fails."""
        return BrandAnalysis(
            brand_name="Analyzed Brand",
            industry="General",
            brand_personality=["Professional", "Innovative"],
            target_audience="General consumers",
            competitors=["Major competitors in the space"],
            brand_values=["Quality", "Customer satisfaction"],
            visual_identity={"style": "Modern and clean"},
            brand_positioning="Competitive player in the market"
        )

    async def analyze_market_trends(self, product_category: str, research_context: str = None) -> TrendAnalysis:
        """
        Analyze current market trends relevant to the product category.
        Uses web scraping and reflection when research_context is provided.

        Args:
            product_category: Product category to analyze trends for
            research_context: Optional research context from web scraping and reflection

        Returns:
            TrendAnalysis: Current market trends and insights
        """
        logger.info(f"Analyzing market trends for category: {product_category}")

        if not self.gemini_client:
            logger.warning("Gemini client not available, returning placeholder trend analysis")
            return self._get_placeholder_trend_analysis()

        try:
            if research_context:
                # Use the provided research context from web scraping and reflection
                logger.info("Using research context from web scraping and reflection")
                trend_insights = [await self._research_trend_with_context(research_context)]
            else:
                # Generate trend research queries
                trend_queries = self._generate_trend_queries(product_category)

                # Perform web research for each query
                trend_insights = []
                for query in trend_queries[:3]:  # Limit to 3 queries for efficiency
                    insights = await self._research_trend(query)
                    trend_insights.append(insights)

            # Synthesize trend analysis
            return await self._synthesize_trend_analysis(product_category, trend_insights)

        except Exception as e:
            logger.error(f"Trend analysis failed: {str(e)}")
            return self._get_placeholder_trend_analysis()

    def _generate_trend_queries(self, product_category: str) -> List[str]:
        """Generate relevant trend research queries."""
        base_queries = [
            f"{product_category} market trends 2024",
            f"{product_category} consumer behavior changes",
            f"emerging trends in {product_category} industry",
            f"{product_category} Instagram marketing trends",
            f"future of {product_category} market"
        ]
        return base_queries

    async def _research_trend(self, query: str) -> Dict[str, Any]:
        """Research a specific trend using enhanced analysis."""
        try:
            # For now, use enhanced basic analysis
            # TODO: Re-enable deep LangGraph research once graph compilation is fixed
            return await self._enhanced_trend_research(query)
        except Exception as e:
            logger.warning(f"Enhanced research failed for trend '{query}', falling back to basic analysis: {str(e)}")
            return await self._basic_trend_research(query)

    async def _basic_trend_research(self, query: str) -> Dict[str, Any]:
        """Fallback basic trend research using Gemini."""
        try:
            import google.genai as genai

            client = genai.Client(api_key=self.api_key)

            prompt = f"""Research the following trend and provide insights:

Query: {query}

Please analyze current market trends and provide:
1. Key findings from recent research
2. Impact level (High/Medium/Low)
3. Expected duration of the trend
4. Relevance to social media marketing

Format as JSON:
{{
  "findings": "summary of key findings",
  "impact": "High/Medium/Low",
  "duration": "expected duration",
  "social_media_relevance": "how relevant to Instagram marketing"
}}"""

            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config={"temperature": 0}
            )

            response_text = response.text
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                return json.loads(response_text[json_start:json_end])
            else:
                return {
                    "findings": response_text[:200],
                    "impact": "Medium",
                    "duration": "6 months",
                    "social_media_relevance": "Moderate relevance to Instagram marketing"
                }
        except Exception as e:
            logger.error(f"Basic trend research failed: {str(e)}")
            return {
                "findings": f"Research on trend: {query}",
                "impact": "Medium",
                "duration": "6 months",
                "social_media_relevance": "Moderate relevance to Instagram marketing"
            }

    async def _enhanced_trend_research(self, query: str) -> Dict[str, Any]:
        """Enhanced trend research using multiple analysis perspectives."""
        try:
            import google.genai as genai

            client = genai.Client(api_key=self.api_key)

            # Create a more comprehensive research prompt
            enhanced_prompt = f"""Conduct comprehensive market trend analysis for: {query}

Please provide detailed analysis covering:

1. CURRENT MARKET STATUS:
   - Current adoption rates and market penetration
   - Key players and market leaders
   - Recent developments and news

2. MARKET IMPACT ASSESSMENT:
   - Economic impact (High/Medium/Low)
   - Industry disruption potential
   - Consumer behavior changes

3. TREND LIFECYCLE ANALYSIS:
   - Current stage (Emerging/Growth/Mature/Declining)
   - Expected duration and timeline
   - Growth rate projections

4. COMPETITIVE LANDSCAPE:
   - Market share distribution
   - Competitive advantages of key players
   - Barriers to entry

5. SOCIAL MEDIA & DIGITAL MARKETING IMPLICATIONS:
   - Relevance to Instagram marketing strategies
   - Content opportunities and challenges
   - Audience engagement potential
   - Influencer marketing alignment

6. FUTURE PROJECTIONS:
   - Short-term (6 months) outlook
   - Medium-term (1-2 years) projections
   - Long-term (3-5 years) potential

Format as detailed JSON with comprehensive insights."""

            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=enhanced_prompt,
                config={"temperature": 0.1}
            )

            response_text = response.text
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                result = json.loads(response_text[json_start:json_end])

                # Ensure we have the expected fields
                enhanced_result = {
                    "findings": result.get("findings", result.get("CURRENT_MARKET_STATUS", f"Analysis of {query}")),
                    "impact": result.get("impact", result.get("ECONOMIC_IMPACT", "Medium")),
                    "duration": result.get("duration", result.get("TREND_DURATION", "6-12 months")),
                    "social_media_relevance": result.get("social_media_relevance", result.get("DIGITAL_IMPLICATIONS", "Relevant for digital marketing")),
                    "market_data": result.get("market_data", {}),
                    "competitive_landscape": result.get("competitive_landscape", {}),
                    "future_projections": result.get("future_projections", {})
                }

                return enhanced_result
            else:
                return {
                    "findings": f"Enhanced analysis of trend: {query}",
                    "impact": "Medium",
                    "duration": "6-12 months",
                    "social_media_relevance": "Strong relevance for social media marketing",
                    "market_data": {"status": "analyzed"},
                    "competitive_landscape": {"status": "analyzed"},
                    "future_projections": {"outlook": "positive"}
                }

        except Exception as e:
            logger.warning(f"Enhanced trend research failed: {str(e)}")
            return await self._basic_trend_research(query)

    async def _research_trend_with_context(self, research_context: str) -> Dict[str, Any]:
        """Research trends using the provided research context from web scraping and reflection."""
        try:
            import google.genai as genai

            client = genai.Client(api_key=self.api_key)

            # Create a comprehensive analysis using the research context
            context_prompt = f"""Analyze the following research context to extract key market trend insights:

Research Context:
{research_context[:3000]}  # Limit context length

Please extract and analyze:
1. Current market trends and their impact
2. Future projections and expected duration
3. Social media and digital marketing implications
4. Key statistics and data points from the research

Format as JSON with comprehensive insights."""

            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=context_prompt,
                config={"temperature": 0.1}
            )

            response_text = response.text
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                result = json.loads(response_text[json_start:json_end])

                # Ensure expected fields
                enhanced_result = {
                    "findings": result.get("findings", "Analysis from research context"),
                    "impact": result.get("impact", "Medium"),
                    "duration": result.get("duration", "6-12 months"),
                    "social_media_relevance": result.get("social_media_relevance", "Relevant for digital marketing"),
                    "key_statistics": result.get("key_statistics", []),
                    "future_projections": result.get("future_projections", "Further research needed")
                }

                return enhanced_result
            else:
                return {
                    "findings": "Analysis from provided research context",
                    "impact": "Medium",
                    "duration": "6-12 months",
                    "social_media_relevance": "Strong relevance for social media marketing",
                    "key_statistics": "Data extracted from research",
                    "future_projections": "Positive growth trajectory expected"
                }

        except Exception as e:
            logger.warning(f"Trend research with context failed: {str(e)}")
            return {
                "findings": "Research context analysis",
                "impact": "Medium",
                "duration": "6 months",
                "social_media_relevance": "Relevant for digital marketing",
                "key_statistics": "Analysis in progress",
                "future_projections": "Further research needed"
            }

    def _extract_research_insights(self, research_result: Any, original_query: str) -> Dict[str, Any]:
        """Extract structured insights from deep research results."""
        try:
            # Extract the main content from research result
            research_content = ""
            if hasattr(research_result, 'content'):
                research_content = str(research_result.content)
            elif hasattr(research_result, 'answer'):
                research_content = str(research_result.answer)
            elif isinstance(research_result, str):
                research_content = research_result
            else:
                research_content = str(research_result)

            # Use Gemini to structure the research insights
            import google.genai as genai
            client = genai.Client(api_key=self.api_key)

            structure_prompt = f"""Analyze the following research results and extract key insights:

Research Topic: {original_query}

Research Content:
{research_content[:4000]}  # Limit content length

Please provide a structured analysis:
1. Key findings from the research
2. Market impact assessment (High/Medium/Low)
3. Expected trend duration
4. Social media marketing relevance
5. Key data points and statistics
6. Future projections

Format as JSON:
{{
  "findings": "comprehensive summary of findings",
  "impact": "High/Medium/Low",
  "duration": "expected duration with reasoning",
  "social_media_relevance": "detailed analysis of social media implications",
  "key_statistics": "important data points found",
  "future_projections": "predictions and outlook"
}}"""

            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=structure_prompt,
                config={"temperature": 0.1}
            )

            response_text = response.text
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                structured_data = json.loads(response_text[json_start:json_end])
                return structured_data
            else:
                return {
                    "findings": f"Deep research conducted on: {original_query}",
                    "impact": "High",
                    "duration": "12-18 months",
                    "social_media_relevance": "Strong relevance for social media marketing strategies",
                    "key_statistics": "Multiple data sources analyzed",
                    "future_projections": "Positive growth trajectory expected"
                }

        except Exception as e:
            logger.warning(f"Failed to extract research insights: {str(e)}")
            return {
                "findings": f"Research analysis for: {original_query}",
                "impact": "Medium",
                "duration": "6-12 months",
                "social_media_relevance": "Relevant for digital marketing",
                "key_statistics": "Analysis in progress",
                "future_projections": "Further research needed"
            }


    async def _synthesize_trend_analysis(self, product_category: str, trend_insights: List[Dict[str, Any]]) -> TrendAnalysis:
        """Synthesize trend insights into structured analysis."""
        try:
            # Use Gemini to synthesize the trend analysis
            synthesis_prompt = f"""Based on the following trend research for {product_category}, create a comprehensive trend analysis:

Research Results:
{json.dumps(trend_insights, indent=2)}

Please provide a structured trend analysis covering:

1. **Current Trends**: 3-5 major trends currently affecting the category
2. **Emerging Trends**: 2-3 trends that are emerging
3. **Seasonal Factors**: Any seasonal considerations
4. **Platform-Specific Trends**: Instagram-specific trends
5. **Consumer Behavior Shifts**: Major changes in consumer behavior

Format as JSON:
{{
  "current_trends": [
    {{"trend": "Trend name", "impact": "High/Medium/Low", "duration": "duration"}}
  ],
  "emerging_trends": [
    {{"trend": "Emerging trend", "potential_impact": "High/Medium/Low"}}
  ],
  "seasonal_factors": ["factor1", "factor2"],
  "platform_specific_trends": {{"instagram": ["trend1", "trend2"]}},
  "consumer_behavior_shifts": ["shift1", "shift2"]
}}"""

            response = await self.gemini_client.generate_content_async(synthesis_prompt)
            analysis_text = response.text

            # Parse JSON response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                analysis_data = json.loads(analysis_text[json_start:json_end])

                # Convert to TrendData objects
                current_trends = []
                for trend in analysis_data.get("current_trends", []):
                    current_trends.append(TrendData(
                        trend=trend.get("trend", "Unknown Trend"),
                        impact=trend.get("impact", "Medium"),
                        duration=trend.get("duration", "6 months")
                    ))

                emerging_trends = []
                for trend in analysis_data.get("emerging_trends", []):
                    emerging_trends.append(TrendData(
                        trend=trend.get("trend", "Unknown Emerging Trend"),
                        impact=trend.get("potential_impact", "Medium"),
                        duration="Emerging"
                    ))

                return TrendAnalysis(
                    current_trends=current_trends,
                    emerging_trends=emerging_trends,
                    seasonal_factors=analysis_data.get("seasonal_factors", []),
                    platform_specific_trends=analysis_data.get("platform_specific_trends", {"instagram": ["Short-form video", "User-generated content"]}),
                    consumer_behavior_shifts=analysis_data.get("consumer_behavior_shifts", ["Increased mobile usage", "Sustainability focus"])
                )

        except Exception as e:
            logger.error(f"Trend synthesis failed: {str(e)}")

        # Fallback to basic synthesis
        return self._synthesize_trends_basic(product_category, trend_insights)

    def _synthesize_trends_basic(self, product_category: str, trend_insights: List[Dict[str, Any]]) -> TrendAnalysis:
        """Basic trend synthesis without AI."""
        # Extract common themes from insights
        findings = [insight.get("findings", "") for insight in trend_insights if insight.get("findings")]
        combined_findings = " ".join(findings).lower()

        # Generate basic trends based on category
        current_trends = [
            TrendData(
                trend=f"Digital transformation in {product_category}",
                impact="High",
                duration="2 years",
                description="Increased adoption of digital solutions"
            ),
            TrendData(
                trend="Sustainability focus",
                impact="High",
                duration="Ongoing",
                description="Growing consumer demand for eco-friendly products"
            ),
            TrendData(
                trend="Mobile-first experiences",
                impact="Medium",
                duration="1 year",
                description="Optimization for mobile devices and apps"
            )
        ]

        emerging_trends = [
            TrendData(
                trend="AI-powered personalization",
                impact="High",
                duration="Emerging",
                description="AI-driven product recommendations and experiences"
            ),
            TrendData(
                trend="Social commerce integration",
                impact="Medium",
                duration="Emerging",
                description="Direct purchasing through social media platforms"
            )
        ]

        return TrendAnalysis(
            current_trends=current_trends,
            emerging_trends=emerging_trends,
            seasonal_factors=["Holiday shopping peaks", "Back-to-school season"],
            platform_specific_trends={
                "instagram": ["Reels for product demos", "Stories for flash sales", "Shoppable posts"]
            },
            consumer_behavior_shifts=[
                "Increased mobile shopping",
                "Preference for sustainable products",
                "Demand for personalized experiences"
            ]
        )

    def _get_placeholder_trend_analysis(self) -> TrendAnalysis:
        """Get placeholder trend analysis when analysis fails."""
        return TrendAnalysis(
            current_trends=[
                TrendData(trend="Digital Marketing Growth", impact="High", duration="2 years"),
                TrendData(trend="Sustainability Focus", impact="High", duration="Ongoing"),
                TrendData(trend="Mobile Commerce", impact="Medium", duration="1 year")
            ],
            emerging_trends=[
                TrendData(trend="AI Personalization", impact="High", duration="Emerging"),
                TrendData(trend="Social Commerce", impact="Medium", duration="Emerging")
            ],
            seasonal_factors=["Holiday season impact", "Back-to-school promotions"],
            platform_specific_trends={
                "instagram": ["Short-form video content", "User-generated content", "Influencer partnerships"]
            },
            consumer_behavior_shifts=[
                "Increased mobile shopping adoption",
                "Growing preference for sustainable products",
                "Demand for personalized shopping experiences"
            ]
        )

    async def get_competitive_landscape(self, brand_name: str, product_category: str) -> Dict[str, Any]:
        """
        Get competitive landscape analysis for the brand and category.

        Args:
            brand_name: Brand name to analyze competition for
            product_category: Product category

        Returns:
            Dict containing competitive analysis data
        """
        logger.info(f"Analyzing competitive landscape for {brand_name} in {product_category}")

        # Placeholder implementation - will be expanded in CompetitiveIntelligenceService
        return {
            "main_competitors": ["Competitor A", "Competitor B", "Competitor C"],
            "market_share_distribution": {"Brand": 25, "Competitor A": 30, "Others": 45},
            "competitive_advantages": ["Quality", "Brand recognition"],
            "competitive_disadvantages": ["Price sensitivity"],
            "market_gaps": ["Sustainability focus", "Digital integration"]
        }
