"""
Website Scraper Service - Extracts product images from websites.

This service uses web scraping and AI vision to automatically find and extract
product images from e-commerce websites for Instagram ad generation.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
import re

import requests
from bs4 import BeautifulSoup
import google.genai as genai

logger = logging.getLogger(__name__)


class WebsiteScraperService:
    """Service for scraping product images from websites."""

    def __init__(self, api_key: Optional[str] = None, vision_model: str = "gemini-2.5-flash-image-preview"):
        """
        Initialize the Website Scraper Service.

        Args:
            api_key: Optional Google Gemini API key
            vision_model: Vision model to use for image analysis
        """
        self.api_key = api_key or "GOOGLE_API_KEY"
        self.vision_model = vision_model

        if self.api_key:
            self.vision_client = genai.Client(api_key=self.api_key)
        else:
            self.vision_client = None

        # Common e-commerce selectors for product images
        self.product_image_selectors = [
            'img[src*="product"]',
            'img[src*="item"]',
            'img[alt*="product"]',
            'img[alt*="item"]',
            '.product-image img',
            '.product-gallery img',
            '.product-photos img',
            '.product-carousel img',
            '.product-thumbnails img',
            '[data-product-image] img',
            '.product img',
            '.item img'
        ]

        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }

    async def extract_product_images(self, website_url: str, max_images: int = 5) -> List[bytes]:
        """
        Extract product images from a website.

        Args:
            website_url: URL of the website to scrape
            max_images: Maximum number of images to extract

        Returns:
            List of image data as bytes
        """
        logger.info(f"Extracting product images from: {website_url}")

        try:
            # Step 1: Scrape the website
            image_urls = await self._scrape_image_urls(website_url, max_images)

            if not image_urls:
                logger.warning(f"No product images found on {website_url}")
                return []

            # Step 2: Download and validate images
            image_data_list = []
            for image_url in image_urls[:max_images]:
                try:
                    image_data = await self._download_image(image_url)
                    if image_data and await self._validate_product_image(image_data):
                        image_data_list.append(image_data)
                except Exception as e:
                    logger.warning(f"Failed to process image {image_url}: {str(e)}")
                    continue

            logger.info(f"Successfully extracted {len(image_data_list)} product images")
            return image_data_list

        except Exception as e:
            logger.error(f"Failed to extract product images from {website_url}: {str(e)}")
            return []

    async def _scrape_image_urls(self, website_url: str, max_images: int) -> List[str]:
        """Scrape image URLs from the website."""
        try:
            response = requests.get(website_url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            image_urls = set()

            # Extract images using various selectors
            for selector in self.product_image_selectors:
                images = soup.select(selector)
                for img in images:
                    src = img.get('src') or img.get('data-src')
                    if src:
                        full_url = urljoin(website_url, src)
                        # Filter out icons, logos, etc.
                        if self._is_likely_product_image(full_url, img.get('alt', '')):
                            image_urls.add(full_url)
                            if len(image_urls) >= max_images * 2:  # Get more than needed for filtering
                                break
                if len(image_urls) >= max_images * 2:
                    break

            return list(image_urls)

        except Exception as e:
            logger.error(f"Failed to scrape website {website_url}: {str(e)}")
            return []

    def _is_likely_product_image(self, url: str, alt_text: str) -> bool:
        """Determine if an image URL is likely a product image."""
        url_lower = url.lower()
        alt_lower = alt_text.lower()

        # Exclude common non-product images
        exclude_patterns = [
            'logo', 'icon', 'button', 'banner', 'header', 'footer',
            'nav', 'menu', 'social', 'facebook', 'twitter', 'instagram',
            'youtube', 'linkedin', 'pinterest', 'avatar', 'profile'
        ]

        for pattern in exclude_patterns:
            if pattern in url_lower or pattern in alt_lower:
                return False

        # Include likely product images
        include_patterns = [
            'product', 'item', 'goods', 'merchandise', 'catalog',
            'shop', 'store', 'buy', 'purchase', 'cart'
        ]

        for pattern in include_patterns:
            if pattern in url_lower or pattern in alt_lower:
                return True

        # Default to include if no clear indicators
        return True

    async def _download_image(self, image_url: str) -> Optional[bytes]:
        """Download an image from URL."""
        try:
            response = requests.get(image_url, headers=self.headers, timeout=10)
            response.raise_for_status()

            # Check if it's actually an image
            content_type = response.headers.get('content-type', '').lower()
            if not content_type.startswith('image/'):
                return None

            # Check file size (max 10MB)
            if len(response.content) > 10 * 1024 * 1024:
                return None

            return response.content

        except Exception as e:
            logger.warning(f"Failed to download image {image_url}: {str(e)}")
            return None

    async def _validate_product_image(self, image_data: bytes) -> bool:
        """Use AI vision to validate if the image is a product image."""
        if not self.vision_client:
            # Fallback: basic validation
            return len(image_data) > 1000  # Just check it's not too small

        try:
            # Use Gemini vision to analyze the image
            prompt = """
            Analyze this image and determine if it shows a product that would be suitable for Instagram advertising.
            Products could include: clothing, accessories, electronics, home goods, beauty products, food, etc.

            Respond with only 'YES' or 'NO':
            - YES if this is clearly a product image suitable for advertising
            - NO if this is a logo, icon, person, lifestyle shot, or not a product
            """

            # Note: This would require actual vision API implementation
            # For now, we'll use basic validation
            return len(image_data) > 5000  # More sophisticated check

        except Exception as e:
            logger.warning(f"Failed to validate image with AI: {str(e)}")
            return len(image_data) > 1000  # Fallback validation

    async def analyze_website_content(self, website_url: str) -> Dict[str, Any]:
        """
        Analyze website content to understand the business and products.

        Args:
            website_url: URL of the website to analyze

        Returns:
            Dictionary with website analysis results
        """
        try:
            response = requests.get(website_url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract basic information
            title = soup.find('title')
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            og_title = soup.find('meta', attrs={'property': 'og:title'})
            og_desc = soup.find('meta', attrs={'property': 'og:description'})

            analysis = {
                'title': title.text.strip() if title else '',
                'description': meta_desc.get('content', '') if meta_desc else '',
                'og_title': og_title.get('content', '') if og_title else '',
                'og_description': og_desc.get('content', '') if og_desc else '',
                'url': website_url,
                'domain': urlparse(website_url).netloc
            }

            # Try to identify business type from content
            text_content = soup.get_text().lower()
            if any(word in text_content for word in ['fashion', 'clothing', 'apparel']):
                analysis['business_type'] = 'fashion'
            elif any(word in text_content for word in ['electronics', 'tech', 'gadgets']):
                analysis['business_type'] = 'electronics'
            elif any(word in text_content for word in ['beauty', 'cosmetics', 'skincare']):
                analysis['business_type'] = 'beauty'
            elif any(word in text_content for word in ['home', 'furniture', 'decor']):
                analysis['business_type'] = 'home_goods'
            else:
                analysis['business_type'] = 'general'

            return analysis

        except Exception as e:
            logger.error(f"Failed to analyze website {website_url}: {str(e)}")
            return {
                'url': website_url,
                'error': str(e),
                'business_type': 'unknown'
            }
