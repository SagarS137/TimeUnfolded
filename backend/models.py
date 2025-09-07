from pydantic import BaseModel
from typing import List, Optional

class ComicGenerationRequest(BaseModel):
    """Request model for comic generation"""
    event: str

class ComicPanel(BaseModel):
    """Model for a single comic panel"""
    image: Optional[str] = None  # Base64 encoded image
    caption: Optional[str] = None
    narration: Optional[str] = None
    audio: Optional[str] = None  # Base64 encoded audio

class ComicResponse(BaseModel):
    """Response model for generated comic"""
    panels: List[ComicPanel]
    event: str
    success: bool = True
    message: Optional[str] = None
