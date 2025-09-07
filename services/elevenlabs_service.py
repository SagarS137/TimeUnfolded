import os
import logging
import base64
import httpx
from typing import Optional

logger = logging.getLogger(__name__)

class ElevenLabsService:
    """Service for text-to-speech using ElevenLabs API"""
    
    def __init__(self):
        self.api_key = os.getenv("ELEVENLABS_API_KEY")
        self.base_url = "https://api.elevenlabs.io/v1"
        self.available = bool(self.api_key)
        
        # Default voice ID (you can change this to any ElevenLabs voice)
        self.voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel voice
        
        if self.available:
            logger.info("ElevenLabs service initialized successfully")
        else:
            logger.warning("ELEVENLABS_API_KEY not found in environment variables")
    
    async def generate_speech(self, text: str) -> Optional[str]:
        """Generate speech from text and return as base64 encoded audio"""
        if not self.available or not text.strip():
            return None
        
        try:
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_key
            }
            
            data = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.5,
                    "style": 0.5,
                    "use_speaker_boost": True
                }
            }
            
            url = f"{self.base_url}/text-to-speech/{self.voice_id}"
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=data, headers=headers)
                
                if response.status_code == 200:
                    # Encode audio as base64
                    audio_base64 = base64.b64encode(response.content).decode('utf-8')
                    logger.info("Successfully generated speech audio")
                    return audio_base64
                else:
                    logger.error(f"ElevenLabs API error: {response.status_code} - {response.text}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error generating speech: {e}")
            return None
    
    def get_available_voices(self) -> list:
        """Get list of available voices (for future use)"""
        if not self.available:
            return []
        
        try:
            # This would be implemented if needed for voice selection
            return [{"id": self.voice_id, "name": "Rachel"}]
        except Exception as e:
            logger.error(f"Error getting voices: {e}")
            return []
