"""
Competitive Intelligence Service - Gathers and analyzes competitor data.

This service identifies competitors, analyzes their strategies, and provides
competitive positioning insights for informed ad generation.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import logging
import os
import json
import re

import google.genai as genai

from ..models.ad_models import CompetitorAnalysis, CompetitivePositioning

logger = logging.getLogger(__name__)


@dataclass
class CompetitiveIntelligenceService:
    """
    Service for gathering and analyzing competitive intelligence.
    """

    def __init__(self, search_client=None, api_key=None):
        """
        Initialize the Competitive Intelligence Service.

        Args:
            search_client: Optional search API client for web research
            api_key: Optional Gemini API key (will use env var if not provided)
        """
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            logger.warning("No Google API key found. Set GOOGLE_API_KEY environment variable.")

        if search_client:
            self.search_client = search_client
        else:
            if self.api_key:
                # API key is passed directly to Client
                self.search_client = genai.Client(api_key=self.api_key)
            else:
                self.search_client = None

    async def identify_competitors(self, brand_name: str, product_category: str, research_context: str = None) -> List[Dict[str, Any]]:
        """
        Identify key competitors in the market.
        Uses web scraping and reflection when research_context is provided.

        Args:
            brand_name: Brand name to find competitors for
            product_category: Product category
            research_context: Optional research context from web scraping and reflection

        Returns:
            List of competitor information
        """
        logger.info(f"Identifying competitors for {brand_name} in {product_category}")

        if not self.search_client:
            logger.warning("Search client not available, returning placeholder competitors")
            return self._get_placeholder_competitors()

        try:
            if research_context:
                # Use research context from web scraping and reflection
                logger.info("Using research context from web scraping and reflection for competitor analysis")
                competitors = await self._competitor_research_with_context(brand_name, product_category, research_context)
            else:
                # Use enhanced competitor research with multiple perspectives
                competitors = await self._enhanced_competitor_research(brand_name, product_category)

            # Enhance with additional competitor analysis
            enhanced_competitors = await self._enhance_competitor_profiles(competitors)

            return enhanced_competitors[:15]  # Return top 15 competitors

        except Exception as e:
            logger.warning(f"Deep competitor research failed, falling back to basic analysis: {str(e)}")

            # Fallback to basic competitor identification
            competitor_queries = self._generate_competitor_queries(brand_name, product_category)
            competitor_data = []
            for query in competitor_queries[:2]:
                results = await self._research_competitors(query, product_category)
                competitor_data.extend(results)

            unique_competitors = self._deduplicate_competitors(competitor_data)
            return unique_competitors[:5]

    def _generate_competitor_queries(self, brand_name: str, product_category: str) -> List[str]:
        """Generate search queries for competitor identification."""
        return [
            f"top competitors in {product_category} market",
            f"{product_category} brands similar to {brand_name}",
            f"leading {product_category} companies",
            f"{product_category} market players and their market share"
        ]

    async def _research_competitors(self, query: str, product_category: str) -> List[Dict[str, Any]]:
        """Research competitors using Google Search via Gemini."""
        try:
            prompt = f"""Research competitors in the {product_category} market based on this query: "{query}"

Please identify and list the main competitors with:
1. Company/Brand names
2. Website URLs (if available)
3. Brief description of what they offer
4. Their positioning in the market

Format as JSON:
{{
  "competitors": [
    {{
      "name": "Company Name",
      "website": "https://company.com",
      "description": "Brief description",
      "positioning": "Market positioning"
    }}
  ]
}}"""

            response = self.search_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config={"temperature": 0}
            )

            # Parse the response
            response_text = response.text
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                data = json.loads(response_text[json_start:json_end])
                return data.get("competitors", [])
            else:
                # Fallback parsing
                return self._parse_competitors_from_text(response_text)

        except Exception as e:
            logger.warning(f"Competitor research failed for query '{query}': {str(e)}")
            return []

    def _parse_competitors_from_text(self, text: str) -> List[Dict[str, Any]]:
        """Fallback parsing of competitors from text response."""
        competitors = []

        # Simple regex to extract company names and websites
        lines = text.split('\n')
        current_competitor = {}

        for line in lines:
            line = line.strip()
            if not line:
                if current_competitor:
                    competitors.append(current_competitor)
                    current_competitor = {}
                continue

            # Look for company names
            if re.match(r'^\d+\.?\s*[\w\s&]+$', line):
                if current_competitor:
                    competitors.append(current_competitor)
                company_name = re.sub(r'^\d+\.?\s*', '', line).strip()
                current_competitor = {"name": company_name}

            # Look for website URLs
            url_match = re.search(r'https?://[^\s]+', line)
            if url_match and current_competitor:
                current_competitor["website"] = url_match.group(0)

        if current_competitor:
            competitors.append(current_competitor)

        return competitors[:5]  # Limit to 5 competitors

    def _deduplicate_competitors(self, competitors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate competitors based on name similarity."""
        unique_competitors = []
        seen_names = set()

        for competitor in competitors:
            name = competitor.get("name", "").lower().strip()
            if name and name not in seen_names:
                seen_names.add(name)
                unique_competitors.append(competitor)

        return unique_competitors

    async def _enrich_competitor_data(self, competitors: List[Dict[str, Any]], product_category: str) -> List[Dict[str, Any]]:
        """Enrich competitor data with market share estimates and strengths."""
        enriched_competitors = []

        for i, competitor in enumerate(competitors):
            try:
                # Estimate market share based on position
                market_share = max(0.05, 0.25 - (i * 0.04))  # Decreasing market share

                enriched_competitor = {
                    "name": competitor.get("name", f"Competitor {i+1}"),
                    "website": competitor.get("website", ""),
                    "market_share": market_share,
                    "description": competitor.get("description", ""),
                    "positioning": competitor.get("positioning", "Market competitor"),
                    "strengths": await self._identify_competitor_strengths(competitor, product_category)
                }

                enriched_competitors.append(enriched_competitor)

            except Exception as e:
                logger.warning(f"Failed to enrich competitor {competitor.get('name', 'Unknown')}: {str(e)}")
                enriched_competitors.append(competitor)

        return enriched_competitors

    async def _identify_competitor_strengths(self, competitor: Dict[str, Any], product_category: str) -> List[str]:
        """Identify key strengths of a competitor."""
        try:
            if not self.search_client:
                return ["Strong market presence", "Established brand"]

            prompt = f"""Based on available information about {competitor.get('name', 'this company')} in the {product_category} market, identify their key strengths:

Company: {competitor.get('name', 'Unknown')}
Description: {competitor.get('description', '')}
Positioning: {competitor.get('positioning', '')}

List 3-5 key strengths:
"""

            response = self.search_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            strengths_text = response.text

            # Parse strengths from response
            strengths = []
            for line in strengths_text.split('\n'):
                line = line.strip()
                if line and not line.startswith(('Company:', 'Description:', 'Positioning:')):
                    # Remove numbering
                    line = re.sub(r'^\d+\.?\s*', '', line)
                    if line and len(line) > 10:  # Filter out very short lines
                        strengths.append(line)

            return strengths[:5] if strengths else ["Strong market presence", "Established brand"]

        except Exception as e:
            logger.warning(f"Failed to identify strengths for {competitor.get('name', 'Unknown')}: {str(e)}")
            return ["Strong market presence", "Established brand"]

    def _get_placeholder_competitors(self) -> List[Dict[str, Any]]:
        """Get placeholder competitor data when research fails."""
        return [
            {
                "name": "Market Leader Inc.",
                "website": "https://marketleader.com",
                "market_share": 0.25,
                "description": "Leading company in the market",
                "positioning": "Market leader",
                "strengths": ["Strong brand recognition", "Wide distribution network"]
            },
            {
                "name": "Innovative Solutions Ltd.",
                "website": "https://innovativesolutions.com",
                "market_share": 0.18,
                "description": "Known for innovative products",
                "positioning": "Innovation leader",
                "strengths": ["Product innovation", "Strong R&D", "Digital marketing"]
            },
            {
                "name": "Value Brands Co.",
                "website": "https://valuebrands.com",
                "market_share": 0.15,
                "description": "Focus on affordable quality products",
                "positioning": "Value-driven",
                "strengths": ["Competitive pricing", "Broad product range", "Customer loyalty"]
            }
        ]

    async def analyze_competitor_strategy(self, competitor: Dict[str, Any]) -> CompetitorAnalysis:
        """
        Analyze a competitor's strategy and positioning.

        Args:
            competitor: Competitor information dictionary

        Returns:
            CompetitorAnalysis: Detailed competitor analysis
        """
        logger.info(f"Analyzing competitor strategy for {competitor['name']}")

        if not self.search_client:
            logger.warning("Search client not available, returning basic competitor analysis")
            return self._get_basic_competitor_analysis(competitor)

        try:
            # Scrape competitor website if available
            website_content = {}
            if competitor.get("website"):
                website_content = await self._scrape_competitor_website(competitor["website"])

            # Analyze competitor strategy using AI
            strategy_analysis = await self._analyze_competitor_strategy_with_ai(competitor, website_content)

            return CompetitorAnalysis(
                competitor_name=competitor["name"],
                website_url=competitor["website"],
                market_share=competitor["market_share"],
                strengths=strategy_analysis.get("strengths", competitor.get("strengths", [])),
                weaknesses=strategy_analysis.get("weaknesses", []),
                ad_strategies=strategy_analysis.get("ad_strategies", []),
                brand_positioning=strategy_analysis.get("brand_positioning", "Market competitor"),
                target_audience=strategy_analysis.get("target_audience", "General consumers")
            )

        except Exception as e:
            logger.error(f"Competitor strategy analysis failed for {competitor['name']}: {str(e)}")
            return self._get_basic_competitor_analysis(competitor)

    async def _scrape_competitor_website(self, website_url: str) -> Dict[str, Any]:
        """Scrape competitor website for strategy analysis."""
        try:
            import requests
            from bs4 import BeautifulSoup

            # Ensure URL has protocol
            if not website_url.startswith(('http://', 'https://')):
                website_url = 'https://' + website_url

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }

            response = requests.get(website_url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract key content for analysis
            title = soup.title.string if soup.title else ""
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            description = meta_desc['content'] if meta_desc else ""

            # Extract key sections
            headings = [h.get_text().strip() for h in soup.find_all(['h1', 'h2', 'h3'])][:15]
            paragraphs = [p.get_text().strip() for p in soup.find_all('p') if len(p.get_text().strip()) > 30][:10]

            # Look for specific sections that indicate strategy
            about_section = soup.find(['div', 'section'], class_=re.compile(r'about', re.I))
            about_text = about_section.get_text().strip() if about_section else ""

            products_section = soup.find(['div', 'section'], class_=re.compile(r'product', re.I))
            products_text = products_section.get_text().strip() if products_section else ""

            return {
                'title': title,
                'description': description,
                'headings': headings,
                'paragraphs': paragraphs,
                'about_text': about_text,
                'products_text': products_text,
                'full_content': ' '.join(headings + paragraphs)[:2000]  # Limit content length
            }

        except Exception as e:
            logger.warning(f"Failed to scrape competitor website {website_url}: {str(e)}")
            return {}

    async def _analyze_competitor_strategy_with_ai(self, competitor: Dict[str, Any], website_content: Dict[str, Any]) -> Dict[str, Any]:
        """Use AI to analyze competitor strategy from website content."""
        try:
            prompt = f"""Analyze this competitor's strategy based on the available information:

COMPETITOR: {competitor.get('name', 'Unknown')}
WEBSITE: {competitor.get('website', 'N/A')}
DESCRIPTION: {competitor.get('description', '')}
POSITIONING: {competitor.get('positioning', '')}

WEBSITE CONTENT:
Title: {website_content.get('title', '')}
Description: {website_content.get('description', '')}
About Section: {website_content.get('about_text', '')[:500]}...
Products Section: {website_content.get('products_text', '')[:500]}...
Key Headings: {', '.join(website_content.get('headings', [])[:10])}

Based on this information, analyze their strategy:

1. **Strengths**: What are their key competitive advantages?
2. **Weaknesses**: What are their potential vulnerabilities?
3. **Advertising Strategies**: What kind of marketing/advertising do they use?
4. **Brand Positioning**: How do they position themselves in the market?
5. **Target Audience**: Who do they target?

Format as JSON:
{{
  "strengths": ["strength1", "strength2"],
  "weaknesses": ["weakness1", "weakness2"],
  "ad_strategies": ["strategy1", "strategy2"],
  "brand_positioning": "positioning description",
  "target_audience": "target audience description"
}}"""

            response = self.search_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            analysis_text = response.text

            # Parse JSON response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                return json.loads(analysis_text[json_start:json_end])
            else:
                # Fallback parsing
                return self._parse_strategy_from_text(analysis_text)

        except Exception as e:
            logger.error(f"AI competitor strategy analysis failed: {str(e)}")
            return self._get_fallback_strategy_analysis(competitor)

    def _parse_strategy_from_text(self, text: str) -> Dict[str, Any]:
        """Fallback parsing of strategy analysis from text."""
        # Simple parsing logic for when JSON parsing fails
        analysis = {
            "strengths": [],
            "weaknesses": [],
            "ad_strategies": [],
            "brand_positioning": "Market competitor",
            "target_audience": "General consumers"
        }

        lines = text.split('\n')
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Identify sections
            if '**Strengths**' in line or 'Strengths:' in line:
                current_section = 'strengths'
                continue
            elif '**Weaknesses**' in line or 'Weaknesses:' in line:
                current_section = 'weaknesses'
                continue
            elif '**Advertising Strategies**' in line or 'Advertising Strategies:' in line:
                current_section = 'ad_strategies'
                continue
            elif '**Brand Positioning**' in line or 'Brand Positioning:' in line:
                current_section = 'brand_positioning'
                analysis['brand_positioning'] = line.split(':', 1)[1].strip() if ':' in line else line
                continue
            elif '**Target Audience**' in line or 'Target Audience:' in line:
                current_section = 'target_audience'
                analysis['target_audience'] = line.split(':', 1)[1].strip() if ':' in line else line
                continue

            # Parse list items
            if current_section and line.startswith(('- ', '• ', '* ', '1. ', '2. ', '3. ')):
                item = re.sub(r'^[-•*]\s*|^\d+\.\s*', '', line).strip()
                if item and len(item) > 5:
                    if current_section in ['strengths', 'weaknesses', 'ad_strategies']:
                        analysis[current_section].append(item)

        return analysis

    def _get_fallback_strategy_analysis(self, competitor: Dict[str, Any]) -> Dict[str, Any]:
        """Get fallback strategy analysis when AI analysis fails."""
        return {
            "strengths": competitor.get("strengths", ["Established presence", "Brand recognition"]),
            "weaknesses": ["Higher pricing", "Limited innovation"],
            "ad_strategies": ["Digital marketing", "Social media advertising"],
            "brand_positioning": competitor.get("positioning", "Market competitor"),
            "target_audience": "General consumers"
        }

    def _get_basic_competitor_analysis(self, competitor: Dict[str, Any]) -> CompetitorAnalysis:
        """Get basic competitor analysis when advanced analysis fails."""
        return CompetitorAnalysis(
            competitor_name=competitor["name"],
            website_url=competitor["website"],
            market_share=competitor["market_share"],
            strengths=competitor.get("strengths", ["Market presence", "Brand recognition"]),
            weaknesses=["Competitive pricing pressure", "Innovation challenges"],
            ad_strategies=["Digital marketing", "Social media campaigns"],
            brand_positioning=competitor.get("positioning", "Market competitor"),
            target_audience="General consumers"
        )

    async def analyze_competitors(self, brand_name: str, product_category: str) -> List[CompetitorAnalysis]:
        """
        Complete competitor analysis workflow.

        Args:
            brand_name: Brand name
            product_category: Product category

        Returns:
            List of competitor analyses
        """
        logger.info(f"Performing complete competitor analysis for {brand_name}")

        # Identify competitors
        competitors = await self.identify_competitors(brand_name, product_category)

        # Analyze each competitor
        competitor_analyses = []
        for competitor in competitors:
            analysis = await self.analyze_competitor_strategy(competitor)
            competitor_analyses.append(analysis)

        return competitor_analyses

    async def generate_competitive_positioning(
        self,
        brand_analysis: Dict[str, Any],
        competitor_analyses: List[CompetitorAnalysis]
    ) -> CompetitivePositioning:
        """
        Generate competitive positioning insights.

        Args:
            brand_analysis: Brand analysis data
            competitor_analyses: List of competitor analyses

        Returns:
            CompetitivePositioning: Competitive positioning insights
        """
        logger.info("Generating competitive positioning insights")

        if not self.search_client:
            logger.warning("Search client not available, returning basic competitive positioning")
            return self._get_basic_competitive_positioning(brand_analysis, competitor_analyses)

        try:
            # Perform SWOT analysis
            swot_analysis = await self._perform_swot_analysis(brand_analysis, competitor_analyses)

            # Identify market gaps
            market_gaps = await self._identify_market_gaps(competitor_analyses)

            # Generate positioning insights
            positioning_insights = await self._generate_positioning_insights(brand_analysis, competitor_analyses, swot_analysis, market_gaps)

            return CompetitivePositioning(
                strengths=swot_analysis.get("strengths", []),
                weaknesses=swot_analysis.get("weaknesses", []),
                opportunities=swot_analysis.get("opportunities", []),
                threats=swot_analysis.get("threats", []),
                unique_value_proposition=positioning_insights.get("unique_value_proposition", "Differentiated value proposition"),
                competitive_advantages=positioning_insights.get("competitive_advantages", []),
                market_position=positioning_insights.get("market_position", "Market challenger"),
                recommended_positioning=positioning_insights.get("recommended_positioning", "Differentiated positioning")
            )

        except Exception as e:
            logger.error(f"Competitive positioning analysis failed: {str(e)}")
            return self._get_basic_competitive_positioning(brand_analysis, competitor_analyses)

    async def _perform_swot_analysis(self, brand_analysis: Dict[str, Any], competitor_analyses: List[CompetitorAnalysis]) -> Dict[str, Any]:
        """Perform SWOT analysis based on brand and competitor data."""
        try:
            # Prepare competitor summary
            competitor_summary = []
            for comp in competitor_analyses[:3]:  # Limit to top 3 competitors
                competitor_summary.append({
                    "name": comp.competitor_name,
                    "strengths": comp.strengths[:2],  # Top 2 strengths
                    "weaknesses": comp.weaknesses[:2],  # Top 2 weaknesses
                    "market_share": comp.market_share,
                    "positioning": comp.brand_positioning
                })

            prompt = f"""Perform a comprehensive SWOT analysis for this brand based on the competitor landscape:

BRAND ANALYSIS:
Name: {brand_analysis.get('brand_name', 'Unknown Brand')}
Industry: {brand_analysis.get('industry', 'General')}
Personality: {', '.join(brand_analysis.get('brand_personality', []))}
Values: {', '.join(brand_analysis.get('brand_values', []))}
Positioning: {brand_analysis.get('brand_positioning', 'Market competitor')}

COMPETITOR ANALYSIS:
{json.dumps(competitor_summary, indent=2)}

Based on this analysis, provide a detailed SWOT analysis:

1. **Strengths**: Internal positive attributes and advantages
2. **Weaknesses**: Internal challenges and limitations  
3. **Opportunities**: External market opportunities
4. **Threats**: External competitive pressures and challenges

Format as JSON:
{{
  "strengths": ["strength1", "strength2", "strength3"],
  "weaknesses": ["weakness1", "weakness2", "weakness3"],
  "opportunities": ["opportunity1", "opportunity2", "opportunity3"],
  "threats": ["threat1", "threat2", "threat3"]
}}"""

            response = self.search_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            analysis_text = response.text

            # Parse JSON response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                return json.loads(analysis_text[json_start:json_end])
            else:
                return self._parse_swot_from_text(analysis_text)

        except Exception as e:
            logger.error(f"SWOT analysis failed: {str(e)}")
            return self._get_basic_swot_analysis(brand_analysis, competitor_analyses)

    def _parse_swot_from_text(self, text: str) -> Dict[str, Any]:
        """Fallback parsing of SWOT analysis from text."""
        swot = {
            "strengths": [],
            "weaknesses": [],
            "opportunities": [],
            "threats": []
        }

        lines = text.split('\n')
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Identify sections
            if '**Strengths**' in line or 'Strengths:' in line:
                current_section = 'strengths'
                continue
            elif '**Weaknesses**' in line or 'Weaknesses:' in line:
                current_section = 'weaknesses'
                continue
            elif '**Opportunities**' in line or 'Opportunities:' in line:
                current_section = 'opportunities'
                continue
            elif '**Threats**' in line or 'Threats:' in line:
                current_section = 'threats'
                continue

            # Parse list items
            if current_section and line.startswith(('- ', '• ', '* ', '1. ', '2. ', '3. ')):
                item = re.sub(r'^[-•*]\s*|^\d+\.\s*', '', line).strip()
                if item and len(item) > 5:
                    swot[current_section].append(item)

        return swot

    def _get_basic_swot_analysis(self, brand_analysis: Dict[str, Any], competitor_analyses: List[CompetitorAnalysis]) -> Dict[str, Any]:
        """Get basic SWOT analysis when AI analysis fails."""
        return {
            "strengths": ["Strong brand values", "Quality products", "Unique positioning"],
            "weaknesses": ["New market entry", "Limited brand recognition", "Resource constraints"],
            "opportunities": ["Growing market", "Digital transformation", "Consumer trends"],
            "threats": ["Established competitors", "Price competition", "Market saturation"]
        }

    async def _identify_market_gaps(self, competitor_analyses: List[CompetitorAnalysis]) -> List[str]:
        """Identify market gaps and opportunities."""
        try:
            # Analyze competitor strategies to find gaps
            all_strategies = []
            all_weaknesses = []

            for comp in competitor_analyses:
                all_strategies.extend(comp.ad_strategies)
                all_weaknesses.extend(comp.weaknesses)

            prompt = f"""Based on competitor analysis, identify market gaps and opportunities:

COMPETITOR STRATEGIES:
{', '.join(list(set(all_strategies))[:10])}

COMPETITOR WEAKNESSES:
{', '.join(list(set(all_weaknesses))[:10])}

Identify 5-7 market gaps or opportunities that a new entrant could exploit:

Format as a list:
- Gap 1: Description
- Gap 2: Description
"""

            response = self.search_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            gaps_text = response.text

            # Parse gaps from response
            gaps = []
            for line in gaps_text.split('\n'):
                line = line.strip()
                if line.startswith(('- ', '• ', '* ')):
                    gap = re.sub(r'^[-•*]\s*', '', line).strip()
                    if gap and len(gap) > 10:
                        gaps.append(gap)

            return gaps[:7] if gaps else self._get_basic_market_gaps()

        except Exception as e:
            logger.error(f"Market gap identification failed: {str(e)}")
            return self._get_basic_market_gaps()

    def _get_basic_market_gaps(self) -> List[str]:
        """Get basic market gaps when analysis fails."""
        return [
            "Sustainability-focused products",
            "AI-powered personalization",
            "Community-driven marketing",
            "Subscription-based models",
            "Niche market specialization",
            "Enhanced customer experience",
            "Technology integration"
        ]

    async def _generate_positioning_insights(self, brand_analysis: Dict[str, Any], competitor_analyses: List[CompetitorAnalysis], swot: Dict[str, Any], market_gaps: List[str]) -> Dict[str, Any]:
        """Generate positioning insights based on SWOT and market analysis."""
        try:
            prompt = f"""Based on the SWOT analysis and market gaps, develop positioning insights for this brand:

BRAND: {brand_analysis.get('brand_name', 'Unknown Brand')}
INDUSTRY: {brand_analysis.get('industry', 'General')}

SWOT ANALYSIS:
Strengths: {', '.join(swot.get('strengths', [])[:3])}
Weaknesses: {', '.join(swot.get('weaknesses', [])[:3])}
Opportunities: {', '.join(swot.get('opportunities', [])[:3])}
Threats: {', '.join(swot.get('threats', [])[:3])}

MARKET GAPS: {', '.join(market_gaps[:5])}

Develop positioning insights:

1. **Unique Value Proposition**: What makes this brand different?
2. **Competitive Advantages**: Key advantages over competitors
3. **Market Position**: How should the brand position itself?
4. **Recommended Positioning**: Specific positioning strategy

Format as JSON:
{{
  "unique_value_proposition": "UVP description",
  "competitive_advantages": ["advantage1", "advantage2"],
  "market_position": "position description",
  "recommended_positioning": "recommended strategy"
}}"""

            response = self.search_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            analysis_text = response.text

            # Parse JSON response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                return json.loads(analysis_text[json_start:json_end])
            else:
                return self._get_basic_positioning_insights(brand_analysis)

        except Exception as e:
            logger.error(f"Positioning insights generation failed: {str(e)}")
            return self._get_basic_positioning_insights(brand_analysis)

    def _get_basic_positioning_insights(self, brand_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Get basic positioning insights when analysis fails."""
        return {
            "unique_value_proposition": f"Innovative {brand_analysis.get('industry', 'industry')} solutions",
            "competitive_advantages": ["Technology integration", "Customer experience", "Quality focus"],
            "market_position": "Innovative challenger",
            "recommended_positioning": "Value-driven innovator focusing on customer needs"
        }

    def _get_basic_competitive_positioning(self, brand_analysis: Dict[str, Any], competitor_analyses: List[CompetitorAnalysis]) -> CompetitivePositioning:
        """Get basic competitive positioning when advanced analysis fails."""
        return CompetitivePositioning(
            strengths=["Strong brand values", "Quality products", "Customer focus"],
            weaknesses=["New market entry", "Limited brand recognition"],
            opportunities=["Growing market", "Digital transformation"],
            threats=["Established competitors", "Price competition"],
            unique_value_proposition="Innovative approach to customer needs",
            competitive_advantages=["Technology integration", "Customer experience"],
            market_position="Challenger brand",
            recommended_positioning="Value-driven innovator"
        )

    async def get_market_gaps(self, competitor_analyses: List[CompetitorAnalysis]) -> List[str]:
        """
        Identify market gaps and opportunities.

        Args:
            competitor_analyses: List of competitor analyses

        Returns:
            List of identified market gaps
        """
        logger.info("Identifying market gaps and opportunities")

        return await self._identify_market_gaps(competitor_analyses)

    async def _extract_competitors_from_research(self, research_result: Any, brand_name: str, product_category: str) -> List[Dict[str, Any]]:
        """Extract competitor information from deep research results."""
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

            # Use Gemini to extract competitor information
            import google.genai as genai
            client = genai.Client(api_key=self.api_key)

            extraction_prompt = f"""Extract detailed competitor information from the following research:

Research Content:
{research_content[:4000]}

For {brand_name} in the {product_category} category, identify and analyze competitors with this structure:

Return a JSON array of competitors, each with:
- name: Competitor name
- website: Company website
- market_share: Estimated market share percentage
- strengths: Array of key strengths
- weaknesses: Array of key weaknesses
- target_audience: Target customer segments
- pricing_strategy: Pricing approach
- digital_presence: Social media and online presence
- recent_moves: Recent strategic moves or news

Focus on the top 15-20 most relevant competitors.
"""

            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=extraction_prompt,
                config={"temperature": 0.1}
            )

            response_text = response.text
            json_start = response_text.find('[')
            json_end = response_text.rfind(']') + 1

            if json_start != -1 and json_end > json_start:
                competitors = json.loads(response_text[json_start:json_end])
                return competitors
            else:
                # Fallback parsing
                return self._get_placeholder_competitors()

        except Exception as e:
            logger.warning(f"Failed to extract competitors from research: {str(e)}")
            return self._get_placeholder_competitors()

    async def _enhance_competitor_profiles(self, competitors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Enhance competitor profiles with additional analysis."""
        try:
            enhanced_competitors = []

            for competitor in competitors:
                # Add additional analysis for each competitor
                enhanced_competitor = competitor.copy()

                # Add market positioning
                enhanced_competitor['market_positioning'] = self._analyze_competitor_positioning(competitor)

                # Add competitive threats
                enhanced_competitor['competitive_threats'] = self._assess_competitive_threats(competitor)

                # Add growth indicators
                enhanced_competitor['growth_indicators'] = self._analyze_growth_indicators(competitor)

                enhanced_competitors.append(enhanced_competitor)

            return enhanced_competitors

        except Exception as e:
            logger.warning(f"Failed to enhance competitor profiles: {str(e)}")
            return competitors

    def _analyze_competitor_positioning(self, competitor: Dict[str, Any]) -> str:
        """Analyze competitor's market positioning."""
        market_share = competitor.get('market_share', 0)

        if market_share > 20:
            return "Market Leader"
        elif market_share > 10:
            return "Major Player"
        elif market_share > 5:
            return "Challenger"
        else:
            return "Niche Player"

    def _assess_competitive_threats(self, competitor: Dict[str, Any]) -> List[str]:
        """Assess competitive threats from this competitor."""
        threats = []

        market_share = competitor.get('market_share', 0)
        strengths = competitor.get('strengths', [])

        if market_share > 15:
            threats.append("Strong market presence")

        if "Innovation" in str(strengths):
            threats.append("Technology leadership")

        if "Brand recognition" in str(strengths):
            threats.append("Established brand")

        if "Cost leadership" in str(strengths):
            threats.append("Price competition")

        return threats

    def _analyze_growth_indicators(self, competitor: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze growth indicators for the competitor."""
        recent_moves = competitor.get('recent_moves', [])

        growth_signals = {
            'expansion': False,
            'innovation': False,
            'partnerships': False,
            'funding': False
        }

        for move in recent_moves:
            move_str = str(move).lower()
            if 'expansion' in move_str or 'launch' in move_str:
                growth_signals['expansion'] = True
            if 'innovation' in move_str or 'technology' in move_str:
                growth_signals['innovation'] = True
            if 'partnership' in move_str or 'acquisition' in move_str:
                growth_signals['partnerships'] = True
            if 'funding' in move_str or 'investment' in move_str:
                growth_signals['funding'] = True

        return growth_signals

    async def _enhanced_competitor_research(self, brand_name: str, product_category: str) -> List[Dict[str, Any]]:
        """Enhanced competitor research using multiple analysis approaches."""
        try:
            import google.genai as genai
            client = genai.Client(api_key=self.api_key)

            # Create comprehensive competitor research prompt
            research_prompt = f"""Conduct comprehensive competitive intelligence research for {brand_name} in the {product_category} market.

Please identify and analyze the top 15-20 most relevant competitors with the following details for each:

1. **Basic Information:**
   - Company name
   - Website URL
   - Headquarters location
   - Year founded

2. **Market Position:**
   - Market share percentage (estimated)
   - Market positioning (Leader/Challenger/Niche)
   - Target market segments

3. **Competitive Analysis:**
   - Key strengths (top 3)
   - Main weaknesses (top 3)
   - Unique value proposition
   - Competitive advantages

4. **Business Strategy:**
   - Pricing strategy (Premium/Value/Cost-leader)
   - Distribution channels
   - Marketing approach
   - Innovation focus

5. **Digital Presence:**
   - Social media platforms used
   - Content marketing strategy
   - Digital marketing budget (estimated)
   - Online reputation

6. **Recent Developments:**
   - Recent product launches
   - Strategic partnerships
   - Funding rounds or acquisitions
   - Market expansion moves

7. **Financial Indicators:**
   - Revenue range (estimated)
   - Growth rate (estimated)
   - Profitability status

8. **Threat Assessment:**
   - Competitive threat level (High/Medium/Low)
   - Strategic risks
   - Market disruption potential

Format the response as a JSON array of competitor objects with all the above fields."""

            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=research_prompt,
                config={"temperature": 0.1}
            )

            response_text = response.text
            json_start = response_text.find('[')
            json_end = response_text.rfind(']') + 1

            if json_start != -1 and json_end > json_start:
                competitors = json.loads(response_text[json_start:json_end])
                return competitors
            else:
                # Fallback to basic research
                competitor_queries = self._generate_competitor_queries(brand_name, product_category)
                competitor_data = []
                for query in competitor_queries[:2]:
                    results = await self._research_competitors(query, product_category)
                    competitor_data.extend(results)

                unique_competitors = self._deduplicate_competitors(competitor_data)
                return unique_competitors[:10]

        except Exception as e:
            logger.warning(f"Enhanced competitor research failed: {str(e)}")

            # Fallback to basic research
            competitor_queries = self._generate_competitor_queries(brand_name, product_category)
            competitor_data = []
            for query in competitor_queries[:2]:
                results = await self._research_competitors(query, product_category)
                competitor_data.extend(results)

            unique_competitors = self._deduplicate_competitors(competitor_data)
            return unique_competitors[:10]

    async def _competitor_research_with_context(self, brand_name: str, product_category: str, research_context: str) -> List[Dict[str, Any]]:
        """Research competitors using the provided research context from web scraping and reflection."""
        try:
            import google.genai as genai
            client = genai.Client(api_key=self.api_key)

            # Create comprehensive competitor analysis using research context
            context_prompt = f"""Analyze the following research context to identify and profile competitors for {brand_name} in the {product_category} market:

Research Context:
{research_context[:4000]}

Please identify and analyze the top 15-20 most relevant competitors with the following details for each:

1. **Basic Information:**
   - Company name
   - Website URL (if available in research)
   - Market position (Leader/Challenger/Niche)
   - Key products/services

2. **Competitive Analysis:**
   - Main strengths (top 3)
   - Key weaknesses (top 2)
   - Competitive advantages
   - Market share estimate

3. **Business Strategy:**
   - Pricing strategy
   - Target market segments
   - Growth strategy indicators

4. **Digital Presence:**
   - Online marketing approach
   - Social media strategy
   - Digital innovation level

Focus on extracting competitor information that is supported by the research context provided.

Format the response as a JSON array of competitor objects."""

            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=context_prompt,
                config={"temperature": 0.1}
            )

            response_text = response.text
            json_start = response_text.find('[')
            json_end = response_text.rfind(']') + 1

            if json_start != -1 and json_end > json_start:
                competitors = json.loads(response_text[json_start:json_end])

                # Validate and enhance competitor data
                validated_competitors = []
                for competitor in competitors:
                    if isinstance(competitor, dict) and competitor.get('name'):
                        # Add default fields if missing
                        competitor.setdefault('market_share', 0)
                        competitor.setdefault('strengths', [])
                        competitor.setdefault('weaknesses', [])
                        competitor.setdefault('website', '')
                        competitor.setdefault('market_positioning', 'Unknown')
                        validated_competitors.append(competitor)

                return validated_competitors[:15] if validated_competitors else self._get_placeholder_competitors()
            else:
                # Fallback to enhanced research without context
                return await self._enhanced_competitor_research(brand_name, product_category)

        except Exception as e:
            logger.warning(f"Competitor research with context failed: {str(e)}")

            # Fallback to enhanced research
            return await self._enhanced_competitor_research(brand_name, product_category)
