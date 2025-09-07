import os
import asyncio
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pydantic import BaseModel

from services.comic_generator import ComicGenerator
from backend.models import ComicGenerationRequest, ComicResponse

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Historical Comic Generator API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize comic generator
comic_generator = ComicGenerator()

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Historical Comic Generator API is running"}

@app.post("/generate_event", response_model=ComicResponse)
async def generate_historical_event(request: ComicGenerationRequest):
    """Generate a 4-panel comic for a historical event"""
    try:
        logger.info(f"Generating comic for event: {request.event}")
        
        # Generate the comic
        comic_data = await comic_generator.generate_comic(request.event)
        
        if not comic_data:
            raise HTTPException(status_code=500, detail="Failed to generate comic")
        
        logger.info("Comic generated successfully")
        return ComicResponse(**comic_data)
        
    except Exception as e:
        logger.error(f"Error generating comic: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating comic: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Historical Comic Generator API",
        "endpoints": {
            "health": "/health",
            "generate_event": "/generate_event"
        }
    }

def run_server():
    """Run the FastAPI server"""
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        log_level="info",
        reload=False
    )

if __name__ == "__main__":
    run_server()
