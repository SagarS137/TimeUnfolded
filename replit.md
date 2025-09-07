# Overview

Historical Comic Generator is an AI-powered web application that transforms historical events into engaging 4-panel comic strips. Users input a historical event, and the system generates illustrated comic panels showing the Before, During, Turning Point, and Aftermath phases of the event. The application combines Google's Gemini AI for content generation and image creation with ElevenLabs for text-to-speech narration, all wrapped in an intuitive Streamlit interface.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit web application serving as the primary user interface
- **Deployment**: Single-port deployment strategy where Streamlit runs on port 5000 as the main exposed service
- **Communication**: HTTP requests to FastAPI backend running on localhost:8000
- **UI Components**: Panel-based display system for comic visualization with integrated audio playback

## Backend Architecture
- **Framework**: FastAPI for REST API endpoints
- **Threading Model**: Backend runs in a separate thread launched by the main run.py entry point
- **API Structure**: 
  - `/health` - Health check endpoint
  - `/generate_event` - Main comic generation endpoint accepting historical event descriptions
- **Response Format**: Structured JSON with comic panels containing base64-encoded images and audio
- **Error Handling**: Graceful fallbacks when AI services are unavailable

## AI Service Integration
- **Content Generation**: Google Gemini 2.5 Flash for generating panel captions, narrations, and placeholder images
- **Text-to-Speech**: ElevenLabs API for converting narrations to audio
- **Fallback Strategy**: System continues to function with placeholder content when API keys are missing or services fail

## Data Processing Pipeline
- **Comic Generation**: Asynchronous 4-panel generation (Before, During, Turning Point, Aftermath)
- **Image Handling**: Base64 encoding/decoding for image transport and display
- **Audio Processing**: Base64-encoded MP3 audio with validation and duration estimation
- **Content Validation**: Input sanitization and output validation for all generated content

## Configuration Management
- **Environment Variables**: API keys stored as environment variables (GEMINI_API_KEY, ELEVENLABS_API_KEY)
- **Deployment Config**: Fal platform deployment configuration with resource specifications
- **Service Discovery**: Health checking and backend availability detection

# External Dependencies

## AI Services
- **Google Gemini API**: Primary AI service for content generation and image creation
- **ElevenLabs API**: Text-to-speech service for narration audio generation

## Core Technologies
- **Streamlit**: Frontend web framework for rapid prototyping and deployment
- **FastAPI**: High-performance backend API framework with automatic OpenAPI documentation
- **Uvicorn**: ASGI server for running the FastAPI application

## Image Processing
- **PIL (Pillow)**: Image manipulation and placeholder generation
- **Base64 encoding**: Image transport mechanism between services

## HTTP Client
- **httpx**: Async HTTP client for external API communications
- **requests**: Synchronous HTTP client for frontend-backend communication

## Data Validation
- **Pydantic**: Data validation and serialization for API models and responses

## Deployment Platform
- **Fal Platform**: Configured for cloud deployment with specific resource allocation (2 CPU, 4Gi memory, 10Gi disk)