import asyncio
import base64
import io
import logging
from PIL import Image, ImageDraw, ImageFont
from typing import Optional

logger = logging.getLogger(__name__)

class ImageUtils:
    """Utility class for image processing and placeholder generation"""
    
    def __init__(self):
        self.placeholder_size = (512, 512)
        self.background_colors = {
            "before": "#E8F4FD",      # Light blue
            "during": "#FFF2CC",      # Light yellow
            "turning_point": "#FFE6CC", # Light orange
            "aftermath": "#E8F5E8"    # Light green
        }
        
    async def create_placeholder_image(self, panel_type: str) -> str:
        """Create a styled placeholder image for a comic panel"""
        try:
            # Create image
            img = Image.new('RGB', self.placeholder_size, 
                          color=self.background_colors.get(panel_type, "#F0F0F0"))
            draw = ImageDraw.Draw(img)
            
            # Panel type labels
            labels = {
                "before": "BEFORE\nThe Setup",
                "during": "DURING\nThe Action",
                "turning_point": "TURNING POINT\nThe Climax",
                "aftermath": "AFTERMATH\nThe Result"
            }
            
            # Draw border
            border_color = "#333333"
            border_width = 8
            draw.rectangle([border_width//2, border_width//2, 
                          self.placeholder_size[0] - border_width//2, 
                          self.placeholder_size[1] - border_width//2], 
                         outline=border_color, width=border_width)
            
            # Add comic-style elements
            self._add_comic_elements(draw, panel_type)
            
            # Add text
            label_text = labels.get(panel_type, "COMIC PANEL")
            self._add_centered_text(draw, label_text, self.placeholder_size)
            
            # Convert to base64
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            
            return base64.b64encode(buffer.getvalue()).decode('utf-8')
            
        except Exception as e:
            logger.error(f"Error creating placeholder image: {e}")
            return await self.create_simple_placeholder()
    
    async def create_simple_placeholder(self) -> str:
        """Create a basic placeholder image as fallback"""
        try:
            img = Image.new('RGB', (400, 400), color='#CCCCCC')
            draw = ImageDraw.Draw(img)
            
            # Simple border
            draw.rectangle([10, 10, 390, 390], outline='#666666', width=4)
            
            # Simple text
            self._add_centered_text(draw, "HISTORICAL\nCOMIC PANEL", (400, 400))
            
            # Convert to base64
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            
            return base64.b64encode(buffer.getvalue()).decode('utf-8')
            
        except Exception as e:
            logger.error(f"Error creating simple placeholder: {e}")
            # Return a minimal base64 encoded 1x1 pixel image as absolute fallback
            return "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg=="
    
    def _add_comic_elements(self, draw: ImageDraw.Draw, panel_type: str):
        """Add comic-style visual elements to the placeholder"""
        try:
            width, height = self.placeholder_size
            
            # Add some comic-style decoration based on panel type
            if panel_type == "before":
                # Add some peaceful elements - clouds
                self._draw_cloud(draw, 100, 100, 60)
                self._draw_cloud(draw, 350, 80, 50)
                
            elif panel_type == "during":
                # Add action lines
                for i in range(5):
                    y = 150 + i * 40
                    draw.line([(50, y), (200, y-10)], fill="#888888", width=3)
                    
            elif panel_type == "turning_point":
                # Add dramatic radiating lines
                center_x, center_y = width // 2, height // 2
                for angle in range(0, 360, 30):
                    import math
                    end_x = center_x + 100 * math.cos(math.radians(angle))
                    end_y = center_y + 100 * math.sin(math.radians(angle))
                    draw.line([(center_x, center_y), (end_x, end_y)], 
                             fill="#FFB366", width=2)
                    
            elif panel_type == "aftermath":
                # Add settling dust or peaceful elements
                for i in range(10):
                    x = 50 + i * 40
                    y = height - 100
                    draw.ellipse([x-5, y-5, x+5, y+5], fill="#666666")
                    
        except Exception as e:
            logger.error(f"Error adding comic elements: {e}")
    
    def _draw_cloud(self, draw: ImageDraw.Draw, x: int, y: int, size: int):
        """Draw a simple cloud shape"""
        try:
            # Simple cloud made of circles
            circles = [
                (x-size//2, y, size//2),
                (x+size//2, y, size//2),
                (x, y-size//3, size//2),
                (x-size//4, y+size//4, size//3),
                (x+size//4, y+size//4, size//3)
            ]
            
            for cx, cy, r in circles:
                draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill="#FFFFFF", outline="#DDDDDD")
                
        except Exception as e:
            logger.error(f"Error drawing cloud: {e}")
    
    def _add_centered_text(self, draw: ImageDraw.Draw, text: str, size: tuple):
        """Add centered text to the image"""
        try:
            # Try to use default font
            try:
                # Try to load a font (this might fail in some environments)
                font = ImageFont.load_default()
            except:
                font = None
            
            # Get text size
            if font:
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
            else:
                # Approximate text size
                lines = text.split('\n')
                text_width = max(len(line) for line in lines) * 8
                text_height = len(lines) * 12
            
            # Calculate position
            x = (size[0] - text_width) // 2
            y = (size[1] - text_height) // 2
            
            # Draw text with outline for better visibility
            outline_color = "#000000"
            text_color = "#333333"
            
            # Draw outline
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    if dx != 0 or dy != 0:
                        draw.text((x + dx, y + dy), text, font=font, 
                                fill=outline_color, anchor="la")
            
            # Draw main text
            draw.text((x, y), text, font=font, fill=text_color, anchor="la")
            
        except Exception as e:
            logger.error(f"Error adding text: {e}")
