import os
import logging
import tempfile
import base64
from typing import Optional, Dict, Any
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

class GeminiService:
    """Service for interacting with Gemini AI models"""
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.client = None
        self.available = False
        
        if self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
                self.available = True
                logger.info("Gemini service initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini client: {e}")
        else:
            logger.warning("GEMINI_API_KEY not found in environment variables")
    
    async def generate_panel_content(self, event: str, panel_type: str) -> Dict[str, str]:
        """Generate content for a specific comic panel"""
        if not self.available or not self.client:
            return self._get_fallback_content(panel_type)
        
        try:
            # Create specific prompts for each panel type
            prompts = {
                "before": f"Create a comic panel caption and detailed narration for the 'BEFORE' phase of {event}. Focus on the conditions, tensions, or circumstances that led to this event.",
                "during": f"Create a comic panel caption and detailed narration for the 'DURING' phase of {event}. Focus on the key actions, main participants, and pivotal moments of the event.",
                "turning_point": f"Create a comic panel caption and detailed narration for the 'TURNING POINT' of {event}. Focus on the critical moment that changed everything or the climax of the event.",
                "aftermath": f"Create a comic panel caption and detailed narration for the 'AFTERMATH' of {event}. Focus on the immediate consequences, results, and impact of the event."
            }
            
            system_prompt = """You are a historian and comic book writer. Generate content for a historical comic panel.
            
            Provide your response in this exact format:
            CAPTION: [A brief, engaging caption for the comic panel - maximum 15 words]
            NARRATION: [A detailed, dramatic narration explaining this phase of the historical event - 2-3 sentences that would work well as voice-over narration]
            
            Make the content historically accurate, engaging, and appropriate for a general audience."""
            
            user_prompt = prompts.get(panel_type, prompts["during"])
            
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    types.Content(role="user", parts=[types.Part(text=user_prompt)])
                ],
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.7,
                    max_output_tokens=200
                )
            )
            
            if response.text:
                return self._parse_content_response(response.text)
            else:
                logger.error("Empty response from Gemini")
                return self._get_fallback_content(panel_type)
                
        except Exception as e:
            logger.error(f"Error generating panel content: {e}")
            return self._get_fallback_content(panel_type)
    
    async def generate_panel_image(self, event: str, panel_type: str, description: str) -> Optional[str]:
        """Generate an image for a comic panel"""
        if not self.available or not self.client:
            return None
        
        try:
            # Create image generation prompt
            image_prompt = f"Create a comic book style illustration for {panel_type} phase of {event}. {description}. Style: detailed comic book art, dramatic lighting, historical accuracy, vibrant colors."
            
            response = self.client.models.generate_content(
                model="gemini-2.0-flash-preview-image-generation",
                contents=image_prompt,
                config=types.GenerateContentConfig(
                    response_modalities=['TEXT', 'IMAGE']
                )
            )
            
            if response.candidates:
                content = response.candidates[0].content
                if content and content.parts:
                    for part in content.parts:
                        if part.inline_data and part.inline_data.data:
                            # Convert to base64
                            image_base64 = base64.b64encode(part.inline_data.data).decode('utf-8')
                            logger.info(f"Generated image for {panel_type} panel")
                            return image_base64
            
            logger.warning(f"No image generated for {panel_type}")
            return None
            
        except Exception as e:
            logger.error(f"Error generating image for {panel_type}: {e}")
            return None
    
    def _parse_content_response(self, response_text: str) -> Dict[str, str]:
        """Parse the structured response from Gemini"""
        content = {"caption": "", "narration": ""}
        
        try:
            lines = response_text.strip().split('\n')
            for line in lines:
                if line.startswith("CAPTION:"):
                    content["caption"] = line.replace("CAPTION:", "").strip()
                elif line.startswith("NARRATION:"):
                    content["narration"] = line.replace("NARRATION:", "").strip()
            
            # Fallback parsing if format is different
            if not content["caption"] and not content["narration"]:
                # Try to split by periods or other markers
                sentences = response_text.split('.')
                if len(sentences) >= 2:
                    content["caption"] = sentences[0].strip() + "."
                    content["narration"] = '. '.join(sentences[1:]).strip()
                else:
                    content["narration"] = response_text.strip()
                    
        except Exception as e:
            logger.error(f"Error parsing content response: {e}")
            content["narration"] = response_text.strip()
        
        return content
    
    def _get_fallback_content(self, panel_type: str) -> Dict[str, str]:
        """Get fallback content when API is unavailable"""
        fallback_content = {
            "before": {
                "caption": "Setting the Stage",
                "narration": "Historical events don't happen in isolation. Complex social, political, and economic factors create the conditions that lead to significant moments in history."
            },
            "during": {
                "caption": "The Event Unfolds",
                "narration": "As the situation develops, key players make crucial decisions that will shape the outcome and impact of this historical moment."
            },
            "turning_point": {
                "caption": "The Critical Moment",
                "narration": "This is the pivotal moment where everything changes. The actions taken here will determine the course of history and create lasting consequences."
            },
            "aftermath": {
                "caption": "Lasting Impact",
                "narration": "The effects of this historical event ripple through time, influencing society, politics, and culture for generations to come."
            }
        }
        
        return fallback_content.get(panel_type, fallback_content["during"])
