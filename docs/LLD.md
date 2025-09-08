# Low Level Design (LLD)
## Instagram Ad Generation Integration

### 1. System Architecture

#### 1.1 High-Level Architecture
```
┌─────────────────┐    ┌─────────────────────┐    ┌─────────────────┐
│   React Frontend│    │  FastAPI Backend    │    │   LangGraph      │
│   (UI Layer)    │◄──►│  (API Layer)       │◄──►│   Agent         │
│                 │    │                     │    │   (Workflow)    │
└─────────────────┘    └─────────────────────┘    └─────────────────┘
         │                       │                        │
         │                       │                        │
    ┌────▼───────────────────────▼────────────────────────▼─────┐
    │                External Services                           │
    │  ┌─────────────────────────────────────────────────────┐  │
    │  │  • Google Gemini API (Text/Image Generation)        │  │
    │  │  • Google Search API (Market Research)              │  │
    │  │  • S3 Storage (Asset Storage)                       │  │
    │  │  • Web Scraping (Brand Analysis)                    │  │
    │  └─────────────────────────────────────────────────────┘  │
    └─────────────────────────────────────────────────────────────┘
```

#### 1.2 Component Architecture
```
Frontend Components:
├── InputForm (Enhanced)
├── ActivityTimeline (Enhanced)
├── ChatMessagesView (Enhanced)
├── AdGallery (New)
├── MarketInsightsPanel (New)
└── ExportControls (New)

Backend Components:
├── AdGenerationService (New)
├── MarketAnalysisService (New)
├── CompetitiveIntelligenceService (New)
├── ImageProcessingService (New)
├── QualityValidationService (New)
└── StorageService (Enhanced)

LangGraph Nodes:
├── market_analysis_node
├── competitive_intelligence_node
├── trend_research_node
├── concept_generation_node
├── ad_generation_node
└── quality_validation_node
```

### 2. Component Design

#### 2.1 Frontend Components

##### 2.1.1 Enhanced InputForm Component
```typescript
interface InputFormProps {
  onSubmit: (data: AdGenerationRequest) => void;
  isLoading: boolean;
  onCancel: () => void;
}

interface AdGenerationRequest {
  productImages: File[];
  logoUrl?: string;
  websiteUrl?: string;
  adCount: number;
  brandGuidelines?: string;
  targetAudience?: string;
  marketFocus?: 'local' | 'national' | 'global';
}
```

**Key Features:**
- Drag & drop file upload for product images
- URL input for logo/website
- Slider for ad count (1-10)
- Text area for brand guidelines
- Market focus selector

##### 2.1.2 AdGallery Component
```typescript
interface AdGalleryProps {
  ads: GeneratedAd[];
  onSelect: (adId: string) => void;
  onExport: (adIds: string[], format: ExportFormat) => void;
  loadingStates: Record<string, boolean>;
}

interface GeneratedAd {
  id: string;
  conceptId: string;
  imageUrl: string;
  concept: AdConcept;
  marketInsights: MarketInsights;
  qualityScore: number;
  status: 'generating' | 'completed' | 'failed';
}
```

**Key Features:**
- Grid layout for ad display
- Individual ad selection
- Batch export functionality
- Real-time status updates
- Quality score display

##### 2.1.3 MarketInsightsPanel Component
```typescript
interface MarketInsightsPanelProps {
  insights: MarketInsights;
  competitorData: CompetitorData[];
  trendAnalysis: TrendAnalysis;
  isLoading: boolean;
}

interface MarketInsights {
  productAnalysis: ProductAnalysis;
  brandAnalysis: BrandAnalysis;
  marketTrends: TrendData[];
  competitivePositioning: CompetitivePositioning;
}
```

**Key Features:**
- Expandable sections for different insights
- Visual charts for market data
- Competitor comparison matrix
- Trend timeline visualization

#### 2.2 Backend Components

##### 2.2.1 AdGenerationService
```python
class AdGenerationService:
    def __init__(self, model_manager: ModelManager):
        self.model_manager = model_manager
        self.market_analyzer = MarketAnalysisService()
        self.competitor_service = CompetitiveIntelligenceService()
        self.image_processor = ImageProcessingService()
        self.quality_validator = QualityValidationService()

    async def generate_ads(self, request: AdGenerationRequest) -> AdGenerationResponse:
        # Main orchestration method
        pass

    async def _analyze_market_context(self, request: AdGenerationRequest) -> MarketContext:
        # Integrated market and competitor analysis
        pass

    async def _generate_concepts(self, market_context: MarketContext) -> List[AdConcept]:
        # Concept generation with market insights
        pass
```

##### 2.2.2 MarketAnalysisService
```python
class MarketAnalysisService:
    def __init__(self):
        self.gemini_client = None  # Initialize with config

    async def analyze_product(self, product_images: List[bytes]) -> ProductAnalysis:
        # AI-powered product analysis
        pass

    async def analyze_brand(self, website_url: str, logo_data: Optional[bytes]) -> BrandAnalysis:
        # Brand personality and positioning analysis
        pass

    async def analyze_market_trends(self, product_category: str) -> TrendAnalysis:
        # Current market trend analysis
        pass
```

##### 2.2.3 CompetitiveIntelligenceService
```python
class CompetitiveIntelligenceService:
    def __init__(self):
        self.search_client = None  # Google Search API client

    async def identify_competitors(self, brand_name: str, product_category: str) -> List[Competitor]:
        # Web research for competitor identification
        pass

    async def analyze_competitor_strategy(self, competitor: Competitor) -> CompetitorAnalysis:
        # Detailed competitor strategy analysis
        pass

    async def generate_competitive_positioning(self, brand_analysis: BrandAnalysis,
                                             competitors: List[CompetitorAnalysis]) -> CompetitivePositioning:
        # Competitive positioning insights
        pass
```

### 3. Data Models

#### 3.1 Core Data Structures

##### 3.1.1 AdGenerationRequest
```python
@dataclass
class AdGenerationRequest:
    product_images: List[bytes]
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    ad_count: int = 3
    brand_guidelines: Optional[str] = None
    target_audience: Optional[str] = None
    market_focus: str = "national"
    aspect_ratio: str = "1:1"
```

##### 3.1.2 MarketContext
```python
@dataclass
class MarketContext:
    product_analysis: ProductAnalysis
    brand_analysis: BrandAnalysis
    competitor_analysis: List[CompetitorAnalysis]
    trend_analysis: TrendAnalysis
    competitive_positioning: CompetitivePositioning
    market_segmentation: MarketSegmentation
```

##### 3.1.3 AdConcept
```python
@dataclass
class AdConcept:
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

##### 3.1.4 GeneratedAd
```python
@dataclass
class GeneratedAd:
    id: str
    concept_id: str
    image_url: str
    raw_base64: str
    concept: AdConcept
    market_insights: MarketInsights
    quality_score: float
    generation_timestamp: datetime
    aspect_ratio: str
    status: str
```

#### 3.2 Analysis Data Structures

##### 3.2.1 ProductAnalysis
```python
@dataclass
class ProductAnalysis:
    product_name: str
    category: str
    key_features: List[str]
    target_audience: str
    price_positioning: str
    unique_selling_points: List[str]
    visual_characteristics: Dict[str, Any]
    market_opportunity: str
```

##### 3.2.2 CompetitorAnalysis
```python
@dataclass
class CompetitorAnalysis:
    competitor_name: str
    website_url: str
    market_share: float
    strengths: List[str]
    weaknesses: List[str]
    ad_strategies: List[str]
    brand_positioning: str
    target_audience: str
```

##### 3.2.3 TrendAnalysis
```python
@dataclass
class TrendAnalysis:
    current_trends: List[TrendData]
    emerging_trends: List[TrendData]
    seasonal_factors: List[str]
    platform_specific_trends: Dict[str, List[str]]
    consumer_behavior_shifts: List[str]
```

### 4. LangGraph Workflow Design

#### 4.1 Node Specifications

##### 4.1.1 market_analysis_node
```python
async def market_analysis_node(state: OverallState, config: RunnableConfig) -> MarketAnalysisState:
    """
    Integrated market analysis node that performs:
    1. Product image analysis using Gemini Vision
    2. Brand analysis via website scraping
    3. Initial market trend identification
    """
    service = AdGenerationService()

    # Extract input data from state
    request = state.get("ad_generation_request")

    # Perform integrated analysis
    market_context = await service._analyze_market_context(request)

    return {
        "market_context": market_context,
        "analysis_timestamp": datetime.now(),
        "analysis_status": "completed"
    }
```

##### 4.1.2 competitive_intelligence_node
```python
async def competitive_intelligence_node(state: MarketAnalysisState, config: RunnableConfig) -> CompetitiveIntelligenceState:
    """
    Dedicated competitive intelligence gathering node that:
    1. Identifies key competitors
    2. Analyzes competitor strategies
    3. Generates competitive positioning insights
    """
    service = CompetitiveIntelligenceService()
    market_context = state.get("market_context")

    # Gather competitive intelligence
    competitor_analysis = await service.analyze_competitors(
        brand_name=market_context.brand_analysis.brand_name,
        product_category=market_context.product_analysis.category
    )

    return {
        "competitor_analysis": competitor_analysis,
        "competitive_positioning": service.generate_competitive_positioning(
            market_context.brand_analysis, competitor_analysis
        )
    }
```

##### 4.1.3 concept_generation_node
```python
async def concept_generation_node(state: CompetitiveIntelligenceState, config: RunnableConfig) -> ConceptGenerationState:
    """
    AI-powered concept generation node that:
    1. Generates ad concepts using market insights
    2. Incorporates competitive positioning
    3. Aligns with current trends
    """
    service = AdGenerationService()

    # Generate concepts with integrated insights
    concepts = await service._generate_concepts_with_market_intelligence(
        market_context=state.get("market_context"),
        competitor_analysis=state.get("competitor_analysis"),
        competitive_positioning=state.get("competitive_positioning")
    )

    return {
        "ad_concepts": concepts,
        "concept_generation_timestamp": datetime.now(),
        "concept_count": len(concepts)
    }
```

##### 4.1.4 ad_generation_node
```python
async def ad_generation_node(state: ConceptGenerationState, config: RunnableConfig) -> AdGenerationState:
    """
    Parallel ad generation node that:
    1. Generates images for each concept
    2. Applies market-driven creative decisions
    3. Ensures brand consistency with competitive context
    """
    service = AdGenerationService()

    # Parallel ad generation
    generated_ads = await service._generate_ads_parallel(
        concepts=state.get("ad_concepts"),
        market_context=state.get("market_context")
    )

    return {
        "generated_ads": generated_ads,
        "ad_generation_timestamp": datetime.now(),
        "successful_generations": len([ad for ad in generated_ads if ad.status == "completed"])
    }
```

##### 4.1.5 quality_validation_node
```python
async def quality_validation_node(state: AdGenerationState, config: RunnableConfig) -> QualityValidationState:
    """
    Comprehensive quality validation node that:
    1. Validates brand compliance with competitive positioning
    2. Checks market relevance
    3. Ensures technical quality
    4. Provides improvement recommendations
    """
    service = QualityValidationService()

    # Comprehensive validation
    validation_results = await service.validate_ads_comprehensive(
        ads=state.get("generated_ads"),
        market_context=state.get("market_context"),
        competitor_analysis=state.get("competitor_analysis")
    )

    return {
        "validation_results": validation_results,
        "quality_scores": [result.score for result in validation_results],
        "validation_timestamp": datetime.now()
    }
```

#### 4.2 State Management

##### 4.2.1 Enhanced OverallState
```python
class OverallState(TypedDict):
    # Existing fields from original graph
    messages: Annotated[list, add_messages]
    search_query: Annotated[list, operator.add]
    web_research_result: Annotated[list, operator.add]
    sources_gathered: Annotated[list, operator.add]

    # New ad generation fields
    ad_generation_request: AdGenerationRequest
    market_context: MarketContext
    competitor_analysis: List[CompetitorAnalysis]
    competitive_positioning: CompetitivePositioning
    ad_concepts: List[AdConcept]
    generated_ads: List[GeneratedAd]
    validation_results: List[ValidationResult]

    # Metadata
    generation_timestamp: datetime
    analysis_status: str
    concept_count: int
    successful_generations: int
```

### 5. API Specifications

#### 5.1 Backend API Endpoints

##### 5.1.1 POST /api/generate-ads
```python
@app.post("/api/generate-ads")
async def generate_ads(request: AdGenerationRequest) -> AdGenerationResponse:
    """
    Main endpoint for ad generation with integrated market analysis

    Request Body:
    {
        "product_images": ["base64_encoded_image_1", "base64_encoded_image_2"],
        "logo_url": "https://example.com/logo.png",
        "website_url": "https://example.com",
        "ad_count": 3,
        "brand_guidelines": "Use blue and white colors...",
        "target_audience": "young professionals",
        "market_focus": "national"
    }

    Response:
    {
        "job_id": "ad_gen_12345",
        "status": "processing",
        "estimated_completion": "2024-01-15T10:30:00Z",
        "market_insights": {
            "product_analysis": {...},
            "competitor_analysis": {...},
            "trend_analysis": {...}
        }
    }
    """
```

##### 5.1.2 GET /api/ad-generation/{job_id}/status
```python
@app.get("/api/ad-generation/{job_id}/status")
async def get_generation_status(job_id: str) -> GenerationStatus:
    """
    Get real-time status of ad generation job

    Response:
    {
        "job_id": "ad_gen_12345",
        "status": "completed",
        "progress": 100,
        "current_step": "quality_validation",
        "generated_ads": [
            {
                "id": "ad_001",
                "image_url": "https://s3.amazonaws.com/...",
                "concept": {...},
                "quality_score": 0.92
            }
        ],
        "market_insights": {...}
    }
    """
```

##### 5.1.3 POST /api/ads/{ad_id}/export
```python
@app.post("/api/ads/{ad_id}/export")
async def export_ad(ad_id: str, format: ExportFormat) -> ExportResponse:
    """
    Export generated ad in specified format

    Request Body:
    {
        "format": "instagram_story",  # or "instagram_post", "png", "jpg"
        "include_metadata": true
    }

    Response:
    {
        "export_url": "https://s3.amazonaws.com/...",
        "format": "instagram_story",
        "metadata": {...}
    }
    """
```

#### 5.2 Frontend API Integration

##### 5.2.1 Ad Generation Hook
```typescript
interface UseAdGenerationReturn {
  generateAds: (request: AdGenerationRequest) => Promise<void>;
  status: GenerationStatus;
  ads: GeneratedAd[];
  marketInsights: MarketInsights;
  isLoading: boolean;
  error: string | null;
}

export const useAdGeneration = (apiUrl: string): UseAdGenerationReturn => {
  // Implementation with streaming updates
};
```

### 6. Database Design (Optional)

#### 6.1 Ad Generation Jobs Table
```sql
CREATE TABLE ad_generation_jobs (
    job_id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255),
    status ENUM('pending', 'processing', 'completed', 'failed'),
    request_data JSON,
    market_context JSON,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    completed_at TIMESTAMP
);
```

#### 6.2 Generated Ads Table
```sql
CREATE TABLE generated_ads (
    ad_id VARCHAR(255) PRIMARY KEY,
    job_id VARCHAR(255),
    concept_id VARCHAR(255),
    image_url VARCHAR(500),
    concept_data JSON,
    market_insights JSON,
    quality_score DECIMAL(3,2),
    status ENUM('generating', 'completed', 'failed'),
    created_at TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES ad_generation_jobs(job_id)
);
```

#### 6.3 Market Insights Cache
```sql
CREATE TABLE market_insights_cache (
    cache_key VARCHAR(255) PRIMARY KEY,
    brand_name VARCHAR(255),
    product_category VARCHAR(255),
    insights_data JSON,
    competitor_data JSON,
    trend_data JSON,
    created_at TIMESTAMP,
    expires_at TIMESTAMP
);
```

### 7. Error Handling & Validation

#### 7.1 Error Types
```python
class AdGenerationError(Exception):
    """Base exception for ad generation errors"""
    def __init__(self, message: str, error_code: str, details: Dict[str, Any] = None):
        self.message = message
        self.error_code = error_code
        self.details = details or {}

class MarketAnalysisError(AdGenerationError):
    """Errors during market analysis phase"""
    pass

class ImageGenerationError(AdGenerationError):
    """Errors during image generation"""
    pass

class ValidationError(AdGenerationError):
    """Quality validation failures"""
    pass
```

#### 7.2 Error Recovery Strategies
```python
class ErrorRecoveryManager:
    def __init__(self):
        self.max_retries = 3
        self.fallback_strategies = {
            "image_generation": self._fallback_image_generation,
            "market_analysis": self._fallback_market_analysis,
            "concept_generation": self._fallback_concept_generation
        }

    async def handle_error(self, error: AdGenerationError, context: Dict) -> Dict:
        """Main error handling orchestration"""
        strategy = self.fallback_strategies.get(error.error_code)
        if strategy:
            return await strategy(error, context)
        return {"fallback_result": None, "error_message": str(error)}
```

### 8. Security Considerations

#### 8.1 Input Validation
- File type validation for image uploads
- URL validation for website/logo URLs
- Size limits for uploaded files (max 10MB)
- Content moderation for user inputs

#### 8.2 API Security
- Rate limiting for ad generation requests
- API key rotation for external services
- Input sanitization for all user data
- Secure storage of generated assets

#### 8.3 Data Privacy
- No permanent storage of user-uploaded images
- Secure deletion of temporary files
- Compliance with data retention policies
- User data anonymization

### 9. Performance Requirements

#### 9.1 Response Times
- Market analysis: < 30 seconds
- Concept generation: < 45 seconds
- Individual ad generation: < 20 seconds
- Quality validation: < 15 seconds
- Total end-to-end: < 3 minutes

#### 9.2 Scalability
- Support for 100+ concurrent ad generation requests
- Horizontal scaling capability
- Efficient memory usage for image processing
- Caching strategy for market insights

#### 9.3 Resource Optimization
- Image compression for storage efficiency
- Lazy loading for large datasets
- Connection pooling for external APIs
- Background processing for heavy operations

### 10. Implementation Plan

#### 10.1 Phase 1: Foundation (2 weeks)
1. **Week 1**: Set up new LangGraph nodes and basic services
   - Implement `market_analysis_node`
   - Create `AdGenerationService` skeleton
   - Set up basic error handling

2. **Week 2**: Frontend integration and basic UI
   - Enhance `InputForm` component
   - Add basic ad gallery component
   - Implement API endpoints

#### 10.2 Phase 2: Core Features (3 weeks)
1. **Week 3-4**: Market analysis implementation
   - Complete `MarketAnalysisService`
   - Implement `CompetitiveIntelligenceService`
   - Add trend analysis capabilities

2. **Week 5**: Concept and ad generation
   - Implement concept generation with market insights
   - Add parallel ad generation
   - Integrate image processing

#### 10.3 Phase 3: Quality & UX (2 weeks)
1. **Week 6**: Quality validation and export
   - Implement comprehensive quality validation
   - Add export functionality
   - Enhance error handling

2. **Week 7**: UI/UX enhancements
   - Complete `MarketInsightsPanel`
   - Add progress visualization
   - Implement real-time updates

#### 10.4 Phase 4: Testing & Optimization (1 week)
1. **Week 8**: Testing and optimization
   - Comprehensive testing
   - Performance optimization
   - User acceptance testing

#### 10.5 Phase 5: Launch & Monitoring (1 week)
1. **Week 9**: Production deployment
   - Production setup
   - Monitoring implementation
   - Initial user feedback collection

### 11. Testing Strategy

#### 11.1 Unit Tests
- Test each service method individually
- Mock external API calls
- Test error handling scenarios
- Validate data transformations

#### 11.2 Integration Tests
- Test LangGraph workflow end-to-end
- Test API endpoint integrations
- Test frontend-backend communication
- Test streaming functionality

#### 11.3 Performance Tests
- Load testing for concurrent requests
- Memory usage testing for image processing
- API response time testing
- Caching efficiency testing

#### 11.4 User Acceptance Tests
- Test complete user workflows
- Validate UI/UX requirements
- Test export functionality
- Validate quality of generated ads

### 12. Monitoring & Analytics

#### 12.1 Application Metrics
- Ad generation success rate
- Average generation time per phase
- Error rates by component
- User engagement metrics

#### 12.2 Business Metrics
- User satisfaction scores
- Ad quality ratings
- Export success rates
- Feature usage analytics

#### 12.3 Infrastructure Metrics
- API response times
- Resource utilization
- Error rates and patterns
- Performance bottlenecks

### 13. Deployment Considerations

#### 13.1 Environment Setup
- Production environment configuration
- API key management
- Database setup (if needed)
- CDN setup for asset delivery

#### 13.2 Scaling Strategy
- Horizontal scaling configuration
- Load balancer setup
- Database optimization
- Caching layer implementation

#### 13.3 Backup & Recovery
- Data backup procedures
- Disaster recovery plan
- Rollback procedures
- Business continuity planning

---

## Conclusion

This Low Level Design provides detailed technical specifications for implementing the Instagram ad generation integration. The design maintains the existing LangGraph architecture while adding comprehensive market analysis and competitive intelligence capabilities throughout the entire workflow.

Key implementation considerations:
- **Integrated Analysis**: Market research and competitive analysis are woven into every step
- **Parallel Processing**: Multiple ads generated simultaneously for efficiency
- **Streaming Updates**: Real-time progress updates for better user experience
- **Quality Assurance**: Multi-layered validation with market-driven insights
- **Scalability**: Designed for concurrent usage and horizontal scaling

The implementation follows established patterns from the existing codebase while introducing new capabilities for AI-powered market intelligence and creative generation.
