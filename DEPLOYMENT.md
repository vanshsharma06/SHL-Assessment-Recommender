# Deployment Guide

This guide covers deploying the SHL Assessment Recommender to various platforms.

## Prerequisites

- Anthropic API key
- Git repository with the project code
- Basic knowledge of the deployment platform

## Environment Variables

The following environment variables need to be configured:

```bash
# Required
ANTHROPIC_API_KEY=your_key_here

# Optional (with defaults)
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:5173
TOP_K_RESULTS=5
SIMILARITY_THRESHOLD=0.3
EMBEDDING_MODEL=all-MiniLM-L6-v2
EMBEDDING_DEVICE=cpu
```

## Render Deployment

### Backend Deployment

1. **Create a new Web Service:**
   - Go to [Render Dashboard](https://dashboard.render.com/)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

2. **Configure Build Settings:**
   ```
   Build Command: pip install -r requirements.txt
   Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```

3. **Add Environment Variables:**
   - Add all required environment variables from the list above
   - Set `ANTHROPIC_API_KEY` to your actual API key

4. **Deploy:**
   - Click "Create Web Service"
   - Wait for the build to complete

5. **Post-Deployment Setup:**
   - Access the service URL (e.g., `https://shl-backend.onrender.com`)
   - Run the catalog scraper via Render shell or locally:
     ```bash
     python scripts/scrape_catalog.py
     ```
   - Upload the generated `data/catalog/shl_catalog.json` to Render

### Frontend Deployment

1. **Create a new Static Site:**
   - Go to [Render Dashboard](https://dashboard.render.com/)
   - Click "New +" → "Static Site"
   - Connect your GitHub repository

2. **Configure Build Settings:**
   ```
   Build Command: npm run build
   Publish Directory: dist
   ```

3. **Add Environment Variables:**
   ```
   VITE_API_URL=https://shl-backend.onrender.com
   ```

4. **Deploy:**
   - Click "Create Static Site"
   - Wait for the build to complete

## Railway Deployment

### Backend Deployment

1. **Create a new Project:**
   - Go to [Railway Dashboard](https://railway.app/)
   - Click "New Project" → "Deploy from GitHub repo"

2. **Configure Service:**
   - Select your repository
   - Railway will auto-detect Python
   - Set the following in `railway.json` or via UI:
     ```json
     {
       "build": {
         "builder": "NIXPACKS"
       },
       "deploy": {
         "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT"
       }
     }
     ```

3. **Add Environment Variables:**
   - Go to the "Variables" tab
   - Add all required environment variables

4. **Deploy:**
   - Click "Deploy"
   - Wait for deployment to complete

### Frontend Deployment

1. **Add a new Service to the Project:**
   - Click "New Service" → Select the same repository
   - Set root directory to `frontend`

2. **Configure Build Settings:**
   ```json
   {
     "build": {
       "builder": "NIXPACKS"
     },
     "deploy": {
       "startCommand": "npm run build",
       "healthcheckPath": "/"
     }
   }
   ```

3. **Add Environment Variables:**
   ```
   VITE_API_URL=https://your-backend-url.railway.app
   ```

4. **Deploy:**
   - Click "Deploy"

## Docker Deployment

### Local Docker Compose

1. **Set up environment:**
   ```bash
   cp backend/.env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY
   ```

2. **Build and run:**
   ```bash
   docker-compose up --build
   ```

3. **Access the application:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000

### Production Docker Deployment

1. **Build images:**
   ```bash
   docker build -t shl-backend ./backend
   docker build -t shl-frontend ./frontend
   ```

2. **Push to registry:**
   ```bash
   docker tag shl-backend your-registry/shl-backend:latest
   docker tag shl-frontend your-registry/shl-frontend:latest
   docker push your-registry/shl-backend:latest
   docker push your-registry/shl-frontend:latest
   ```

3. **Deploy with Docker Compose:**
   ```yaml
   version: '3.8'
   services:
     backend:
       image: your-registry/shl-backend:latest
       ports:
         - "8000:8000"
       env_file:
         - .env
       volumes:
         - ./data:/app/data

     frontend:
       image: your-registry/shl-frontend:latest
       ports:
         - "80:80"
       depends_on:
         - backend
   ```

## AWS Deployment

### Using AWS App Runner

1. **Backend:**
   - Create a new App Runner service
   - Source: GitHub repository
   - Build settings:
     ```
     Build command: pip install -r requirements.txt
     Start command: uvicorn app.main:app --host 0.0.0.0 --port 8080
     ```
   - Add environment variables

2. **Frontend:**
   - Create a new App Runner service
   - Source: GitHub repository
   - Build settings:
     ```
     Build command: npm run build
     Start command: npm install -g serve && serve -s dist -l 8080
     ```
   - Add `VITE_API_URL` environment variable

### Using AWS ECS

1. **Push images to ECR:**
   ```bash
   aws ecr create-repository --repository-name shl-backend
   aws ecr create-repository --repository-name shl-frontend
   docker build -t shl-backend ./backend
   docker build -t shl-frontend ./frontend
   docker tag shl-backend:latest <account-id>.dkr.ecr.<region>.amazonaws.com/shl-backend:latest
   docker tag shl-frontend:latest <account-id>.dkr.ecr.<region>.amazonaws.com/shl-frontend:latest
   docker push <account-id>.dkr.ecr.<region>.amazonaws.com/shl-backend:latest
   docker push <account-id>.dkr.ecr.<region>.amazonaws.com/shl-frontend:latest
   ```

2. **Create ECS task definitions and services**

## Monitoring and Logging

### Health Checks

The backend provides a health check endpoint:
```bash
curl https://your-backend-url/health
```

Expected response:
```json
{
  "status": "ok"
}
```

### Logs

- **Render:** View logs in the Render Dashboard
- **Railway:** View logs in the Railway Dashboard
- **Docker:** View logs with `docker-compose logs -f`

## Troubleshooting

### Common Issues

1. **CORS Errors:**
   - Ensure `CORS_ORIGINS` includes your frontend URL
   - Check that the backend is accessible from the frontend

2. **API Key Errors:**
   - Verify `ANTHROPIC_API_KEY` is set correctly
   - Check that the API key has sufficient credits

3. **Vector Database Errors:**
   - Ensure the catalog file exists at `data/catalog/shl_catalog.json`
   - Run the scraper if the file is missing

4. **Build Failures:**
   - Check that all dependencies are in `requirements.txt`
   - Verify Python version compatibility (3.11+)

## Security Considerations

1. **API Keys:**
   - Never commit API keys to version control
   - Use environment variables for sensitive data
   - Rotate API keys regularly

2. **CORS:**
   - Only allow trusted origins in `CORS_ORIGINS`
   - Use HTTPS in production

3. **Rate Limiting:**
   - Consider implementing rate limiting for the API
   - Monitor API usage to prevent abuse

## Scaling

### Horizontal Scaling

- Use a load balancer (AWS ALB, Render Load Balancer)
- Deploy multiple instances of the backend
- Share the vector database via a shared volume or S3

### Vertical Scaling

- Increase CPU/memory allocation in your deployment settings
- Consider using GPU for embedding generation if needed

## Backup and Recovery

### Data Backup

- Regularly backup the `data/catalog/shl_catalog.json` file
- Store backups in a secure location (S3, etc.)

### Disaster Recovery

- Have a plan to quickly redeploy from backup
- Document the recovery process
- Test recovery procedures regularly
