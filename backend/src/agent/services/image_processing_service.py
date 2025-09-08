"""
Image Processing Service - Handles image manipulation and optimization.

This service processes product images, integrates logos, applies text overlays,
and optimizes images for different Instagram formats.
"""

from typing import Tuple, Optional, Dict, Any, List
from PIL import Image, ImageDraw, ImageFont
import io
import logging
import base64
import os
import json

import google.genai as genai

from ..models.ad_models import AdConcept

logger = logging.getLogger(__name__)


class ImageProcessingService:
    """
    Service for processing and manipulating images for ad generation.
    """

    def __init__(self, api_key=None):
        """Initialize the Image Processing Service."""
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            logger.warning("No Google API key found. Set GOOGLE_API_KEY environment variable.")

        self.supported_formats = ['JPEG', 'PNG', 'WebP']
        self.instagram_formats = {
            'post': (1080, 1080),      # 1:1 aspect ratio
            'story': (1080, 1920),     # 9:16 aspect ratio
            'reel': (1080, 1920),      # 9:16 aspect ratio (vertical)
            'landscape': (1080, 608)   # 16:9 aspect ratio
        }

    async def process_product_image(self, image_data: bytes) -> Dict[str, Any]:
        """
        Process and analyze product image.

        Args:
            image_data: Raw image data

        Returns:
            Dict containing processed image info and analysis
        """
        logger.info("Processing product image")

        try:
            # Open image with PIL
            image = Image.open(io.BytesIO(image_data))

            # Get image properties
            width, height = image.size
            format_type = image.format or 'Unknown'

            # Convert to RGB if necessary
            if image.mode not in ('RGB', 'RGBA'):
                image = image.convert('RGB')

            # Analyze image content (placeholder for AI analysis)
            analysis = self._analyze_image_content(image)

            return {
                'original_size': (width, height),
                'format': format_type,
                'mode': image.mode,
                'processed_image': image,
                'analysis': analysis
            }

        except Exception as e:
            logger.error(f"Failed to process product image: {str(e)}")
            raise

    def _analyze_image_content(self, image: Image.Image) -> Dict[str, Any]:
        """
        Analyze image content for ad generation insights.

        Args:
            image: PIL Image object

        Returns:
            Dict containing image analysis results
        """
        # Placeholder implementation - will be enhanced with AI analysis
        return {
            'dominant_colors': self._extract_dominant_colors(image),
            'composition': self._analyze_composition(image),
            'text_areas': [],  # Areas where text can be placed
            'focal_points': [],  # Main subject areas
            'background_type': 'unknown'
        }

    def _extract_dominant_colors(self, image: Image.Image, num_colors: int = 5) -> List[str]:
        """
        Extract dominant colors from image.

        Args:
            image: PIL Image object
            num_colors: Number of dominant colors to extract

        Returns:
            List of hex color codes
        """
        # Simple color extraction - will be enhanced
        # This is a placeholder implementation
        return ['#000000', '#FFFFFF', '#808080']

    def _analyze_composition(self, image: Image.Image) -> Dict[str, Any]:
        """
        Analyze image composition for ad placement.

        Args:
            image: PIL Image object

        Returns:
            Dict containing composition analysis
        """
        width, height = image.size
        aspect_ratio = width / height

        return {
            'aspect_ratio': aspect_ratio,
            'orientation': 'landscape' if width > height else 'portrait',
            'rule_of_thirds': self._calculate_rule_of_thirds(width, height)
        }

    def _calculate_rule_of_thirds(self, width: int, height: int) -> Dict[str, Tuple[int, int]]:
        """
        Calculate rule of thirds grid points.

        Args:
            width: Image width
            height: Image height

        Returns:
            Dict containing rule of thirds points
        """
        third_width = width // 3
        third_height = height // 3

        return {
            'top_left': (third_width, third_height),
            'top_right': (2 * third_width, third_height),
            'bottom_left': (third_width, 2 * third_height),
            'bottom_right': (2 * third_width, 2 * third_height),
            'center': (width // 2, height // 2)
        }

    async def integrate_logo(self, base_image: Image.Image, logo_data: bytes,
                           position: str = 'bottom_right', scale: float = 0.2) -> Image.Image:
        """
        Integrate logo into base image with intelligent positioning and scaling.

        Args:
            base_image: Base product image
            logo_data: Logo image data
            position: Logo position ('top_left', 'top_right', 'bottom_left', 'bottom_right', 'auto')
            scale: Logo scale relative to base image (0.1 to 0.3 recommended)

        Returns:
            Image with integrated logo
        """
        logger.info(f"Integrating logo at position: {position} with scale: {scale}")

        try:
            # Open and preprocess logo
            logo = Image.open(io.BytesIO(logo_data))

            # Convert logo to RGBA for transparency support
            if logo.mode != 'RGBA':
                logo = logo.convert('RGBA')

            # Auto-determine position if requested
            if position == 'auto':
                position = self._auto_determine_logo_position(base_image, logo)

            # Calculate optimal logo size
            logo_size = self._calculate_optimal_logo_size(base_image, logo, scale)

            # Resize logo with high quality
            logo = logo.resize(logo_size, Image.Resampling.LANCZOS)

            # Apply logo enhancements for better integration
            logo = self._enhance_logo_for_integration(logo)

            # Calculate final position
            position_coords = self._calculate_logo_position(
                base_image.size[0], base_image.size[1],
                logo_size[0], logo_size[1], position
            )

            # Ensure base image supports transparency
            if base_image.mode != 'RGBA':
                base_image = base_image.convert('RGBA')

            # Create result image
            result = base_image.copy()

            # Apply subtle background for logo if needed
            result = self._add_logo_background_if_needed(result, logo, position_coords)

            # Composite logo with proper blending
            result.paste(logo, position_coords, logo)

            return result

        except Exception as e:
            logger.error(f"Failed to integrate logo: {str(e)}")
            raise

    def _auto_determine_logo_position(self, base_image: Image.Image, logo: Image.Image) -> str:
        """
        Automatically determine the best position for logo placement.

        Args:
            base_image: Base image
            logo: Logo image

        Returns:
            Best position string
        """
        width, height = base_image.size
        aspect_ratio = width / height

        # For square images, prefer bottom right
        if 0.9 <= aspect_ratio <= 1.1:
            return 'bottom_right'

        # For vertical images (stories/reels), prefer top
        elif aspect_ratio < 0.9:
            return 'top_right'

        # For horizontal images, prefer bottom
        else:
            return 'bottom_right'

    def _calculate_optimal_logo_size(self, base_image: Image.Image, logo: Image.Image, scale: float) -> Tuple[int, int]:
        """
        Calculate optimal logo size based on base image and desired scale.

        Args:
            base_image: Base image
            logo: Logo image
            scale: Desired scale factor

        Returns:
            Optimal (width, height) for logo
        """
        base_width, base_height = base_image.size
        logo_width, logo_height = logo.size

        # Calculate target width based on scale
        target_width = int(base_width * scale)

        # Ensure minimum and maximum sizes
        target_width = max(50, min(target_width, 200))  # Between 50-200 pixels

        # Maintain aspect ratio
        target_height = int(logo_height * (target_width / logo_width))

        return (target_width, target_height)

    def _enhance_logo_for_integration(self, logo: Image.Image) -> Image.Image:
        """
        Enhance logo for better integration with background image.

        Args:
            logo: Logo image

        Returns:
            Enhanced logo image
        """
        # This is a placeholder for logo enhancement techniques
        # Could include: contrast adjustment, shadow addition, etc.
        return logo

    def _add_logo_background_if_needed(self, base_image: Image.Image, logo: Image.Image,
                                     position: Tuple[int, int]) -> Image.Image:
        """
        Add subtle background behind logo if needed for better visibility.

        Args:
            base_image: Base image
            logo: Logo image
            position: Logo position

        Returns:
            Image with potential logo background
        """
        # This is a placeholder for background addition logic
        # Could analyze background brightness and add semi-transparent background
        return base_image

    async def integrate_logo_with_adaptive_scaling(self, base_image: Image.Image, logo_data: bytes,
                                                 aspect_ratio: str = "1:1") -> Image.Image:
        """
        Integrate logo with adaptive scaling based on aspect ratio and image content.

        Args:
            base_image: Base image
            logo_data: Logo data
            aspect_ratio: Image aspect ratio

        Returns:
            Image with intelligently placed logo
        """
        logger.info(f"Integrating logo with adaptive scaling for {aspect_ratio} aspect ratio")

        # Adjust scale based on aspect ratio
        scale_map = {
            "1:1": 0.18,    # Square format
            "4:5": 0.16,    # Portrait format
            "9:16": 0.14,   # Story/Reel format
            "16:9": 0.20    # Landscape format
        }

        scale = scale_map.get(aspect_ratio, 0.18)

        # Use auto-positioning for intelligent placement
        return await self.integrate_logo(base_image, logo_data, position='auto', scale=scale)

    async def add_brand_watermark(self, image: Image.Image, brand_name: str,
                                opacity: float = 0.3) -> Image.Image:
        """
        Add a subtle brand watermark to the image.

        Args:
            image: Base image
            brand_name: Brand name for watermark
            opacity: Watermark opacity (0-1)

        Returns:
            Image with watermark
        """
        logger.info(f"Adding watermark for brand: {brand_name}")

        try:
            if image.mode != 'RGBA':
                image = image.convert('RGBA')

            # Create watermark layer
            watermark = Image.new('RGBA', image.size, (255, 255, 255, 0))
            draw = ImageDraw.Draw(watermark)

            # Calculate watermark position (diagonal)
            width, height = image.size
            font_size = max(12, min(width, height) // 50)

            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()

            # Position watermark diagonally
            text = f"© {brand_name}"
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            # Place in bottom right corner with margin
            margin = 20
            x = width - text_width - margin
            y = height - text_height - margin

            # Draw watermark with specified opacity
            alpha = int(255 * opacity)
            watermark_color = (255, 255, 255, alpha)  # White with transparency
            draw.text((x, y), text, fill=watermark_color, font=font)

            # Composite watermark onto image
            result = Image.alpha_composite(image, watermark)

            return result

        except Exception as e:
            logger.error(f"Failed to add watermark: {str(e)}")
            return image

    async def create_instagram_optimized_ad(self, concept_title: str, base_image: Image.Image,
                                          logo_data: Optional[bytes] = None,
                                          cta_text: Optional[str] = None,
                                          aspect_ratio: str = "1:1") -> Dict[str, Any]:
        """
        Create a fully optimized Instagram ad with all enhancements.

        Args:
            concept_title: Ad concept title
            base_image: Base generated image
            logo_data: Optional logo data
            cta_text: Optional call-to-action text
            aspect_ratio: Target aspect ratio

        Returns:
            Dict containing optimized ad and metadata
        """
        logger.info(f"Creating Instagram-optimized ad: {concept_title}")

        try:
            # Start with base image
            optimized_image = base_image.copy()

            # Add logo if provided
            if logo_data:
                optimized_image = await self.integrate_logo_with_adaptive_scaling(
                    optimized_image, logo_data, aspect_ratio
                )

            # Add CTA text overlay if provided
            if cta_text:
                optimized_image = await self._add_instagram_cta_overlay(
                    optimized_image, cta_text, aspect_ratio
                )

            # Optimize for Instagram format
            optimized_image = await self.optimize_for_instagram(optimized_image, aspect_ratio.split(':')[0])

            return {
                "image": optimized_image,
                "base64": await self.convert_to_base64(optimized_image),
                "aspect_ratio": aspect_ratio,
                "metadata": {
                    "has_logo": logo_data is not None,
                    "has_cta": cta_text is not None,
                    "instagram_optimized": True,
                    "concept_title": concept_title
                }
            }

        except Exception as e:
            logger.error(f"Failed to create Instagram-optimized ad: {str(e)}")
            # Return basic optimized version on failure
            try:
                basic_optimized = await self.optimize_for_instagram(base_image, aspect_ratio.split(':')[0])
                return {
                    "image": basic_optimized,
                    "base64": await self.convert_to_base64(basic_optimized),
                    "aspect_ratio": aspect_ratio,
                    "metadata": {
                        "has_logo": False,
                        "has_cta": False,
                        "instagram_optimized": True,
                        "error": str(e)
                    }
                }
            except:
                return {
                    "image": base_image,
                    "base64": await self.convert_to_base64(base_image),
                    "aspect_ratio": aspect_ratio,
                    "metadata": {
                        "has_logo": False,
                        "has_cta": False,
                        "instagram_optimized": False,
                        "error": str(e)
                    }
                }

    async def _add_instagram_cta_overlay(self, image: Image.Image, cta_text: str,
                                       aspect_ratio: str) -> Image.Image:
        """
        Add Instagram-optimized CTA overlay.

        Args:
            image: Base image
            cta_text: Call-to-action text
            aspect_ratio: Image aspect ratio

        Returns:
            Image with CTA overlay
        """
        # Calculate optimal position based on aspect ratio
        width, height = image.size

        if aspect_ratio == "9:16":  # Story/Reel
            # Position near bottom for stories
            position = (width // 2 - 150, height - 200)
            font_size = 48
        elif aspect_ratio == "1:1":  # Post
            # Center bottom for square posts
            position = (width // 2 - 100, height - 150)
            font_size = 40
        else:  # Other formats
            position = (width // 2 - 120, height - 120)
            font_size = 36

        return await self.add_text_overlay(
            image, cta_text, position, font_size,
            color=(255, 255, 255)  # White text
        )

    def _calculate_logo_position(self, base_width: int, base_height: int,
                               logo_width: int, logo_height: int, position: str) -> Tuple[int, int]:
        """
        Calculate logo position coordinates.

        Args:
            base_width: Base image width
            base_height: Base image height
            logo_width: Logo width
            logo_height: Logo height
            position: Position string

        Returns:
            Tuple of (x, y) coordinates
        """
        margin = 20  # pixels from edge

        if position == 'top_left':
            return (margin, margin)
        elif position == 'top_right':
            return (base_width - logo_width - margin, margin)
        elif position == 'bottom_left':
            return (margin, base_height - logo_height - margin)
        elif position == 'bottom_right':
            return (base_width - logo_width - margin, base_height - logo_height - margin)
        else:
            # Default to bottom right
            return (base_width - logo_width - margin, base_height - logo_height - margin)

    async def add_text_overlay(self, image: Image.Image, text: str,
                             position: Tuple[int, int], font_size: int = 40,
                             color: Tuple[int, int, int] = (255, 255, 255)) -> Image.Image:
        """
        Add text overlay to image.

        Args:
            image: Base image
            text: Text to overlay
            position: (x, y) position for text
            font_size: Font size
            color: RGB color tuple

        Returns:
            Image with text overlay
        """
        logger.info(f"Adding text overlay: {text[:50]}...")

        try:
            # Convert to RGBA if needed
            if image.mode != 'RGBA':
                image = image.convert('RGBA')

            # Create drawing context
            draw = ImageDraw.Draw(image)

            # Use default font (will be enhanced with custom fonts)
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()

            # Add text with shadow for better visibility
            shadow_offset = 2
            shadow_color = (0, 0, 0, 128)  # Semi-transparent black

            # Draw shadow
            draw.text((position[0] + shadow_offset, position[1] + shadow_offset),
                     text, font=font, fill=shadow_color)

            # Draw main text
            text_color = color + (255,) if len(color) == 3 else color
            draw.text(position, text, font=font, fill=text_color)

            return image

        except Exception as e:
            logger.error(f"Failed to add text overlay: {str(e)}")
            raise

    async def optimize_for_instagram(self, image: Image.Image, format_type: str = 'post') -> Image.Image:
        """
        Optimize image for specific Instagram format.

        Args:
            image: Input image
            format_type: Instagram format ('post', 'story', 'reel', 'landscape')

        Returns:
            Optimized image
        """
        logger.info(f"Optimizing image for Instagram {format_type} format")

        try:
            target_size = self.instagram_formats.get(format_type, (1080, 1080))

            # Resize image maintaining aspect ratio
            image.thumbnail(target_size, Image.Resampling.LANCZOS)

            # Create new image with exact dimensions (may add padding)
            new_image = Image.new('RGB', target_size, (255, 255, 255))

            # Center the resized image
            x = (target_size[0] - image.size[0]) // 2
            y = (target_size[1] - image.size[1]) // 2

            new_image.paste(image, (x, y))

            return new_image

        except Exception as e:
            logger.error(f"Failed to optimize image for Instagram: {str(e)}")
            raise

    async def convert_to_base64(self, image: Image.Image, format_type: str = 'JPEG') -> str:
        """
        Convert image to base64 string.

        Args:
            image: PIL Image object
            format_type: Image format ('JPEG', 'PNG', 'WebP')

        Returns:
            Base64 encoded image string
        """
        try:
            buffer = io.BytesIO()
            image.save(buffer, format=format_type, quality=95)
            buffer.seek(0)

            image_data = buffer.getvalue()
            base64_string = base64.b64encode(image_data).decode('utf-8')

            return f"data:image/{format_type.lower()};base64,{base64_string}"

        except Exception as e:
            logger.error(f"Failed to convert image to base64: {str(e)}")
            raise

    async def generate_ad_image(self, concept: AdConcept, aspect_ratio: str = "1:1",
                               product_images: Optional[List[bytes]] = None) -> Dict[str, Any]:
        """
        Generate ad image using Gemini Image Generation based on concept.

        Args:
            concept: Ad concept containing creative details
            aspect_ratio: Desired aspect ratio (1:1, 4:5, 9:16, 16:9)
            product_images: Optional product images for reference

        Returns:
            Dict containing generated image data and metadata
        """
        logger.info(f"Generating ad image for concept: {concept.title}")

        if not self.api_key:
            logger.warning("Gemini API key not available, returning placeholder")
            return self._get_placeholder_generated_image(concept, aspect_ratio)

        try:
            # Prepare image generation prompt
            prompt = self._create_image_generation_prompt(concept, aspect_ratio, product_images)

            # Generate image using Gemini with image generation capability
            client = genai.Client(api_key=self.api_key)
            logger.info(f"Attempting image generation with prompt length: {len(prompt)}")

            # Use Gemini model with image generation capabilities
            # Prepare contents with product images as reference
            contents = []

            # Add product images as reference if available
            if product_images and len(product_images) > 0:
                logger.info(f"Using {len(product_images)} product images as reference")
                for i, img_bytes in enumerate(product_images[:3]):  # Limit to 3 images for performance
                    try:
                        # Create proper image part for Gemini API
                        from google.genai import types

                        # Detect MIME type from image bytes
                        mime_type = self._detect_image_mime_type(img_bytes)

                        # Create image part from bytes
                        image_part = types.Part.from_bytes(
                            data=img_bytes,
                            mime_type=mime_type
                        )

                        # Add to contents
                        contents.append(image_part)
                        contents.append(f"Product image {i+1} for reference - use this as the main product in the ad")

                        logger.info(f"Added product image {i+1} ({len(img_bytes)} bytes) to generation request")
                    except Exception as img_error:
                        logger.warning(f"Failed to process product image {i+1}: {img_error}")
                        continue

            # Add the text prompt
            contents.append(prompt)

            # Try the image preview model first with proper modalities
            try:
                response = await client.aio.models.generate_content(
                    model='gemini-2.5-flash-image-preview',  # Image generation model
                    contents=contents,
                    config={
                        "temperature": 0.7,
                        "max_output_tokens": 8192,
                        "response_modalities": ["text", "image"]  # Request both text and image responses
                    }
                )
            except Exception as model_error:
                logger.warning(f"Image preview model failed: {model_error}, trying fallback model")
                # Fallback to regular Gemini model with product images
                response = await client.aio.models.generate_content(
                    model='gemini-1.5-pro',  # Fallback model
                    contents=contents,  # Use the same contents with product images
                    config={
                        "temperature": 0.7,
                        "max_output_tokens": 8192,
                    }
                )

            logger.info(f"Gemini response received, candidates: {len(response.candidates) if response.candidates else 0}")

            # Process the generated image
            if response.candidates and response.candidates[0].content.parts:
                logger.info(f"Response has {len(response.candidates[0].content.parts)} parts")

                # Extract image from response (this depends on Gemini's response format)
                image_data = self._extract_image_from_response(response)
                logger.info(f"Extracted image data size: {len(image_data) if image_data else 0} bytes")

                if image_data and len(image_data) > 0:  # Only process if we have valid image data
                    logger.info("Processing extracted image data")
                    processed_image = self._process_generated_image(image_data, aspect_ratio)

                    result = {
                        "image_url": "",  # We'll use base64 for now
                        "base64_data": await self.convert_to_base64(processed_image)
                    }
                    logger.info(f"Successfully generated image with base64 length: {len(result['base64_data'])}")
                    return result
                else:
                    logger.warning("Failed to extract valid image data from Gemini response - using placeholder")
                    return self._get_placeholder_generated_image(concept, aspect_ratio)
            else:
                logger.warning("No image generated by Gemini (no candidates or parts) - using placeholder")
                return self._get_placeholder_generated_image(concept, aspect_ratio)

        except Exception as e:
            logger.error(f"Image generation failed: {str(e)}")
            return self._get_placeholder_generated_image(concept, aspect_ratio)

    def _detect_image_mime_type(self, image_bytes: bytes) -> str:
        """
        Detect MIME type from image bytes.

        Args:
            image_bytes: Raw image bytes

        Returns:
            MIME type string
        """
        try:
            # Check the first few bytes to determine format
            if image_bytes.startswith(b'\xff\xd8\xff'):
                return "image/jpeg"
            elif image_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
                return "image/png"
            elif image_bytes.startswith(b'GIF87a') or image_bytes.startswith(b'GIF89a'):
                return "image/gif"
            elif image_bytes.startswith(b'RIFF') and image_bytes[8:12] == b'WEBP':
                return "image/webp"
            else:
                # Default to JPEG if we can't detect
                logger.warning("Could not detect image MIME type, defaulting to JPEG")
                return "image/jpeg"
        except Exception as e:
            logger.warning(f"Error detecting MIME type: {e}, defaulting to JPEG")
            return "image/jpeg"

    def _create_image_generation_prompt(self, concept: AdConcept, aspect_ratio: str, product_images: Optional[List[bytes]] = None) -> str:
        """Create detailed prompt for Gemini image generation."""
        # Determine dimensions based on aspect ratio
        dimensions = self._get_dimensions_for_aspect_ratio(aspect_ratio)

        # Build prompt based on whether we have product images
        base_prompt = f"""Create a stunning Instagram ad image:

CONCEPT: {concept.title}
DESCRIPTION: {concept.description[:100]}...
VISUAL STYLE: {concept.visual_approach[:100]}
KEY ELEMENTS: {', '.join(concept.key_elements[:3])}
EMOTION: {concept.target_emotion}
CTA: {concept.cta_suggestion}

Requirements:
- {dimensions[0]}x{dimensions[1]} pixels, {aspect_ratio} aspect ratio
- Clean, modern Instagram aesthetic
- Professional and engaging design
- High-quality, conversion-focused
- Vibrant colors, clean composition

Make it visually striking and optimized for Instagram."""

        if product_images and len(product_images) > 0:
            prompt = base_prompt + f"""

IMPORTANT: Use the provided product images as reference. Incorporate the actual product(s) from the reference images into your generated ad image. The generated image should feature the real product(s) with the creative concept applied around them."""
        else:
            prompt = base_prompt + """

Note: No product reference images provided - generate a representative product image based on the concept description."""

        return prompt

    def _get_dimensions_for_aspect_ratio(self, aspect_ratio: str) -> Tuple[int, int]:
        """Get pixel dimensions for aspect ratio."""
        ratio_map = {
            "1:1": (1024, 1024),
            "4:5": (1024, 1280),
            "9:16": (1024, 1792),
            "16:9": (1792, 1024)
        }
        return ratio_map.get(aspect_ratio, (1024, 1024))

    def _extract_image_from_response(self, response) -> bytes:
        """Extract image data from Gemini response."""
        try:
            logger.info("Starting image extraction from Gemini response")

            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                logger.info(f"Processing candidate with content: {type(candidate.content) if hasattr(candidate, 'content') else 'No content'}")

                if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                    logger.info(f"Found {len(candidate.content.parts)} parts in response")

                    for i, part in enumerate(candidate.content.parts):
                        logger.info(f"Processing part {i}: type={type(part)}, attributes={[attr for attr in dir(part) if not attr.startswith('_')]}")

                        # Handle different Gemini response formats
                        if hasattr(part, 'inline_data') and part.inline_data:
                            logger.info("Found inline_data in part")
                            # Extract base64 image data
                            base64_data = getattr(part.inline_data, 'data', None)
                            if base64_data:
                                logger.info(f"Found base64 data, type: {type(base64_data)}, length: {len(base64_data) if isinstance(base64_data, (str, bytes)) else 'unknown'}")

                                # If it's already bytes, check if it's raw image data
                                if isinstance(base64_data, bytes):
                                    logger.info(f"Data is already bytes, length: {len(base64_data)}")

                                    # First, try to decode as base64 (common Gemini format)
                                    try:
                                        # Convert bytes to string and clean it
                                        base64_string = base64_data.decode('utf-8', errors='ignore').strip()
                                        # Remove any data URL prefix if present
                                        if ',' in base64_string:
                                            base64_string = base64_string.split(',')[1]
                                        # Clean and pad the base64 string
                                        base64_string = base64_string.replace(' ', '').replace('\n', '').replace('\r', '')
                                        missing_padding = len(base64_string) % 4
                                        if missing_padding:
                                            base64_string += '=' * (4 - missing_padding)

                                        decoded = base64.b64decode(base64_string)
                                        logger.info(f"Successfully decoded base64 to {len(decoded)} bytes")
                                        # Verify it's actually an image
                                        try:
                                            from PIL import Image
                                            import io
                                            Image.open(io.BytesIO(decoded))
                                            logger.info("Decoded data is valid image")
                                            return decoded
                                        except Exception:
                                            logger.warning("Decoded data is not a valid image, trying alternative approach")
                                    except Exception as decode_error:
                                        logger.info(f"Failed to decode as base64: {decode_error}")

                                    # If base64 decode failed, try direct image opening
                                    try:
                                        from PIL import Image
                                        import io
                                        Image.open(io.BytesIO(base64_data))
                                        logger.info("Data is raw image bytes, returning directly")
                                        return base64_data
                                    except Exception as img_error:
                                        logger.warning(f"Data is not raw image bytes either: {img_error}")
                                        logger.info("Returning raw bytes as final fallback")
                                        return base64_data

                                # If it's a string, decode as base64
                                elif isinstance(base64_data, str):
                                    logger.info(f"Data is string, attempting base64 decode")
                                    try:
                                        # Clean the base64 string
                                        clean_string = base64_data.strip().replace(' ', '').replace('\n', '').replace('\r', '')
                                        # Remove data URL prefix if present
                                        if ',' in clean_string:
                                            clean_string = clean_string.split(',')[1]
                                        # Add padding if needed
                                        missing_padding = len(clean_string) % 4
                                        if missing_padding:
                                            clean_string += '=' * (4 - missing_padding)

                                        decoded = base64.b64decode(clean_string)
                                        logger.info(f"Successfully decoded base64 string to {len(decoded)} bytes")
                                        return decoded
                                    except Exception as decode_error:
                                        logger.warning(f"Failed to decode base64 string: {decode_error}")
                                        logger.info(f"Returning encoded string as bytes, length: {len(base64_data)}")
                                        return base64_data.encode('utf-8')

                        elif hasattr(part, 'blob') and part.blob:
                            logger.info("Found blob in part")
                            # Alternative format for image data
                            blob_data = getattr(part.blob, 'data', None)
                            if blob_data:
                                logger.info(f"Found blob data, type: {type(blob_data)}, length: {len(blob_data) if isinstance(blob_data, (str, bytes)) else 'unknown'}")
                                try:
                                    decoded = base64.b64decode(blob_data)
                                    logger.info(f"Successfully decoded blob base64 to {len(decoded)} bytes")
                                    return decoded
                                except Exception as blob_error:
                                    logger.warning(f"Failed to decode blob base64: {blob_error}")
                                    if isinstance(blob_data, bytes):
                                        logger.info(f"Returning raw blob bytes, length: {len(blob_data)}")
                                        return blob_data
                                    elif isinstance(blob_data, str):
                                        logger.info(f"Returning encoded blob string as bytes, length: {len(blob_data)}")
                                        return blob_data.encode('utf-8')

                        # Check if part is directly the data
                        elif hasattr(part, 'data'):
                            logger.info("Found direct data in part")
                            data = getattr(part, 'data', None)
                            if data:
                                logger.info(f"Found direct data, type: {type(data)}, length: {len(data) if isinstance(data, (str, bytes)) else 'unknown'}")
                                if isinstance(data, bytes):
                                    logger.info(f"Returning direct bytes, length: {len(data)}")
                                    return data
                                elif isinstance(data, str):
                                    try:
                                        decoded = base64.b64decode(data)
                                        logger.info(f"Successfully decoded direct string base64 to {len(decoded)} bytes")
                                        return decoded
                                    except Exception as direct_error:
                                        logger.warning(f"Failed to decode direct string base64: {direct_error}")
                                        logger.info(f"Returning encoded direct string as bytes, length: {len(data)}")
                                        return data.encode('utf-8')

                        # Check for other potential image data attributes
                        elif hasattr(part, 'image') and part.image:
                            logger.info("Found image attribute in part")
                            image_data = getattr(part.image, 'data', None)
                            if image_data:
                                logger.info(f"Found image data, type: {type(image_data)}, length: {len(image_data) if isinstance(image_data, (str, bytes)) else 'unknown'}")
                                if isinstance(image_data, bytes):
                                    return image_data
                                elif isinstance(image_data, str):
                                    try:
                                        return base64.b64decode(image_data)
                                    except:
                                        return image_data.encode('utf-8')

                        # Log what we found in this part for debugging
                        else:
                            logger.info(f"Part {i} doesn't contain recognized image data attributes")
                            # Log all attributes for debugging
                            for attr in dir(part):
                                if not attr.startswith('_') and hasattr(part, attr):
                                    val = getattr(part, attr)
                                    if val is not None:
                                        logger.info(f"Part {i} has {attr}: {type(val)} = {str(val)[:100]}...")

            # Fallback: return empty bytes
            logger.warning("Could not extract image from Gemini response after checking all parts")
            return b""

        except Exception as e:
            logger.warning(f"Failed to extract image from response: {str(e)}")
            import traceback
            logger.warning(f"Traceback: {traceback.format_exc()}")
            return b""

    def _process_generated_image(self, image_data: bytes, aspect_ratio: str) -> Image.Image:
        """Process the generated image data."""
        try:
            if not image_data:
                # Create placeholder image
                dimensions = self._get_dimensions_for_aspect_ratio(aspect_ratio)
                image = Image.new('RGB', dimensions, color=(200, 200, 200))

                # Add placeholder text
                draw = ImageDraw.Draw(image)
                try:
                    font = ImageFont.truetype("arial.ttf", 40)
                except:
                    font = ImageFont.load_default()

                text = "Generated Ad Image"
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]

                x = (dimensions[0] - text_width) // 2
                y = (dimensions[1] - text_height) // 2

                draw.text((x, y), text, fill=(100, 100, 100), font=font)
                return image

            # Process actual image data
            try:
                image = Image.open(io.BytesIO(image_data))
            except Exception as img_error:
                logger.warning(f"Failed to open image data directly: {img_error}")
                # Try to decode as base64 if it's not raw bytes
                try:
                    # Check if the data looks like base64 (string type)
                    if isinstance(image_data, str):
                        # Clean the base64 string - remove data URL prefix if present
                        cleaned_data = image_data
                        if ',' in cleaned_data:
                            cleaned_data = cleaned_data.split(',')[1]

                        # Add padding if needed
                        missing_padding = len(cleaned_data) % 4
                        if missing_padding:
                            cleaned_data += '=' * (4 - missing_padding)

                        decoded_data = base64.b64decode(cleaned_data)
                        image = Image.open(io.BytesIO(decoded_data))
                    else:
                        # If it's not a string, assume it's already bytes and try to open directly
                        image = Image.open(io.BytesIO(image_data))
                except Exception as b64_error:
                    logger.error(f"Failed to decode image as base64: {b64_error}")
                    # Return placeholder if all attempts fail
                    dimensions = self._get_dimensions_for_aspect_ratio(aspect_ratio)
                    return Image.new('RGB', dimensions, color=(200, 200, 200))

            # Ensure correct dimensions
            target_dimensions = self._get_dimensions_for_aspect_ratio(aspect_ratio)
            if image.size != target_dimensions:
                image = image.resize(target_dimensions, Image.Resampling.LANCZOS)

            return image

        except Exception as e:
            logger.error(f"Failed to process generated image: {str(e)}")
            # Return placeholder on error
            dimensions = self._get_dimensions_for_aspect_ratio(aspect_ratio)
            return Image.new('RGB', dimensions, color=(200, 200, 200))

    def _get_placeholder_generated_image(self, concept: AdConcept, aspect_ratio: str) -> Dict[str, Any]:
        """Get placeholder generated image when AI generation fails."""
        try:
            dimensions = self._get_dimensions_for_aspect_ratio(aspect_ratio)

            # Create placeholder image
            image = Image.new('RGB', dimensions, color=(240, 240, 240))
            draw = ImageDraw.Draw(image)

            # Add placeholder text
            try:
                font = ImageFont.truetype("arial.ttf", 60)
            except:
                font = ImageFont.load_default()

            text = f"Ad Preview\n{concept.title[:30]}..." if len(concept.title) > 30 else f"Ad Preview\n{concept.title}"
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            x = (dimensions[0] - text_width) // 2
            y = (dimensions[1] - text_height) // 2

            draw.text((x, y), text, fill=(100, 100, 100), font=font)

            # Convert to base64 properly
            base64_data = self.convert_to_base64(image)

            return {
                "image_url": "",
                "base64_data": base64_data
            }
        except Exception as e:
            logger.error(f"Failed to create placeholder image: {e}")
            # Fallback to a simple base64 encoded placeholder
            return {
                "image_url": "",
                "base64_data": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcUFhYaHSUfGhsjHBYWICwgIyYnKSopGR8tMC0oMCUoKSj/2wBDAQcHBwoIChMKChMoGhYaKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCj/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwA/vAA="
            }

    async def generate_ad_with_overlays(self, concept: AdConcept, product_images: List[bytes],
                                       logo_data: Optional[bytes] = None,
                                       aspect_ratio: str = "1:1") -> Dict[str, Any]:
        """
        Generate complete ad with overlays (logo, text) using AI and image processing.

        Args:
            concept: Ad concept
            product_images: Product images for reference
            logo_data: Optional logo data
            aspect_ratio: Desired aspect ratio

        Returns:
            Dict containing final ad image and metadata
        """
        logger.info(f"Generating complete ad for concept: {concept.title}")

        try:
            # Generate base ad image
            generated_result = await self.generate_ad_image(concept, aspect_ratio, product_images)
            base_image = generated_result["image"]

            # Add logo if provided
            if logo_data:
                base_image = await self.integrate_logo(
                    base_image, logo_data,
                    position='bottom_right', scale=0.15
                )

            # Add text overlay for CTA
            if concept.cta_suggestion:
                # Calculate text position (bottom center)
                width, height = base_image.size
                text_position = (width // 2 - 100, height - 100)  # Adjust as needed

                base_image = await self.add_text_overlay(
                    base_image,
                    concept.cta_suggestion,
                    text_position,
                    font_size=48,
                    color=(255, 255, 255)
                )

            # Optimize for Instagram format
            optimized_image = await self.optimize_for_instagram(base_image, aspect_ratio.split(':')[0])

            return {
                "image": optimized_image,
                "base64": await self.convert_to_base64(optimized_image),
                "aspect_ratio": aspect_ratio,
                "metadata": {
                    "concept_id": concept.concept_id,
                    "has_logo": logo_data is not None,
                    "has_text_overlay": bool(concept.cta_suggestion),
                    "generation_timestamp": None
                }
            }

        except Exception as e:
            logger.error(f"Complete ad generation failed: {str(e)}")
            return self._get_placeholder_generated_image(concept, aspect_ratio)
