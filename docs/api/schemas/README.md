# API Data Schemas

## 📋 Overview

This document defines the data structures and schemas used in the Instagram Ad Generation API, based on the existing comprehensive data models.

## 🔧 Core Schemas

### AdGenerationRequest
```python
@dataclass
class AdGenerationRequest:
    """Request model for ad generation."""
    product_images: List[bytes]
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    ad_count: int = 3
    brand_guidelines: Optional[str] = None
    target_audience: Optional[str] = None
    market_focus: str = "national"  # local | national | global
    aspect_ratio: str = "1:1"
```

**Field Descriptions**:
- `product_images`: List of base64-encoded image data
- `logo_url`: Optional URL to brand logo
- `website_url`: Optional brand website for analysis
- `ad_count`: Number of ads to generate (1-10)
- `brand_guidelines`: Brand voice and style guidelines
- `target_audience`: Target demographic information
- `market_focus`: Geographic market scope
- `aspect_ratio`: Desired ad aspect ratio

---

### AdGenerationResponse
```python
@dataclass
class AdGenerationResponse:
    """Response model for ad generation."""
    job_id: str
    status: str  # pending | processing | completed | failed
    generated_ads: List[GeneratedAd] = field(default_factory=list)
    market_insights: Optional[MarketInsights] = None
    concepts: List[AdConcept] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    estimated_completion: Optional[datetime] = None
    error_message: Optional[str] = None
```

---

### MarketContext
```python
@dataclass
class MarketContext:
    """Comprehensive market context for ad generation."""
    product_analysis: Optional[ProductAnalysis] = None
    brand_analysis: Optional[BrandAnalysis] = None
    competitor_analysis: List[CompetitorAnalysis] = field(default_factory=list)
    trend_analysis: Optional[TrendAnalysis] = None
    competitive_positioning: Optional[CompetitivePositioning] = None
    market_segmentation: Optional[MarketSegmentation] = None
```

---

### ProductAnalysis
```python
@dataclass
class ProductAnalysis:
    """Analysis results for product images."""
    product_name: str
    category: str
    key_features: List[str]
    target_audience: str
    price_positioning: str
    unique_selling_points: List[str]
    visual_characteristics: Dict[str, Any]
    market_opportunity: str
```

---

### BrandAnalysis
```python
@dataclass
class BrandAnalysis:
    """Analysis results for brand and website."""
    brand_name: str
    industry: str
    brand_personality: List[str]
    target_audience: str
    competitors: List[str]
    brand_values: List[str]
    visual_identity: Dict[str, Any]
    brand_positioning: str
```

---

### CompetitorAnalysis
```python
@dataclass
class CompetitorAnalysis:
    """Analysis of a specific competitor."""
    competitor_name: str
    website_url: str
    market_share: float
    strengths: List[str]
    weaknesses: List[str]
    ad_strategies: List[str]
    brand_positioning: str
    target_audience: str
```

---

### TrendAnalysis
```python
@dataclass
class TrendAnalysis:
    """Comprehensive trend analysis."""
    current_trends: List[TrendData]
    emerging_trends: List[TrendData]
    seasonal_factors: List[str]
    platform_specific_trends: Dict[str, List[str]]
    consumer_behavior_shifts: List[str]
```

---

### CompetitivePositioning
```python
@dataclass
class CompetitivePositioning:
    """Overall competitive positioning insights."""
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]
    threats: List[str]
    unique_value_proposition: str
    competitive_advantages: List[str]
    market_position: str
    recommended_positioning: str
```

---

### AdConcept
```python
@dataclass
class AdConcept:
    """Generated ad concept with market insights."""
    concept_id: str
    title: str
    description: str
    detailed_concept: str
    visual_approach: str
    key_elements: List[str]
    cta_suggestion: str
    target_emotion: str
    quality_score: float
    market_relevance_score: float
    competitive_advantage: str
    trend_alignment: List[str]
```

---

### GeneratedAd
```python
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
```

---

### GenerationStatus
```python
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
```

---

### ExportFormat
```python
@dataclass
class ExportFormat:
    """Export format specification."""
    format_type: str  # instagram_post | instagram_story | instagram_reel | png | jpg
    include_metadata: bool = False
    quality: int = 95
```

---

### ExportResponse
```python
@dataclass
class ExportResponse:
    """Response model for ad export."""
    export_url: str
    format: str
    metadata: Optional[Dict[str, Any]] = None
    export_timestamp: datetime = field(default_factory=datetime.now)
```

## 🔄 Validation Rules

### AdGenerationRequest Validation
```python
# ad_count validation
assert 1 <= ad_count <= 10, "ad_count must be between 1 and 10"

# market_focus validation
valid_focuses = ['local', 'national', 'global']
assert market_focus in valid_focuses, f"market_focus must be one of {valid_focuses}"

# File size validation
for image in product_images:
    assert len(image) <= 10 * 1024 * 1024, "Image files must be ≤ 10MB"
```

### ExportFormat Validation
```python
# format_type validation
supported_formats = ['instagram_post', 'instagram_story', 'instagram_reel', 'png', 'jpg']
assert format_type in supported_formats, f"format_type must be one of {supported_formats}"

# quality validation
assert 1 <= quality <= 100, "quality must be between 1 and 100"
```

## 📊 Enum Values

### Market Focus
- `local` - Local/regional market
- `national` - National market
- `global` - International/global market

### Aspect Ratios
- `1:1` - Square (Instagram posts)
- `4:5` - Vertical (Instagram stories)
- `9:16` - Vertical video (Instagram reels)
- `16:9` - Horizontal (various formats)

### Status Values
- `pending` - Job queued/starting
- `processing` - Currently processing
- `completed` - Successfully finished
- `failed` - Error occurred

### Export Formats
- `instagram_post` - Square 1:1 (1080x1080)
- `instagram_story` - Vertical 9:16 (1080x1920)
- `instagram_reel` - Vertical 9:16 (1080x1920)
- `png` - PNG format
- `jpg` - JPEG format

## 🔗 Relationships

### Schema Relationships
```
AdGenerationRequest
├── product_images (List[bytes])
├── logo_url (Optional[str])
├── website_url (Optional[str])
└── ... (other fields)

AdGenerationResponse
├── job_id (str)
├── generated_ads (List[GeneratedAd])
│   ├── concept (AdConcept)
│   │   ├── market_relevance_score (float)
│   │   └── trend_alignment (List[str])
│   └── market_insights (Optional[Dict])
├── market_insights (Optional[MarketInsights])
│   ├── product_analysis (Optional[ProductAnalysis])
│   ├── brand_analysis (Optional[BrandAnalysis])
│   ├── competitor_analysis (List[CompetitorAnalysis])
│   ├── trend_analysis (Optional[TrendAnalysis])
│   └── competitive_positioning (Optional[CompetitivePositioning])
└── concepts (List[AdConcept])
```

## 📝 Usage Examples

### Creating Ad Generation Request
```python
request = AdGenerationRequest(
    product_images=[image_bytes_1, image_bytes_2],
    logo_url="https://example.com/logo.png",
    website_url="https://example.com",
    ad_count=3,
    brand_guidelines="Modern, professional brand voice...",
    target_audience="Millennials interested in sustainable products",
    market_focus="national"
)
```

### Processing Market Context
```python
market_context = MarketContext(
    product_analysis=ProductAnalysis(
        product_name="Eco-Friendly Water Bottle",
        category="Sustainable Products",
        key_features=["BPA-free", "Insulated", "Recyclable"],
        target_audience="Environmentally conscious millennials",
        # ... other fields
    ),
    brand_analysis=BrandAnalysis(
        brand_name="GreenLife",
        industry="Sustainable Products",
        brand_personality=["Eco-friendly", "Modern", "Trustworthy"],
        # ... other fields
    ),
    competitor_analysis=[
        CompetitorAnalysis(
            competitor_name="EcoBottle Co",
            market_share=0.15,
            strengths=["Strong brand recognition", "Wide distribution"],
            # ... other fields
        )
    ]
)
```

## 🔍 Data Flow

1. **Input Validation** → AdGenerationRequest
2. **Market Analysis** → MarketContext
3. **Concept Generation** → List[AdConcept]
4. **Ad Generation** → List[GeneratedAd]
5. **Response Creation** → AdGenerationResponse

## 📚 Related Documentation

- [API Endpoints](../endpoints/ad-generation.md)
- [Backend Development](../../development/backend/)
- [Testing Guide](../../development/testing/)

---

*Schema Version: 1.0.0 | Last Updated: 2024-01-15*
