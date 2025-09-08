# 🚀 Gemini Fullstack Ad Generation Platform

An advanced AI-powered platform for generating high-quality Instagram advertisements with comprehensive market analysis, competitive intelligence, and automated image processing. Built with React frontend and LangGraph-powered backend using Google's Gemini models.

<img src="./app.png" title="Gemini Fullstack Ad Generation Platform" alt="Gemini Fullstack Ad Generation Platform" width="90%">

## ✨ **Key Features**

### 🎨 **Advanced Ad Generation**
- 🤖 **AI-Powered Concept Creation**: Generate compelling ad concepts using Gemini AI
- 📸 **Multi-Image Processing**: Support for product images and website URL extraction
- 🎯 **Target Audience Analysis**: Automated audience segmentation and demographic insights
- 📱 **Instagram Optimization**: Platform-specific ad formats and optimization
- 🔄 **Batch Processing**: Generate multiple ads simultaneously with progress tracking

### 📊 **Market Intelligence**
- 🏢 **Competitive Analysis**: Comprehensive competitor research and positioning
- 📈 **Trend Analysis**: Current market trends and emerging opportunities
- 🎯 **Brand Analysis**: Website and logo analysis for brand personality insights
- 🌍 **Market Segmentation**: Automated market segmentation and opportunity identification
- 📊 **SWOT Analysis**: Strategic analysis for competitive positioning

### 🔧 **Technical Excellence**
- ⚡ **High-Performance**: Optimized image processing and parallel ad generation
- 🛡️ **Quality Validation**: Automated quality checks and brand compliance
- 📡 **Real-time Streaming**: Live progress updates and status monitoring
- 🐳 **Docker Ready**: Complete containerization for easy deployment
- 📱 **Responsive Design**: Modern React UI with mobile-first approach

### 📋 **API Endpoints**
- `POST /generate-ads` - Generate ads with comprehensive market analysis
- `POST /generate-ads-fast` - Quick ad generation for simple use cases
- `GET /ad-generation/{job_id}/status` - Monitor generation progress
- `GET /ad-generation/{job_id}/stream` - Real-time progress streaming
- `POST /ads/{ad_id}/export` - Export ads in multiple formats
- `POST /ads/export` - Batch export functionality

## 🏗️ **Architecture**

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   React UI      │────│   FastAPI        │────│   Gemini AI     │
│   Frontend      │    │   Backend        │    │   Models        │
│                 │    │                  │    │                 │
│ • Ad Gallery    │    │ • Ad Generation  │    │ • Image Analysis│
│ • Market Panel  │    │ • Market Analysis│    │ • Text Analysis │
│ • Progress UI   │    │ • Quality Check  │    │ • Concept Gen   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────────┐
                    │   LangGraph Agent   │
                    │                     │
                    │ • Workflow Orchestration
                    │ • Parallel Processing
                    │ • Error Handling
                    │ • State Management
                    └─────────────────────┘
```

## 🚀 **Getting Started**

### Prerequisites
- Node.js 18+ and npm
- Python 3.11+
- Google Gemini API Key
- Docker (optional, for containerized deployment)

### Quick Setup

**1. Clone and Install:**
```bash
# Clone the repository
git clone https://github.com/odinson-dev/gemini-fullstack-langgraph-quickstart.git
cd gemini-fullstack-langgraph-quickstart

# Install backend dependencies
cd backend
pip install -e .

# Install frontend dependencies
cd ../frontend
npm install
```

**2. Configure Environment:**
```bash
# Backend configuration
cd ../backend
cp .env.example .env
# Edit .env and add: GOOGLE_API_KEY="your_gemini_api_key"
```

**3. Start Development:**
```bash
# From project root
make dev
```

**4. Access Application:**
- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:2024`
- LangGraph UI: `http://localhost:2024` (auto-opens)

## 📖 **Usage Examples**

### Generate Ads with Market Analysis
```bash
curl -X POST "http://localhost:2024/generate-ads" \
  -H "Content-Type: application/json" \
  -d '{
    "website_url": "https://example.com",
    "ad_count": 3,
    "target_audience": "young professionals",
    "market_focus": "premium"
  }'
```

### Quick Ad Generation
```bash
curl -X POST "http://localhost:2024/generate-ads-fast" \
  -H "Content-Type: application/json" \
  -d '{
    "website_url": "https://example.com",
    "brand_guidelines": "Modern, clean design",
    "target_audience": "tech-savvy consumers"
  }'
```

### Monitor Generation Progress
```bash
curl "http://localhost:2024/ad-generation/job_123/status"
```

## 🎯 **Core Components**

### Backend Services
- **AdGenerationService**: Main orchestration for ad creation
- **MarketAnalysisService**: Brand and product analysis
- **CompetitiveIntelligenceService**: Competitor research
- **ImageProcessingService**: Image optimization and processing
- **QualityValidationService**: Ad quality assessment

### Frontend Components
- **AdGallery**: Display generated ads with metadata
- **MarketInsightsPanel**: Real-time market analysis display
- **InputForm**: User-friendly ad generation interface
- **ActivityTimeline**: Progress tracking and status updates

### AI Workflows
- **Concept Generation**: AI-powered ad concept creation
- **Market Research**: Automated industry and trend analysis
- **Competitor Analysis**: SWOT and positioning insights
- **Quality Assessment**: Brand compliance and performance prediction

## 🐳 **Deployment**

### Docker Deployment
```bash
# Build and run
docker build -t gemini-ad-platform .
docker run -p 8123:8123 \
  -e GOOGLE_API_KEY="your_key" \
  -e LANGSMITH_API_KEY="your_key" \
  gemini-ad-platform
```

### Production Setup
   ```bash
# Using docker-compose
GOOGLE_API_KEY="your_key" \
LANGSMITH_API_KEY="your_key" \
docker-compose up -d
```

## 📚 **API Documentation**

### Core Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/generate-ads` | POST | Full ad generation with market analysis |
| `/generate-ads-fast` | POST | Quick ad generation |
| `/ad-generation/{job_id}/status` | GET | Check generation status |
| `/ad-generation/{job_id}/stream` | GET | Real-time progress streaming |
| `/ads/{ad_id}/export` | POST | Export individual ads |
| `/ads/export` | POST | Batch export ads |

### Request/Response Examples

**Ad Generation Request:**
```json
{
  "product_images": ["base64_image_data"],
  "website_url": "https://brand.com",
  "ad_count": 3,
  "target_audience": "millennials",
  "market_focus": "premium",
  "aspect_ratio": "1:1"
}
```

**Response:**
```json
{
  "job_id": "ad_gen_20241208_143022",
  "status": "completed",
  "generated_ads": [...],
  "market_insights": {...},
  "concepts": [...]
}
```

## 🔧 **Configuration**

### Environment Variables
   ```bash
# Required
GOOGLE_API_KEY="your_gemini_api_key"

# Optional
LANGSMITH_API_KEY="your_langsmith_key"
REDIS_URL="redis://localhost:6379"
DATABASE_URL="postgresql://user:pass@localhost/db"
```

### Customization Options
- **Ad Count**: 1-10 ads per generation
- **Aspect Ratios**: 1:1, 4:3, 3:4, 16:9, 9:16
- **Quality Thresholds**: Configurable quality scoring
- **Export Formats**: PNG, JPG, Instagram-specific formats

## 🎨 **Features in Detail**

### AI-Powered Ad Generation
- **Concept Creation**: Generates 3 unique ad concepts per request
- **Visual Approach**: Platform-optimized designs
- **CTA Optimization**: Compelling call-to-action suggestions
- **Brand Alignment**: Maintains brand consistency

### Market Intelligence
- **Trend Analysis**: Current and emerging market trends
- **Competitor Mapping**: Detailed competitor analysis
- **SWOT Analysis**: Strategic positioning insights
- **Audience Segmentation**: Targeted market segments

### Image Processing
- **Auto-optimization**: Instagram-ready image processing
- **Logo Integration**: Smart logo placement and scaling
- **Quality Enhancement**: Automated quality improvements
- **Format Conversion**: Multiple export formats

## 🤝 **Contributing**

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 **License**

Licensed under the Apache License 2.0. See [LICENSE](LICENSE) for details.

## 🙏 **Acknowledgements**

- Built with [LangGraph](https://github.com/langchain-ai/langgraph)
- Powered by [Google Gemini](https://ai.google.dev/models/gemini)
- Frontend built with [React](https://reactjs.org/) and [Vite](https://vitejs.dev/)
- UI components from [Shadcn UI](https://ui.shadcn.com/)

---

**🚀 Ready to create stunning Instagram ads with AI-powered market intelligence?** 
