import os
from typing import Dict, Any

class FalConfig:
    """Configuration for Fal platform deployment"""
    
    @staticmethod
    def get_fal_config() -> Dict[str, Any]:
        """Get Fal deployment configuration"""
        return {
            "name": "historical-comic-generator",
            "description": "AI-powered historical comic generator with Streamlit frontend and FastAPI backend",
            "version": "1.0.0",
            "runtime": {
                "python": "3.11",
                "requirements": [
                    "streamlit>=1.28.0",
                    "fastapi>=0.104.0",
                    "uvicorn[standard]>=0.24.0",
                    "google-genai>=0.3.0",
                    "elevenlabs>=0.2.26",
                    "httpx>=0.25.0",
                    "pillow>=10.0.0",
                    "pydantic>=2.5.0",
                    "python-multipart>=0.0.6"
                ]
            },
            "environment": {
                "GEMINI_API_KEY": "${GEMINI_API_KEY}",
                "ELEVENLABS_API_KEY": "${ELEVENLABS_API_KEY}"
            },
            "expose": {
                "port": 5000,
                "protocol": "http"
            },
            "startup": {
                "command": "python run.py"
            },
            "health_check": {
                "path": "/health",
                "interval": 30,
                "timeout": 10,
                "retries": 3
            },
            "resources": {
                "cpu": "2",
                "memory": "4Gi",
                "disk": "10Gi"
            }
        }
    
    @staticmethod
    def get_environment_variables() -> Dict[str, str]:
        """Get required environment variables with defaults"""
        return {
            "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", ""),
            "ELEVENLABS_API_KEY": os.getenv("ELEVENLABS_API_KEY", ""),
            "BACKEND_HOST": os.getenv("BACKEND_HOST", "localhost"),
            "BACKEND_PORT": os.getenv("BACKEND_PORT", "8000"),
            "FRONTEND_HOST": os.getenv("FRONTEND_HOST", "0.0.0.0"),
            "FRONTEND_PORT": os.getenv("FRONTEND_PORT", "5000")
        }
    
    @staticmethod
    def validate_environment() -> Dict[str, bool]:
        """Validate that required environment variables are set"""
        env_vars = FalConfig.get_environment_variables()
        validation = {}
        
        # Required variables
        required = ["GEMINI_API_KEY", "ELEVENLABS_API_KEY"]
        
        for var in required:
            validation[var] = bool(env_vars.get(var))
        
        return validation
