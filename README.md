# Enterprise AI Product Search & Recommendation Platform

This repository contains a production-grade backend for an AI-powered e-commerce search and recommendation platform. It leverages Django, PostgreSQL, ChromaDB, and SentenceTransformers to provide semantic search, hybrid search (RRF), and real-time personalized recommendations.

## Features
- **Product Catalog Management**: REST APIs for CRUD operations and bulk ingestion.
- **AI Embedding Pipeline**: Asynchronous ingestion pipeline that cleans text and generates 384-dimensional semantic embeddings.
- **Advanced Search Engine**:
  - **Keyword Search**: Typo tolerance and synonym support.
  - **Semantic Search**: Understands natural language intent using Vector Search.
  - **Hybrid Search**: Combines keyword precision and semantic recall using Reciprocal Rank Fusion (RRF).
  - **Natural Language Parsing**: Automatically extracts price constraints (e.g., "laptops under $1000").
- **Recommendation Engine**:
  - Content-based Similar Products (Vector KNN).
  - Collaborative Filtering (Frequently Viewed Together).
  - Personalized Vector Averaging for real-time recommendations.
- **Analytics Dashboard**: Tracks zero-result searches, latency, and user behavior to continuously improve algorithms.

## Technology Stack
- **Backend Framework**: Python 3.11, Django 5.x, Django REST Framework
- **Relational Database**: PostgreSQL (configured) / SQLite (development default)
- **Vector Database**: ChromaDB
- **Machine Learning**: `sentence-transformers` (`all-MiniLM-L6-v2`)

## Getting Started

### 1. Setup Virtual Environment
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Apply Migrations
```bash
python manage.py migrate
```

### 3. Generate Demonstration Data
This will generate 10,000 synthetic products (e.g., "Umbrella Waterproof Sneakers").
```bash
python manage.py generate_synthetic_data
```

### 4. Run the Embedding Pipeline
This will embed the 10,000 products into ChromaDB for Semantic Search.
```bash
python manage.py index_products
```

### 5. Start the Server
```bash
python manage.py runserver
```

## API Endpoints

### Search
- `GET /api/search/query/?q=comfortable+running+shoes&type=hybrid`
  - Types: `keyword`, `semantic`, `hybrid`

### Recommendations
- `GET /api/search/recommend/similar/?product_id=1`
- `GET /api/search/recommend/frequently_viewed/?product_id=1`
- `GET /api/search/recommend/personalized/?user_id=123`

### Catalog
- `GET /api/catalog/products/`
- `POST /api/catalog/products/bulk_upload/`
