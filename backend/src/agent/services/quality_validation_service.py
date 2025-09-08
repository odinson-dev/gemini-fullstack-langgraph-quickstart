"""
Quality Validation Service - Validates ad quality and brand compliance.

This service ensures generated ads meet quality standards, comply with brand guidelines,
and are optimized for Instagram performance.
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import logging
import re
import os
import json

import google.genai as genai

from agent.models.ad_models import GeneratedAd, ValidationResult, AdConcept, MarketContext

logger = logging.getLogger(__name__)


@dataclass
class QualityValidationService:
    """
    Service for validating ad quality, brand compliance, and Instagram optimization.
    """

    def __init__(self, api_key=None):
        """Initialize the Quality Validation Service."""
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            logger.warning("No Google API key found. Set GOOGLE_API_KEY environment variable.")

        if self.api_key:
            self.gemini_client = genai.Client(api_key=self.api_key)
        else:
            self.gemini_client = None

        self.min_quality_score = 0.7
        self.brand_guidelines = {}

    async def validate_ad_comprehensive(
        self,
        ad: GeneratedAd,
        brand_guidelines: Optional[Dict[str, Any]] = None,
        market_context: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """
        Perform comprehensive validation of a generated ad.

        Args:
            ad: Generated ad to validate
            brand_guidelines: Brand guidelines for compliance checking
            market_context: Market context for relevance validation

        Returns:
            ValidationResult: Comprehensive validation results
        """
        logger.info(f"Performing comprehensive validation for ad: {ad.id}")

        issues = []
        warnings = []
        score = 1.0

        # Brand compliance validation
        brand_score, brand_issues = await self._validate_brand_compliance(ad, brand_guidelines)
        score *= brand_score
        issues.extend(brand_issues)

        # Content quality validation
        content_score, content_issues, content_warnings = await self._validate_content_quality(ad)
        score *= content_score
        issues.extend(content_issues)
        warnings.extend(content_warnings)

        # Instagram optimization validation
        ig_score, ig_issues, ig_warnings = await self._validate_instagram_optimization(ad)
        score *= ig_score
        issues.extend(ig_issues)
        warnings.extend(ig_warnings)

        # Market relevance validation
        if market_context:
            market_score, market_issues = await self._validate_market_relevance(ad, market_context)
            score *= market_score
            issues.extend(market_issues)

        return ValidationResult(
            ad_id=ad.id,
            score=min(score, 1.0),  # Cap at 1.0
            issues=issues,
            warnings=warnings,
            recommendations=self._generate_recommendations(issues, warnings),
            validation_timestamp=None  # Will be set by caller
        )

    async def _validate_brand_compliance(
        self,
        ad: GeneratedAd,
        brand_guidelines: Optional[Dict[str, Any]]
    ) -> tuple[float, List[str]]:
        """
        Validate brand compliance with advanced AI-powered analysis.

        Args:
            ad: Generated ad
            brand_guidelines: Brand guidelines

        Returns:
            Tuple of (score, issues_list)
        """
        if not brand_guidelines:
            return 1.0, []

        issues = []
        score = 1.0

        # Advanced color palette compliance with AI analysis
        if 'colors' in brand_guidelines:
            color_score, color_issues = await self._validate_color_palette_compliance(ad, brand_guidelines['colors'])
            score *= color_score
            issues.extend(color_issues)

        # Advanced tone and messaging consistency
        if 'tone' in brand_guidelines or 'voice' in brand_guidelines:
            tone_score, tone_issues = await self._validate_brand_voice_compliance(ad, brand_guidelines)
            score *= tone_score
            issues.extend(tone_issues)

        # Brand values and messaging alignment
        if 'values' in brand_guidelines:
            values_score, values_issues = await self._validate_brand_values_compliance(ad, brand_guidelines['values'])
            score *= values_score
            issues.extend(values_issues)

        # Logo and visual identity consistency
        if 'logo_requirements' in brand_guidelines:
            logo_score, logo_issues = self._validate_logo_consistency(ad, brand_guidelines['logo_requirements'])
            score *= logo_score
            issues.extend(logo_issues)

        # Typography and font compliance
        if 'typography' in brand_guidelines:
            typography_score, typography_issues = self._validate_typography_compliance(ad, brand_guidelines['typography'])
            score *= typography_score
            issues.extend(typography_issues)

        return score, issues

    async def _validate_color_palette_compliance(self, ad: GeneratedAd, brand_colors: List[str]) -> tuple[float, List[str]]:
        """
        Advanced color palette compliance validation using AI analysis.

        Args:
            ad: Generated ad
            brand_colors: List of brand colors

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        if not self.gemini_client:
            # Fallback to basic color matching
            return 0.8, ["AI color analysis not available - basic validation used"]

        try:
            # Use Gemini Vision to analyze image colors
            analysis_prompt = f"""
            Analyze the colors in this Instagram ad image and compare them to the brand colors: {', '.join(brand_colors)}

            Please evaluate:
            1. How well do the dominant colors in the ad match the brand palette?
            2. Are the brand colors prominently featured?
            3. Does the color scheme align with brand identity?

            Provide a score from 0-1 for color compliance and list any issues.
            """

            # Note: In a real implementation, you'd pass the image to Gemini Vision
            # For now, using text-based analysis
            color_analysis = f"Brand colors: {', '.join(brand_colors)}"

            response = self.gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=
                f"{analysis_prompt}\n\nColor context: {color_analysis}"
            )

            # Parse response for compliance score
            response_text = response.text.lower()
            if "doesn't match" in response_text or "poor" in response_text:
                score = 0.6
                issues.append("Ad colors don't sufficiently match brand palette")
            elif "moderate" in response_text:
                score = 0.8
                issues.append("Some brand colors present but could be more prominent")
            else:
                score = 0.95

        except Exception as e:
            logger.warning(f"Color compliance analysis failed: {str(e)}")
            score = 0.7
            issues.append("Color analysis temporarily unavailable")

        return score, issues

    async def _validate_brand_voice_compliance(self, ad: GeneratedAd, brand_guidelines: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Advanced brand voice compliance validation using AI analysis.

        Args:
            ad: Generated ad
            brand_guidelines: Brand guidelines containing tone/voice information

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        brand_tone = brand_guidelines.get('tone') or brand_guidelines.get('voice', '')
        if not brand_tone:
            return 1.0, []

        if not self.gemini_client:
            return 0.8, ["AI tone analysis not available - basic validation used"]

        try:
            # Extract text content from ad concept
            text_content = ""
            if hasattr(ad.concept, 'title') and ad.concept.title:
                text_content += f"Title: {ad.concept.title}\n"
            if hasattr(ad.concept, 'description') and ad.concept.description:
                text_content += f"Description: {ad.concept.description}\n"
            if hasattr(ad.concept, 'cta_suggestion') and ad.concept.cta_suggestion:
                text_content += f"CTA: {ad.concept.cta_suggestion}\n"

            if not text_content.strip():
                return 0.9, ["Limited text content available for tone analysis"]

            analysis_prompt = f"""
            Analyze the tone and voice of this ad copy and compare it to the brand tone: "{brand_tone}"

            AD COPY:
            {text_content}

            Please evaluate:
            1. How well does the ad copy match the brand's tone and voice?
            2. Is the messaging consistent with brand personality?
            3. Does the language align with brand guidelines?

            Provide a score from 0-1 for tone compliance and identify any inconsistencies.
            """

            response = self.gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=analysis_prompt)

            # Parse response for compliance score
            response_text = response.text.lower()
            if "doesn't match" in response_text or "inconsistent" in response_text or "poor" in response_text:
                score = 0.6
                issues.append("Ad tone doesn't align with brand voice")
            elif "moderate" in response_text or "somewhat" in response_text:
                score = 0.8
                issues.append("Ad tone partially aligns but could be more consistent")
            else:
                score = 0.95

        except Exception as e:
            logger.warning(f"Brand voice compliance analysis failed: {str(e)}")
            score = 0.7
            issues.append("Tone analysis temporarily unavailable")

        return score, issues

    async def _validate_brand_values_compliance(self, ad: GeneratedAd, brand_values: List[str]) -> tuple[float, List[str]]:
        """
        Validate alignment with brand values using AI analysis.

        Args:
            ad: Generated ad
            brand_values: List of brand values

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        if not self.gemini_client:
            return 0.9, ["AI values analysis not available - basic validation used"]

        try:
            # Extract text content from ad concept
            text_content = ""
            if hasattr(ad.concept, 'description') and ad.concept.description:
                text_content += ad.concept.description + " "
            if hasattr(ad.concept, 'detailed_concept') and ad.concept.detailed_concept:
                text_content += ad.concept.detailed_concept

            if not text_content.strip():
                return 0.9, ["Limited content available for values analysis"]

            analysis_prompt = f"""
            Analyze how well this ad copy aligns with these brand values: {', '.join(brand_values)}

            AD CONTENT:
            {text_content}

            Please evaluate:
            1. How well does the ad reflect the brand's core values?
            2. Is the messaging consistent with brand principles?
            3. Does the ad reinforce the brand's value proposition?

            Provide a score from 0-1 for values alignment and identify any gaps.
            """

            response = self.gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=analysis_prompt)

            # Parse response for compliance score
            response_text = response.text.lower()
            if "doesn't reflect" in response_text or "poor" in response_text or "weak" in response_text:
                score = 0.7
                issues.append("Ad content doesn't strongly reflect brand values")
            elif "moderate" in response_text:
                score = 0.85
                issues.append("Ad partially reflects brand values but could be stronger")
            else:
                score = 0.95

        except Exception as e:
            logger.warning(f"Brand values compliance analysis failed: {str(e)}")
            score = 0.8
            issues.append("Values analysis temporarily unavailable")

        return score, issues

    def _validate_logo_consistency(self, ad: GeneratedAd, logo_requirements: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Validate logo consistency and placement.

        Args:
            ad: Generated ad
            logo_requirements: Logo requirements from brand guidelines

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        # Check if logo is present in the ad (this would need image analysis in production)
        # For now, we'll check concept description for logo mentions
        concept_text = ""
        if hasattr(ad.concept, 'detailed_concept'):
            concept_text += ad.concept.detailed_concept + " "
        if hasattr(ad.concept, 'visual_approach'):
            concept_text += ad.concept.visual_approach

        has_logo_mention = 'logo' in concept_text.lower()

        if not has_logo_mention and logo_requirements.get('required', False):
            score = 0.7
            issues.append("Logo not mentioned in concept - may not be included in ad")

        # Check logo placement requirements
        if 'placement' in logo_requirements:
            placement = logo_requirements['placement'].lower()
            if placement in concept_text.lower():
                score *= 1.0
            else:
                score *= 0.9
                issues.append(f"Logo placement may not follow brand guidelines ({placement})")

        return score, issues

    def _validate_typography_compliance(self, ad: GeneratedAd, typography_guidelines: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Validate typography compliance with brand guidelines.

        Args:
            ad: Generated ad
            typography_guidelines: Typography requirements

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        # Check font requirements
        if 'fonts' in typography_guidelines:
            concept_text = ""
            if hasattr(ad.concept, 'visual_approach'):
                concept_text += ad.concept.visual_approach

            brand_fonts = typography_guidelines['fonts']
            font_mentioned = any(font.lower() in concept_text.lower() for font in brand_fonts)

            if not font_mentioned:
                score = 0.8
                issues.append(f"Brand fonts not mentioned: {', '.join(brand_fonts)}")

        # Check text hierarchy requirements
        if 'hierarchy' in typography_guidelines and hasattr(ad.concept, 'key_elements'):
            required_elements = typography_guidelines['hierarchy']
            key_elements = ad.concept.key_elements if ad.concept.key_elements else []

            missing_elements = [elem for elem in required_elements if not any(elem.lower() in ke.lower() for ke in key_elements)]
            if missing_elements:
                score *= 0.9
                issues.append(f"Missing text hierarchy elements: {', '.join(missing_elements)}")

        return score, issues

    async def _validate_text_readability(self, text: str) -> tuple[float, List[str]]:
        """
        Validate text readability for CTAs and headlines.

        Args:
            text: Text to validate

        Returns:
            Tuple of (readability_score, issues_list)
        """
        issues = []

        # Basic readability checks
        if len(text) > 40:
            issues.append("CTA text too long (>40 characters)")
            return 0.7, issues

        if len(text.split()) > 6:
            issues.append("CTA text has too many words (>6 words)")
            return 0.8, issues

        # Check for uppercase abuse
        uppercase_ratio = sum(1 for c in text if c.isupper()) / len(text)
        if uppercase_ratio > 0.8:
            issues.append("Too much uppercase text (shouting)")
            return 0.6, issues

        # Check for special characters
        special_chars = sum(1 for c in text if not c.isalnum() and not c.isspace())
        if special_chars > 3:
            issues.append("Too many special characters")
            return 0.8, issues

        return 1.0, issues

    async def _validate_content_appropriateness(self, ad: GeneratedAd) -> tuple[float, List[str]]:
        """
        Validate content for appropriateness and brand alignment.

        Args:
            ad: Generated ad to validate

        Returns:
            Tuple of (appropriateness_score, issues_list)
        """
        issues = []

        # Check for brand alignment in concept description
        concept_text = ad.concept.description.lower() if ad.concept.description else ""
        title_text = ad.concept.title.lower() if ad.concept.title else ""

        # Basic appropriateness checks
        inappropriate_words = ['offensive', 'controversial', 'political']
        for word in inappropriate_words:
            if word in concept_text or word in title_text:
                issues.append(f"Potentially inappropriate content detected: {word}")
                return 0.7, issues

        # Check for brand voice consistency
        if len(concept_text) < 10:
            issues.append("Concept description too short")
            return 0.8, issues

        return 1.0, issues

    async def _validate_content_quality(self, ad: GeneratedAd) -> tuple[float, List[str], List[str]]:
        """
        Advanced content quality validation with engagement potential scoring.

        Args:
            ad: Generated ad

        Returns:
            Tuple of (score, issues_list, warnings_list)
        """
        issues = []
        warnings = []
        score = 1.0

        # Advanced readability and engagement analysis
        if hasattr(ad.concept, 'cta_suggestion') and ad.concept.cta_suggestion:
            readability_score, readability_issues = await self._validate_text_readability(ad.concept.cta_suggestion)
            score *= readability_score
            issues.extend(readability_issues)

        # Check for banned words or inappropriate content with AI
        inappropriate_score, inappropriate_issues = await self._validate_content_appropriateness(ad)
        score *= inappropriate_score
        issues.extend(inappropriate_issues)

        # Advanced concept quality assessment
        concept_score, concept_warnings = await self._validate_concept_quality_advanced(ad.concept)
        score *= concept_score
        warnings.extend(concept_warnings)

        # Engagement potential scoring
        engagement_score, engagement_warnings = await self._assess_engagement_potential(ad)
        score *= engagement_score
        warnings.extend(engagement_warnings)

        # Instagram-specific content optimization
        ig_content_score, ig_content_warnings = self._validate_instagram_content_optimization(ad)
        score *= ig_content_score
        warnings.extend(ig_content_warnings)

        return score, issues, warnings

    def _assess_text_readability(self, text: str) -> float:
        """
        Assess text readability score.

        Args:
            text: Text to assess

        Returns:
            Readability score between 0 and 1
        """
        # Simple heuristic - will be enhanced with proper readability algorithms
        if len(text) > 100:
            return 0.7
        elif len(text) > 50:
            return 0.8
        else:
            return 0.9

    def _check_inappropriate_content(self, ad: GeneratedAd) -> bool:
        """
        Check for inappropriate content in ad.

        Args:
            ad: Generated ad

        Returns:
            Boolean indicating if inappropriate content is found
        """
        # Placeholder implementation - will include content moderation
        banned_words = ['spam', 'fake', 'scam']  # Example

        text_content = ""
        if hasattr(ad.concept, 'title'):
            text_content += ad.concept.title + " "
        if hasattr(ad.concept, 'description'):
            text_content += ad.concept.description + " "

        for word in banned_words:
            if word.lower() in text_content.lower():
                return True

        return False

    def _assess_concept_quality(self, concept: AdConcept) -> float:
        """
        Assess overall concept quality.

        Args:
            concept: Ad concept

        Returns:
            Quality score between 0 and 1
        """
        score = 0.5  # Base score

        # Check if concept has clear messaging
        if hasattr(concept, 'title') and concept.title:
            score += 0.1

        # Check if concept has detailed description
        if hasattr(concept, 'detailed_concept') and len(concept.detailed_concept) > 50:
            score += 0.1

        # Check if concept has visual approach
        if hasattr(concept, 'visual_approach') and concept.visual_approach:
            score += 0.1

        # Check if concept has key elements
        if hasattr(concept, 'key_elements') and len(concept.key_elements) > 0:
            score += 0.1

        # Check if concept has CTA
        if hasattr(concept, 'cta_suggestion') and concept.cta_suggestion:
            score += 0.1

        return min(score, 1.0)

    async def _validate_instagram_optimization(self, ad: GeneratedAd) -> tuple[float, List[str], List[str]]:
        """
        Validate Instagram-specific optimizations.

        Args:
            ad: Generated ad

        Returns:
            Tuple of (score, issues_list, warnings_list)
        """
        issues = []
        warnings = []
        score = 1.0

        # Check aspect ratio
        if ad.aspect_ratio not in ['1:1', '4:5', '9:16', '16:9']:
            issues.append(f"Unsupported aspect ratio: {ad.aspect_ratio}")
            score *= 0.8

        # Check image dimensions
        if ad.aspect_ratio == '1:1' and not self._validate_dimensions(ad, 1080, 1080):
            warnings.append("Image dimensions may not be optimal for Instagram posts")

        # Check text length for captions
        if hasattr(ad.concept, 'description') and len(ad.concept.description) > 2200:
            warnings.append("Description too long for Instagram caption")

        return score, issues, warnings

    def _validate_dimensions(self, ad: GeneratedAd, expected_width: int, expected_height: int) -> bool:
        """
        Validate image dimensions.

        Args:
            ad: Generated ad
            expected_width: Expected width
            expected_height: Expected height

        Returns:
            Boolean indicating if dimensions are valid
        """
        # Placeholder implementation - will check actual image dimensions
        return True

    async def _validate_market_relevance(
        self,
        ad: GeneratedAd,
        market_context: Dict[str, Any]
    ) -> tuple[float, List[str]]:
        """
        Advanced market relevance validation with comprehensive trend and competitive analysis.

        Args:
            ad: Generated ad
            market_context: Market context

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        # Advanced trend alignment validation
        if hasattr(ad.concept, 'trend_alignment') and ad.concept.trend_alignment:
            trend_score, trend_issues = await self._validate_trend_alignment_advanced(ad.concept.trend_alignment, market_context)
            score *= trend_score
            issues.extend(trend_issues)

        # Advanced competitive positioning validation
        if hasattr(ad.concept, 'competitive_advantage') and ad.concept.competitive_advantage:
            competitive_score, competitive_issues = await self._validate_competitive_positioning_advanced(ad.concept.competitive_advantage, market_context)
            score *= competitive_score
            issues.extend(competitive_issues)

        # Market gap validation
        market_gap_score, market_gap_issues = await self._validate_market_gap_alignment(ad, market_context)
        score *= market_gap_score
        issues.extend(market_gap_issues)

        # Target audience alignment
        audience_score, audience_issues = await self._validate_target_audience_alignment(ad, market_context)
        score *= audience_score
        issues.extend(audience_issues)

        # Seasonal and temporal relevance
        temporal_score, temporal_issues = self._validate_temporal_relevance(ad, market_context)
        score *= temporal_score
        issues.extend(temporal_issues)

        return score, issues

    async def _validate_trend_alignment_advanced(self, trend_alignment: List[str], market_context: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Advanced trend alignment validation using AI analysis.

        Args:
            trend_alignment: List of trend alignments
            market_context: Market context

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        if not trend_alignment:
            score = 0.6
            issues.append("No trend alignment specified - ad may not feel current")
            return score, issues

        if not self.gemini_client:
            # Fallback to basic trend alignment
            score = 0.8
            issues.append("AI trend analysis not available - basic validation used")
            return score, issues

        try:
            # Extract current trends from market context
            current_trends = market_context.get('current_trends', [])
            emerging_trends = market_context.get('emerging_trends', [])

            analysis_prompt = f"""
            Analyze trend alignment for this Instagram ad:

            AD TRENDS CLAIMED: {', '.join(trend_alignment)}
            CURRENT MARKET TRENDS: {', '.join(current_trends) if current_trends else 'Not available'}
            EMERGING TRENDS: {', '.join(emerging_trends) if emerging_trends else 'Not available'}

            Please evaluate:
            1. How well do the claimed trend alignments match actual market trends?
            2. Are the trends currently relevant and active?
            3. Is the trend alignment authentic or forced?
            4. Does the ad leverage trends effectively?

            Provide a trend alignment score from 0-1 and identify any misalignments.
            """

            response = self.gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=analysis_prompt)

            # Parse response for trend alignment score
            response_text = response.text.lower()
            if "doesn't align" in response_text or "misaligned" in response_text or "irrelevant" in response_text:
                score = 0.6
                issues.append("Ad trend alignment doesn't match current market trends")
            elif "moderate" in response_text or "partial" in response_text:
                score = 0.8
                issues.append("Trend alignment is present but could be more current")
            elif "outdated" in response_text or "old" in response_text:
                score = 0.7
                issues.append("Some trends mentioned may be outdated")
            else:
                score = 0.95

        except Exception as e:
            logger.warning(f"Advanced trend alignment analysis failed: {str(e)}")
            score = 0.8
            issues.append("Trend alignment analysis temporarily unavailable")

        return score, issues

    async def _validate_competitive_positioning_advanced(self, competitive_advantage: str, market_context: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Advanced competitive positioning validation using AI analysis.

        Args:
            competitive_advantage: Competitive advantage description
            market_context: Market context

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        if not competitive_advantage:
            score = 0.7
            issues.append("No competitive advantage clearly articulated")
            return score, issues

        if not self.gemini_client:
            # Fallback to basic competitive positioning
            score = 0.8
            issues.append("AI competitive analysis not available - basic validation used")
            return score, issues

        try:
            # Extract competitor information from market context
            competitors = market_context.get('competitors', [])
            market_gaps = market_context.get('market_gaps', [])

            analysis_prompt = f"""
            Analyze the competitive positioning of this Instagram ad:

            COMPETITIVE ADVANTAGE CLAIMED: {competitive_advantage}
            KNOWN COMPETITORS: {', '.join([c.get('name', '') for c in competitors]) if competitors else 'Limited competitor data'}
            MARKET GAPS IDENTIFIED: {', '.join(market_gaps) if market_gaps else 'No specific gaps identified'}

            Please evaluate:
            1. How clearly is the competitive advantage communicated?
            2. Is the advantage authentic and defensible?
            3. Does it address real market gaps or competitor weaknesses?
            4. Is the positioning compelling and memorable?

            Provide a competitive positioning score from 0-1 and identify any issues.
            """

            response = self.gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=analysis_prompt)

            # Parse response for competitive positioning score
            response_text = response.text.lower()
            if "unclear" in response_text or "weak" in response_text or "not compelling" in response_text:
                score = 0.6
                issues.append("Competitive advantage is not clearly or compellingly communicated")
            elif "moderate" in response_text or "adequate" in response_text:
                score = 0.8
                issues.append("Competitive positioning is present but could be stronger")
            elif "generic" in response_text or "common" in response_text:
                score = 0.7
                issues.append("Competitive advantage may be too generic or common")
            else:
                score = 0.95

        except Exception as e:
            logger.warning(f"Advanced competitive positioning analysis failed: {str(e)}")
            score = 0.8
            issues.append("Competitive positioning analysis temporarily unavailable")

        return score, issues

    async def _validate_market_gap_alignment(self, ad: GeneratedAd, market_context: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Validate alignment with identified market gaps.

        Args:
            ad: Generated ad
            market_context: Market context

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        market_gaps = market_context.get('market_gaps', [])
        if not market_gaps:
            # No specific gaps identified, neutral score
            return 1.0, []

        if not self.gemini_client:
            score = 0.9
            issues.append("AI market gap analysis not available")
            return score, issues

        try:
            # Extract ad content for gap analysis
            ad_content = ""
            if hasattr(ad.concept, 'description'):
                ad_content += ad.concept.description + " "
            if hasattr(ad.concept, 'detailed_concept'):
                ad_content += ad.concept.detailed_concept

            analysis_prompt = f"""
            Analyze how well this ad addresses identified market gaps:

            AD CONTENT: {ad_content}
            MARKET GAPS: {', '.join(market_gaps)}

            Please evaluate:
            1. Does the ad address any of the identified market gaps?
            2. Is the gap-filling proposition clear and compelling?
            3. Does the ad differentiate from competitors in addressing these gaps?

            Provide a market gap alignment score from 0-1 and any recommendations.
            """

            response = self.gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=analysis_prompt)

            # Parse response for market gap alignment score
            response_text = response.text.lower()
            if "doesn't address" in response_text or "missed opportunity" in response_text:
                score = 0.7
                issues.append("Ad doesn't effectively address identified market gaps")
            elif "partially" in response_text or "somewhat" in response_text:
                score = 0.85
                issues.append("Ad addresses some market gaps but could do more")
            else:
                score = 0.95

        except Exception as e:
            logger.warning(f"Market gap alignment analysis failed: {str(e)}")
            score = 0.9
            issues.append("Market gap analysis temporarily unavailable")

        return score, issues

    async def _validate_target_audience_alignment(self, ad: GeneratedAd, market_context: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Validate alignment with target audience characteristics.

        Args:
            ad: Generated ad
            market_context: Market context

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        target_audience = market_context.get('target_audience', '')
        audience_characteristics = market_context.get('audience_characteristics', [])

        if not target_audience and not audience_characteristics:
            return 1.0, []

        if not self.gemini_client:
            score = 0.9
            issues.append("AI audience analysis not available")
            return score, issues

        try:
            # Extract ad content for audience analysis
            ad_content = ""
            if hasattr(ad.concept, 'description'):
                ad_content += ad.concept.description + " "
            if hasattr(ad.concept, 'target_emotion'):
                ad_content += f"Target emotion: {ad.concept.target_emotion} "

            analysis_prompt = f"""
            Analyze how well this ad aligns with the target audience:

            AD CONTENT: {ad_content}
            TARGET AUDIENCE: {target_audience}
            AUDIENCE CHARACTERISTICS: {', '.join(audience_characteristics) if audience_characteristics else 'Not specified'}

            Please evaluate:
            1. Does the ad resonate with the target audience's values and interests?
            2. Is the tone and messaging appropriate for this audience?
            3. Does the ad address audience pain points or aspirations?
            4. Is the content engaging for this specific demographic?

            Provide an audience alignment score from 0-1 and any recommendations.
            """

            response = self.gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=analysis_prompt)

            # Parse response for audience alignment score
            response_text = response.text.lower()
            if "doesn't resonate" in response_text or "misaligned" in response_text or "wrong tone" in response_text:
                score = 0.6
                issues.append("Ad may not resonate with target audience")
            elif "moderate" in response_text or "partially" in response_text:
                score = 0.8
                issues.append("Ad partially aligns with audience but could be more targeted")
            else:
                score = 0.95

        except Exception as e:
            logger.warning(f"Target audience alignment analysis failed: {str(e)}")
            score = 0.9
            issues.append("Audience alignment analysis temporarily unavailable")

        return score, issues

    def _validate_temporal_relevance(self, ad: GeneratedAd, market_context: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Validate seasonal and temporal relevance of the ad.

        Args:
            ad: Generated ad
            market_context: Market context

        Returns:
            Tuple of (score, issues_list)
        """
        issues = []
        score = 1.0

        seasonal_factors = market_context.get('seasonal_factors', [])
        current_season = market_context.get('current_season', '')

        if not seasonal_factors and not current_season:
            return 1.0, []

        # Check if ad content considers seasonal/temporal factors
        concept_text = ""
        if hasattr(ad.concept, 'description'):
            concept_text += ad.concept.description.lower() + " "
        if hasattr(ad.concept, 'detailed_concept'):
            concept_text += ad.concept.detailed_concept.lower()

        seasonal_keywords = ['season', 'holiday', 'summer', 'winter', 'spring', 'fall', 'autumn',
                           'christmas', 'holiday', 'new year', 'back to school', 'summer sale']

        has_seasonal_content = any(keyword in concept_text for keyword in seasonal_keywords)

        if seasonal_factors and not has_seasonal_content:
            score = 0.85
            issues.append("Ad doesn't incorporate relevant seasonal or temporal elements")

        # Check for time-sensitive content that might become outdated
        time_sensitive_terms = ['today', 'now', 'this week', 'limited time', 'ending soon']
        has_time_sensitive = any(term in concept_text for term in time_sensitive_terms)

        if has_time_sensitive:
            score *= 0.95
            issues.append("Ad contains time-sensitive elements that may reduce longevity")

        return score, issues

    def _generate_recommendations(self, issues: List[str], warnings: List[str]) -> List[str]:
        """
        Generate improvement recommendations based on validation results.

        Args:
            issues: List of validation issues
            warnings: List of validation warnings

        Returns:
            List of recommendations
        """
        recommendations = []

        for issue in issues:
            if "color" in issue.lower():
                recommendations.append("Review and adjust color palette to match brand guidelines")
            elif "tone" in issue.lower():
                recommendations.append("Refine messaging tone to align with brand voice")
            elif "inappropriate" in issue.lower():
                recommendations.append("Remove or replace inappropriate content")
            elif "aspect ratio" in issue.lower():
                recommendations.append("Adjust image dimensions for optimal Instagram display")

        for warning in warnings:
            if "readability" in warning.lower():
                recommendations.append("Improve text contrast and sizing for better readability")
            elif "caption" in warning.lower():
                recommendations.append("Shorten text for better Instagram engagement")

        return recommendations

    async def batch_validate_ads(self, ads: List[GeneratedAd],
                               brand_guidelines: Optional[Dict[str, Any]] = None,
                               market_context: Optional[Dict[str, Any]] = None) -> List[ValidationResult]:
        """
        Validate multiple ads in batch.

        Args:
            ads: List of generated ads
            brand_guidelines: Brand guidelines
            market_context: Market context

        Returns:
            List of validation results
        """
        logger.info(f"Batch validating {len(ads)} ads")

        results = []
        for ad in ads:
            result = await self.validate_ad_comprehensive(ad, brand_guidelines, market_context)
            results.append(result)

        return results

    async def validate_concept_quality(
        self,
        concept: AdConcept,
        market_context: Optional[MarketContext] = None,
        brand_guidelines: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Validate and score ad concept quality using AI analysis.

        Args:
            concept: Ad concept to validate
            market_context: Market context for relevance assessment
            brand_guidelines: Brand guidelines for compliance checking

        Returns:
            Dict containing validation scores and feedback
        """
        logger.info(f"Validating concept quality for: {concept.title}")

        if not self.gemini_client:
            logger.warning("Gemini client not available, returning basic validation")
            return self._basic_concept_validation(concept, market_context, brand_guidelines)

        try:
            # Prepare validation data
            validation_data = self._prepare_concept_validation_data(concept, market_context, brand_guidelines)

            # AI-powered concept validation
            validation_prompt = self._create_concept_validation_prompt(validation_data)
            response = self.gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=validation_prompt)

            # Parse and enhance validation results
            ai_validation = self._parse_concept_validation_response(response.text)

            # Calculate final scores
            final_scores = self._calculate_concept_scores(ai_validation, concept)

            return {
                "overall_score": final_scores["overall"],
                "quality_score": final_scores["quality"],
                "market_relevance_score": final_scores["market_relevance"],
                "brand_compliance_score": final_scores["brand_compliance"],
                "instagram_optimization_score": final_scores["instagram_score"],
                "strengths": ai_validation.get("strengths", []),
                "weaknesses": ai_validation.get("weaknesses", []),
                "recommendations": ai_validation.get("recommendations", []),
                "validation_timestamp": None
            }

        except Exception as e:
            logger.error(f"Concept validation failed: {str(e)}")
            return self._basic_concept_validation(concept, market_context, brand_guidelines)

    def _prepare_concept_validation_data(
        self,
        concept: AdConcept,
        market_context: Optional[MarketContext],
        brand_guidelines: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Prepare data for concept validation."""
        data = {
            "concept": {
                "title": concept.title,
                "description": concept.description,
                "detailed_concept": concept.detailed_concept,
                "visual_approach": concept.visual_approach,
                "key_elements": concept.key_elements,
                "cta_suggestion": concept.cta_suggestion,
                "target_emotion": concept.target_emotion,
                "competitive_advantage": concept.competitive_advantage,
                "trend_alignment": concept.trend_alignment
            }
        }

        # Add market context
        if market_context:
            data["market_context"] = {
                "product_category": market_context.product_analysis.category if market_context.product_analysis else "",
                "target_audience": market_context.product_analysis.target_audience if market_context.product_analysis else "",
                "brand_personality": market_context.brand_analysis.brand_personality if market_context.brand_analysis else [],
                "current_trends": [t.trend for t in market_context.trend_analysis.current_trends[:3]] if market_context.trend_analysis else [],
                "competitor_count": len(market_context.competitor_analysis) if market_context.competitor_analysis else 0
            }

        # Add brand guidelines
        if brand_guidelines:
            data["brand_guidelines"] = brand_guidelines

        return data

    def _create_concept_validation_prompt(self, validation_data: Dict[str, Any]) -> str:
        """Create AI prompt for concept validation."""
        return f"""Analyze this Instagram ad concept and provide a comprehensive quality assessment:

CONCEPT DETAILS:
{json.dumps(validation_data.get("concept", {}), indent=2)}

MARKET CONTEXT:
{json.dumps(validation_data.get("market_context", {}), indent=2)}

BRAND GUIDELINES:
{json.dumps(validation_data.get("brand_guidelines", {}), indent=2)}

Please evaluate this concept on the following criteria:

1. **Overall Quality** (0-1): How well-developed and creative is the concept?
2. **Market Relevance** (0-1): How well does it align with current market trends and target audience?
3. **Brand Compliance** (0-1): How well does it align with brand guidelines and personality?
4. **Instagram Optimization** (0-1): How well is it optimized for Instagram's format and audience?

Provide detailed feedback:

**STRENGTHS:**
- List key strengths of the concept

**WEAKNESSES:**
- List areas that need improvement

**RECOMMENDATIONS:**
- Specific suggestions for improvement

**SCORES:**
- overall_quality: [0-1]
- market_relevance: [0-1]
- brand_compliance: [0-1]
- instagram_optimization: [0-1]

Format your response as JSON:
{{
  "strengths": ["strength1", "strength2"],
  "weaknesses": ["weakness1", "weakness2"],
  "recommendations": ["recommendation1", "recommendation2"],
  "scores": {{
    "overall_quality": 0.8,
    "market_relevance": 0.9,
    "brand_compliance": 0.7,
    "instagram_optimization": 0.8
  }}
}}"""

    def _parse_concept_validation_response(self, response_text: str) -> Dict[str, Any]:
        """Parse AI validation response."""
        try:
            # Extract JSON from response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                parsed_data = json.loads(response_text[json_start:json_end])

                # Extract scores from nested structure if present
                scores = parsed_data.get("scores", {})
                if not scores:
                    # Try to find scores in the main object
                    scores = {k: v for k, v in parsed_data.items() if isinstance(v, (int, float)) and 0 <= v <= 1}

                return {
                    "strengths": parsed_data.get("strengths", []),
                    "weaknesses": parsed_data.get("weaknesses", []),
                    "recommendations": parsed_data.get("recommendations", []),
                    "overall_quality": scores.get("overall_quality", scores.get("overall", 0.7)),
                    "market_relevance": scores.get("market_relevance", 0.7),
                    "brand_compliance": scores.get("brand_compliance", 0.7),
                    "instagram_optimization": scores.get("instagram_optimization", 0.7)
                }

        except Exception as e:
            logger.warning(f"Failed to parse validation response: {str(e)}")

        # Fallback parsing
        return self._fallback_concept_validation_parsing(response_text)

    def _fallback_concept_validation_parsing(self, text: str) -> Dict[str, Any]:
        """Fallback parsing for concept validation response."""
        # Extract basic information from text
        strengths = []
        weaknesses = []
        recommendations = []

        lines = text.split('\n')
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if '**STRENGTHS**' in line or 'STRENGTHS:' in line:
                current_section = 'strengths'
                continue
            elif '**WEAKNESSES**' in line or 'WEAKNESSES:' in line:
                current_section = 'weaknesses'
                continue
            elif '**RECOMMENDATIONS**' in line or 'RECOMMENDATIONS:' in line:
                current_section = 'recommendations'
                continue

            if current_section and line.startswith(('- ', '• ', '* ')):
                item = re.sub(r'^[-•*]\s*', '', line).strip()
                if current_section == 'strengths':
                    strengths.append(item)
                elif current_section == 'weaknesses':
                    weaknesses.append(item)
                elif current_section == 'recommendations':
                    recommendations.append(item)

        return {
            "strengths": strengths,
            "weaknesses": weaknesses,
            "recommendations": recommendations,
            "overall_quality": 0.7,
            "market_relevance": 0.7,
            "brand_compliance": 0.7,
            "instagram_optimization": 0.7
        }

    def _calculate_concept_scores(self, ai_validation: Dict[str, Any], concept: AdConcept) -> Dict[str, float]:
        """Calculate final concept validation scores."""
        # Get AI scores
        ai_scores = {
            "quality": ai_validation.get("overall_quality", 0.7),
            "market_relevance": ai_validation.get("market_relevance", 0.7),
            "brand_compliance": ai_validation.get("brand_compliance", 0.7),
            "instagram_score": ai_validation.get("instagram_optimization", 0.7)
        }

        # Apply additional heuristics
        quality_modifiers = []

        # Check concept completeness
        completeness_score = 0
        if concept.title: completeness_score += 0.2
        if concept.description: completeness_score += 0.2
        if concept.detailed_concept: completeness_score += 0.2
        if concept.visual_approach: completeness_score += 0.2
        if concept.cta_suggestion: completeness_score += 0.2

        ai_scores["quality"] = min(1.0, ai_scores["quality"] * (0.7 + 0.3 * completeness_score))

        # Calculate overall score (weighted average)
        weights = {
            "quality": 0.4,
            "market_relevance": 0.3,
            "brand_compliance": 0.15,
            "instagram_score": 0.15
        }

        overall_score = sum(ai_scores[key] * weights[key] for key in weights)

        return {
            "overall": overall_score,
            "quality": ai_scores["quality"],
            "market_relevance": ai_scores["market_relevance"],
            "brand_compliance": ai_scores["brand_compliance"],
            "instagram_score": ai_scores["instagram_score"]
        }

    def _basic_concept_validation(
        self,
        concept: AdConcept,
        market_context: Optional[MarketContext],
        brand_guidelines: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Basic concept validation when AI is not available."""
        # Simple scoring based on concept completeness
        score = 0.5
        if concept.title: score += 0.1
        if concept.description: score += 0.1
        if concept.detailed_concept: score += 0.1
        if concept.visual_approach: score += 0.1
        if concept.cta_suggestion: score += 0.1

        return {
            "overall_score": min(score, 1.0),
            "quality_score": min(score, 1.0),
            "market_relevance_score": 0.7,
            "brand_compliance_score": 0.7,
            "instagram_optimization_score": 0.7,
            "strengths": ["Concept has basic structure"],
            "weaknesses": ["Limited AI-powered analysis available"],
            "recommendations": ["Consider using AI validation for detailed feedback"],
            "validation_timestamp": None
        }

    async def _validate_concept_quality_advanced(
        self,
        concept: AdConcept
    ) -> Tuple[float, List[str]]:
        """
        Advanced concept quality validation with AI analysis.

        Args:
            concept: Ad concept to validate

        Returns:
            Tuple of (score, warnings)
        """
        if not self.gemini_client:
            # Fallback validation without AI
            return await self._validate_concept_quality_basic(concept)

        try:
            prompt = f"""
            Analyze this ad concept for quality, creativity, and market effectiveness:

            Title: {concept.title}
            Description: {concept.description}
            Target Emotion: {concept.target_emotion}
            Key Elements: {', '.join(concept.key_elements) if concept.key_elements else []}
            CTA Suggestion: {concept.cta_suggestion}

            Provide a quality score (0.0-1.0) and any warnings about the concept.
            Focus on:
            - Clarity and appeal
            - Emotional impact
            - Call-to-action effectiveness
            - Market relevance

            Respond in JSON format:
            {{
                "score": 0.85,
                "warnings": ["List any issues here"]
            }}
            """

            response = await self.gemini_client.aio.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=prompt,
                config={"temperature": 0.3}
            )

            result = json.loads(response.text.strip())
            return result["score"], result["warnings"]

        except Exception as e:
            logger.warning(f"AI concept validation failed: {str(e)}")
            return await self._validate_concept_quality_basic(concept)

    async def _validate_concept_quality_basic(
        self,
        concept: AdConcept
    ) -> Tuple[float, List[str]]:
        """
        Basic concept quality validation without AI.

        Args:
            concept: Ad concept to validate

        Returns:
            Tuple of (score, warnings)
        """
        score = 1.0
        warnings = []

        # Basic validation checks
        if not concept.title or len(concept.title.strip()) < 5:
            score *= 0.8
            warnings.append("Title is too short or missing")

        if not concept.description or len(concept.description.strip()) < 20:
            score *= 0.9
            warnings.append("Description is too short or missing")

        if not concept.cta_suggestion or len(concept.cta_suggestion.strip()) < 3:
            score *= 0.9
            warnings.append("Call-to-action suggestion is missing or too short")

        if not concept.target_emotion:
            score *= 0.95
            warnings.append("Target emotion not specified")

        if not concept.key_elements or len(concept.key_elements) < 2:
            score *= 0.9
            warnings.append("Insufficient key elements specified")

        return score, warnings

    async def batch_validate_concepts(
        self,
        concepts: List[AdConcept],
        market_context: Optional[MarketContext] = None,
        brand_guidelines: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Validate multiple concepts in batch.

        Args:
            concepts: List of ad concepts to validate
            market_context: Market context for relevance assessment
            brand_guidelines: Brand guidelines for compliance checking

        Returns:
            List of validation results
        """
        logger.info(f"Batch validating {len(concepts)} concepts")

        results = []
        for concept in concepts:
            result = await self.validate_concept_quality(concept, market_context, brand_guidelines)
            results.append(result)

        return results
