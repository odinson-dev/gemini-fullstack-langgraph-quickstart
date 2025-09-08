# Instagram Ad Generation Integration - Documentation

## 📋 Project Overview

This documentation covers the Instagram Ad Generation Integration into the existing Gemini Fullstack LangGraph Quickstart application.

## 📁 Documentation Structure

### 📖 Core Documents
- **[Product Requirements Document (PRD)](../PRD.md)** - Business requirements and user stories
- **[Low Level Design (LLD)](../LLD.md)** - Technical architecture and implementation details
- **[Task List](../task-list.md)** - Development roadmap and progress tracking

### 🛠️ Development Documentation
- **[Backend Development](./development/backend/)** - Backend implementation details
- **[Frontend Development](./development/frontend/)** - Frontend component documentation
- **[Testing](./development/testing/)** - Testing strategies and guidelines

### 🔌 API Documentation
- **[API Endpoints](./api/endpoints/)** - REST API specifications
- **[Data Schemas](./api/schemas/)** - Request/response models

### 🚀 Deployment
- **[Deployment Guide](./deployment/)** - Production deployment instructions

### 📚 User Guides
- **[User Manual](./user-guides/)** - End-user documentation

## 🏗️ Architecture Overview

```
Frontend (React/TypeScript)
    ↓
Backend (FastAPI/Python)
    ↓
LangGraph Agent (Workflow Orchestration)
    ↓
External Services (Gemini API, Search API, etc.)
```

## 🔧 Quick Start

1. **Setup Environment**
   ```bash
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate

   # Install dependencies
   pip install -e ./backend
   cd frontend && npm install
   ```

2. **Run Development Server**
   ```bash
   # Backend
   cd backend && uvicorn src.agent.app:app --reload

   # Frontend (separate terminal)
   cd frontend && npm run dev
   ```

## 📞 Support

For questions or issues related to the Instagram Ad Generation Integration, please refer to:
- [Task List](../task-list.md) for current status
- [LLD](../LLD.md) for technical details
- [PRD](../PRD.md) for requirements

---

*Last updated: $(date)*
