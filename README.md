# SHL Assessment Recommender

An AI-powered conversational agent that helps recruiters and hiring managers discover suitable SHL assessments through natural conversation.

## Features

- **Conversational Interface**: Natural language interaction for discovering assessments
- **Smart Recommendations**: AI-powered suggestions based on role requirements
- **Clarification Questions**: Asks relevant follow-up questions for vague queries
- **Refinement Support**: Update recommendations based on feedback
- **Assessment Comparison**: Compare different SHL assessments
- **Safety Guardrails**: Refuses off-topic or unsafe requests
- **Stateless API**: No server-side session storage required

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **Anthropic Claude**: LLM for natural language understanding
- **LangChain**: Framework for LLM applications
- **FAISS**: Vector similarity search
- **Sentence Transformers**: Text embeddings
- **BeautifulSoup**: Web scraping for catalog data

### Frontend
- **React + Vite**: Modern React development
- **Tailwind CSS**: Utility-first CSS framework
- **Lucide React**: Beautiful icon library
- **Axios**: HTTP client

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py              # Configuration settings
│   │   ├── main.py                # FastAPI application
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── schemas.py         # Pydantic models
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   └── chat.py            # API routes
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── llm_service.py     # Anthropic LLM service
│   │   │   └── chat_service.py    # Chat logic
│   │   ├── rag/
│   │   │   ├── __init__.py
│   │   │   └── vector_store.py    # Vector database
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── helpers.py         # Utility functions
│   ├── data/
│   │   ├── catalog/
│   │   │   └── shl_catalog.json   # SHL assessment catalog
│   │   └── vector_db/             # FAISS index
│   ├── scripts/
│   │   └── scrape_catalog.py      # Catalog scraper
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatMessage.jsx
│   │   │   ├── ChatHeader.jsx
│   │   │   ├── ChatInput.jsx
│   │   │   └── WelcomeMessage.jsx
│   │   ├── pages/
│   │   │   └── ChatPage.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.11+
- Node.js 20+
- Anthropic API key

### Backend Setup

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY
   ```

5. **Create the SHL catalog:**
   ```bash
   python scripts/scrape_catalog.py
   ```

6. **Start the backend server:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend Setup

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env if needed (default is http://localhost:8000)
   ```

4. **Start the development server:**
   ```bash
   npm run dev
   ```

5. **Open your browser:**
   Navigate to `http://localhost:5173`

### Docker Setup

1. **Set up environment variables:**
   ```bash
   cp backend/.env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY
   ```

2. **Build and run with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

3. **Access the application:**
   - Frontend: `http://localhost:5173`
   - Backend API: `http://localhost:8000`

## API Documentation

### Health Check

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "ok"
}
```

### Chat Endpoint

**Endpoint:** `POST /api/chat`

**Request:**
```json
{
  "message": "I need to hire a Java developer",
  "conversation_id": "optional-uuid",
  "history": [
    {
      "role": "user",
      "content": "Previous message"
    },
    {
      "role": "assistant",
      "content": "Previous response"
    }
  ]
}
```

**Response:**
```json
{
  "message": "Based on your requirement for a Java developer, I recommend the following assessments...",
  "recommendations": [
    {
      "name": "Verify Coding",
      "url": "https://www.shl.com/solutions/products/product-catalog/view/verify-coding/",
      "test_type": "Technical Assessment",
      "description": "Evaluates technical skills across multiple programming languages",
      "relevance_score": 0.85
    }
  ],
  "conversation_id": "uuid",
  "intent": "recommendation_request"
}
```

## Usage Examples

### Example 1: Hiring a Developer

**User:** "I need to hire a Java developer"

**Agent:** "I'd be happy to help you find assessments for a Java developer position. To provide the most relevant recommendations, could you tell me:

1. What seniority level are you hiring for? (entry, mid, senior, lead)
2. Do you need to assess both technical skills and behavioral traits?
3. Are there any specific Java frameworks or technologies you'd like to focus on?"

### Example 2: Getting Recommendations

**User:** "Senior Java developer, need both technical and personality assessments"

**Agent:** "Based on your requirements for a senior Java developer, I recommend the following assessments:

1. **Verify Coding** - Technical Assessment
   Evaluates technical skills across multiple programming languages including Java

2. **OPQ32** - Personality Assessment
   Measures 32 personality traits critical to workplace performance

[View all recommendations on SHL website]"

### Example 3: Refinement

**User:** "Add more personality tests"

**Agent:** "I've updated the recommendations to include additional personality assessments:

1. **OPQ32** - Personality Assessment
2. **MQ** - Motivation Questionnaire
3. **Workplace Personality Inventory** - Behavioral Assessment

These will help you assess both the technical capabilities and behavioral fit for your senior Java developer role."

## Configuration

### Backend Configuration (.env)

```bash
# Anthropic API
ANTHROPIC_API_KEY=your_key_here

# API Settings
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:5173

# RAG Settings
TOP_K_RESULTS=5
SIMILARITY_THRESHOLD=0.3
```

### Frontend Configuration (.env)

```bash
VITE_API_URL=http://localhost:8000
```

## Development

### Running Tests

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

### Building for Production

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Frontend
cd frontend
npm run build
npm run preview
```

## Deployment

### Render Deployment

1. **Backend:**
   - Create a new web service on Render
   - Connect your GitHub repository
   - Set build command: `pip install -r requirements.txt`
   - Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Add environment variables from `.env.example`

2. **Frontend:**
   - Create a new static site on Render
   - Connect your GitHub repository
   - Set build command: `npm run build`
   - Set publish directory: `dist`
   - Add `VITE_API_URL` environment variable

### Railway Deployment

Similar to Render, use Railway's dashboard to deploy both services.

## Troubleshooting

### Common Issues

1. **CORS Errors:**
   - Ensure `CORS_ORIGINS` in `.env` includes your frontend URL
   - Check that the backend is running on the expected port

2. **API Key Errors:**
   - Verify your `ANTHROPIC_API_KEY` is set correctly
   - Check that the API key has sufficient credits

3. **Vector Database Errors:**
   - Run the catalog scraper first: `python scripts/scrape_catalog.py`
   - Ensure the `data/vector_db` directory exists

4. **Frontend Build Errors:**
   - Clear node_modules: `rm -rf node_modules && npm install`
   - Check Node.js version (requires 20+)

## License

This project is for demonstration purposes.

## Support

For issues or questions, please open an issue on the GitHub repository.
