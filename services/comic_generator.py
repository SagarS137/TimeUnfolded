import asyncio
import logging
from typing import Dict, List, Optional
from services.gemini_service import GeminiService
from services.elevenlabs_service import ElevenLabsService
from utils.image_utils import ImageUtils
from utils.audio_utils import AudioUtils

logger = logging.getLogger(__name__)

class ComicGenerator:
    """Main service for generating historical comic panels"""
    
    def __init__(self):
        self.gemini_service = GeminiService()
        self.elevenlabs_service = ElevenLabsService()
        self.image_utils = ImageUtils()
        self.audio_utils = AudioUtils()
        
        # Define the four panel types
        self.panel_types = ["before", "during", "turning_point", "aftermath"]
        
        logger.info("Comic generator initialized")
    
    async def generate_comic(self, historical_event: str) -> Optional[Dict]:
        """Generate a complete 4-panel comic for a historical event"""
        try:
            logger.info(f"Starting comic generation for: {historical_event}")
            
            # Generate all panels concurrently
            tasks = []
            for panel_type in self.panel_types:
                task = self._generate_panel(historical_event, panel_type)
                tasks.append(task)
            
            # Wait for all panels to complete
            panels = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Filter out any failed panels and convert exceptions to fallback panels
            valid_panels = []
            for i, panel in enumerate(panels):
                if isinstance(panel, Exception):
                    logger.error(f"Panel {i} failed: {panel}")
                    # Create fallback panel
                    fallback_panel = await self._create_fallback_panel(self.panel_types[i])
                    valid_panels.append(fallback_panel)
                elif panel:
                    valid_panels.append(panel)
                else:
                    # Create fallback panel if None
                    fallback_panel = await self._create_fallback_panel(self.panel_types[i])
                    valid_panels.append(fallback_panel)
            
            if len(valid_panels) == 4:
                logger.info("Successfully generated 4-panel comic")
                return {
                    "panels": valid_panels,
                    "event": historical_event,
                    "success": True
                }
            else:
                logger.error(f"Only generated {len(valid_panels)} panels out of 4")
                return None
                
        except Exception as e:
            logger.error(f"Error in generate_comic: {e}")
            return None
    
    async def _generate_panel(self, event: str, panel_type: str) -> Optional[Dict]:
        """Generate a single comic panel"""
        try:
            logger.info(f"Generating {panel_type} panel for {event}")
            
            # Generate text content first
            content = await self.gemini_service.generate_panel_content(event, panel_type)
            
            # Generate tasks for image and audio
            tasks = []
            
            # Image generation task
            if self.gemini_service.available:
                image_task = self.gemini_service.generate_panel_image(
                    event, panel_type, content.get("caption", "")
                )
                tasks.append(("image", image_task))
            
            # Audio generation task
            if self.elevenlabs_service.available and content.get("narration"):
                audio_task = self.elevenlabs_service.generate_speech(content["narration"])
                tasks.append(("audio", audio_task))
            
            # Execute image and audio generation concurrently
            results = {}
            if tasks:
                task_results = await asyncio.gather(
                    *[task[1] for task in tasks], 
                    return_exceptions=True
                )
                
                for i, (task_type, _) in enumerate(tasks):
                    result = task_results[i]
                    if isinstance(result, Exception):
                        logger.error(f"Error generating {task_type} for {panel_type}: {result}")
                        results[task_type] = None
                    else:
                        results[task_type] = result
            
            # Create panel data
            panel_data = {
                "caption": content.get("caption", ""),
                "narration": content.get("narration", ""),
                "image": results.get("image"),
                "audio": results.get("audio")
            }
            
            # Generate fallback image if no image was generated
            if not panel_data["image"]:
                fallback_image = await self._generate_fallback_image(panel_type)
                panel_data["image"] = fallback_image
            
            logger.info(f"Successfully generated {panel_type} panel")
            return panel_data
            
        except Exception as e:
            logger.error(f"Error generating {panel_type} panel: {e}")
            return None
    
    async def _generate_fallback_image(self, panel_type: str) -> str:
        """Generate a placeholder image when AI image generation fails"""
        try:
            return await self.image_utils.create_placeholder_image(panel_type)
        except Exception as e:
            logger.error(f"Error creating fallback image: {e}")
            return await self.image_utils.create_simple_placeholder()
    
    async def _create_fallback_panel(self, panel_type: str) -> Dict:
        """Create a complete fallback panel when generation fails"""
        logger.info(f"Creating fallback panel for {panel_type}")
        
        fallback_content = {
            "before": {
                "caption": "Historical Context",
                "narration": "Every significant historical event has important background conditions and circumstances that set the stage for what was to come."
            },
            "during": {
                "caption": "The Event Unfolds",
                "narration": "As the historical event takes place, key participants make decisions and take actions that shape the outcome."
            },
            "turning_point": {
                "caption": "Critical Moment",
                "narration": "This represents the pivotal moment of the historical event, where the course of history takes a decisive turn."
            },
            "aftermath": {
                "caption": "Historical Impact",
                "narration": "The consequences and lasting effects of this historical event continue to influence society and culture."
            }
        }
        
        content = fallback_content.get(panel_type, fallback_content["during"])
        
        return {
            "caption": content["caption"],
            "narration": content["narration"],
            "image": await self._generate_fallback_image(panel_type),
            "audio": None  # No audio for fallback panels
        }
