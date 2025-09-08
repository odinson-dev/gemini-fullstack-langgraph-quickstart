# Ad Generation API Endpoints

## 📋 Overview

This document details the REST API endpoints for the Instagram Ad Generation system, leveraging the existing comprehensive infrastructure.

## 🔗 Base URL
```
http://localhost:8000/api
```

## 📝 Endpoints

### 1. Generate Ads
**Endpoint**: `POST /generate-ads`

**Description**: Main endpoint for generating Instagram ads with comprehensive market analysis and competitive intelligence.

**Request Body**:
```json
{
  "product_images": ["base64_encoded_image_data"],
  "logo_url": "https://example.com/logo.png",
  "website_url": "https://example.com",
  "ad_count": 3,
  "brand_guidelines": "Brand voice and guidelines text",
  "target_audience": "Demographic and psychographic data",
  "market_focus": "national"
}
```

**Response**:
```json
{
  "job_id": "ad_gen_abc123",
  "status": "pending",
  "generated_ads": [],
  "market_insights": null,
  "concepts": [],
  "created_at": "2024-01-15T10:30:00Z",
  "estimated_completion": "2024-01-15T10:35:00Z"
}
```

**Status Codes**:
- `200` - Success, job started
- `400` - Invalid request data
- `500` - Server error

---

### 2. Get Generation Status
**Endpoint**: `GET /ad-generation/{job_id}/status`

**Description**: Retrieve the current status and progress of an ad generation job.

**Response**:
```json
{
  "job_id": "ad_gen_abc123",
  "status": "processing",
  "progress": 75,
  "current_step": "Generating ad concepts...",
  "generated_ads": [...],
  "market_insights": {...},
  "error_message": null
}
```

**Status Codes**:
- `200` - Success
- `404` - Job not found

---

### 3. Export Single Ad
**Endpoint**: `POST /ads/{ad_id}/export`

**Description**: Export a single generated ad in the specified Instagram format.

**Request Body**:
```json
{
  "format_type": "instagram_post",
  "include_metadata": true,
  "quality": 95
}
```

**Response**:
```json
{
  "export_url": "/exports/ad_123_instagram_post.jpg",
  "format": "instagram_post",
  "metadata": {...},
  "export_timestamp": "2024-01-15T10:35:00Z"
}
```

**Supported Formats**:
- `instagram_post` - Square format (1:1)
- `instagram_story` - Vertical format (9:16)
- `instagram_reel` - Vertical video format (9:16)
- `png` - PNG format
- `jpg` - JPEG format

---

### 4. Batch Export Ads
**Endpoint**: `POST /ads/export`

**Description**: Export multiple ads as a ZIP file with comprehensive metadata.

**Request Body**:
```json
{
  "ad_ids": ["ad_123", "ad_456", "ad_789"],
  "format": "instagram_post",
  "include_metadata": true
}
```

**Response**:
```json
{
  "export_job_id": "export_xyz789",
  "status": "pending",
  "message": "Export job started",
  "estimated_completion": null
}
```

---

### 5. Get Export Status
**Endpoint**: `GET /export/{export_job_id}/status`

**Description**: Check the status of a batch export job.

**Response**:
```json
{
  "job_id": "export_xyz789",
  "status": "completed",
  "progress": 100,
  "current_step": "Export completed",
  "total_ads": 3,
  "processed_ads": 3,
  "export_url": "/api/export/export_xyz789/download",
  "created_at": "2024-01-15T10:30:00Z"
}
```

---

### 6. Download Export
**Endpoint**: `GET /export/{export_job_id}/download`

**Description**: Download the completed batch export ZIP file.

**Response**: Binary ZIP file download

---

### 7. Get Export Metadata
**Endpoint**: `GET /export/{export_job_id}/metadata`

**Description**: Retrieve comprehensive metadata for all ads in an export job.

**Response**:
```json
{
  "export_job_id": "export_xyz789",
  "export_timestamp": "2024-01-15T10:35:00Z",
  "total_ads": 3,
  "ads_metadata": [...],
  "summary": {
    "average_quality_score": 0.85,
    "total_estimated_engagement": "12.5%",
    "platform_recommendations": ["Instagram", "Facebook", "TikTok"]
  }
}
```

## 📊 Data Models

### AdGenerationRequest
```python
@dataclass
class AdGenerationRequest:
    product_images: List[bytes]          # Base64 encoded images
    logo_url: Optional[str] = None       # Brand logo URL
    website_url: Optional[str] = None    # Brand website
    ad_count: int = 3                   # Number of ads (1-10)
    brand_guidelines: Optional[str] = None
    target_audience: Optional[str] = None
    market_focus: str = "national"      # local/national/global
    aspect_ratio: str = "1:1"
```

### MarketContext
```python
@dataclass
class MarketContext:
    product_analysis: Optional[ProductAnalysis] = None
    brand_analysis: Optional[BrandAnalysis] = None
    competitor_analysis: List[CompetitorAnalysis] = []
    trend_analysis: Optional[TrendAnalysis] = None
    competitive_positioning: Optional[CompetitivePositioning] = None
    market_segmentation: Optional[MarketSegmentation] = None
```

### AdConcept
```python
@dataclass
class AdConcept:
    concept_id: str
    title: str
    description: str
    visual_approach: str
    key_elements: List[str]
    cta_suggestion: str
    target_emotion: str
    quality_score: float
    market_relevance_score: float
    competitive_advantage: str
    trend_alignment: List[str]
```

## 🔒 Authentication

All endpoints require proper API key configuration:
- `GOOGLE_API_KEY` - For Gemini API access
- `GOOGLE_SEARCH_API_KEY` - For market research
- `AWS_ACCESS_KEY_ID` - For S3 storage (optional)

## ⚡ Rate Limiting

- Ad generation: 3 concurrent requests max
- Export operations: 5 concurrent requests max
- Image size limit: 10MB per file
- Batch export limit: 50 ads per request

## 🚨 Error Handling

### Standard Error Response
```json
{
  "error_code": "VALIDATION_ERROR",
  "message": "Invalid request parameters",
  "details": {
    "field": "ad_count",
    "issue": "Must be between 1 and 10"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common Error Codes
- `VALIDATION_ERROR` - Invalid input data
- `JOB_NOT_FOUND` - Specified job doesn't exist
- `PROCESSING_FAILED` - Ad generation failed
- `EXPORT_FAILED` - Export operation failed
- `RATE_LIMIT_EXCEEDED` - Too many concurrent requests

## 📈 Performance

### Expected Response Times
- Job initialization: < 2 seconds
- Market analysis: 10-30 seconds
- Concept generation: 15-45 seconds
- Ad generation (per ad): 20-60 seconds
- Export (single): < 5 seconds
- Export (batch): 10-60 seconds

### Optimization Features
- Parallel processing for multiple ads
- Background job processing
- Progress tracking and real-time updates
- Efficient image processing and format conversion

## 🔍 Monitoring

### Health Checks
- `GET /health` - System health status
- `GET /metrics` - Performance metrics

### Logging
- Comprehensive request/response logging
- Error tracking and alerting
- Performance monitoring
- Usage analytics

## 📚 Related Documentation

- [Backend Development](../development/backend/)
- [Data Schemas](./schemas/)
- [Testing Guide](../development/testing/)
- [Deployment Guide](../deployment/)

---

*API Version: 1.0.0 | Last Updated: 2024-01-15*
