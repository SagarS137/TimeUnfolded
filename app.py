import streamlit as st
import requests
import base64
import io
from PIL import Image
import threading
import time
import subprocess
import sys

# Configure Streamlit page
st.set_page_config(
    page_title="Historical Comic Generator",
    page_icon="📚",
    layout="wide"
)

# Backend URL
BACKEND_URL = "http://localhost:8000"

def check_backend_health():
    """Check if the backend is running"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def generate_comic(historical_event: str):
    """Generate comic panels for a historical event"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/generate_event",
            json={"event": historical_event},
            timeout=60
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error generating comic: {response.text}")
            return None
    except requests.exceptions.Timeout:
        st.error("Request timed out. The AI is taking longer than expected to generate your comic.")
        return None
    except Exception as e:
        st.error(f"Error connecting to backend: {str(e)}")
        return None

def display_comic_panel(panel_data, panel_title):
    """Display a single comic panel"""
    with st.container():
        st.subheader(panel_title)
        
        # Display image
        if panel_data.get("image"):
            try:
                image_data = base64.b64decode(panel_data["image"])
                image = Image.open(io.BytesIO(image_data))
                st.image(image, use_column_width=True)
            except Exception as e:
                st.error(f"Error displaying image: {str(e)}")
        
        # Display caption
        if panel_data.get("caption"):
            st.write(f"**Caption:** {panel_data['caption']}")
        
        # Display narration with audio
        if panel_data.get("narration"):
            st.write(f"**Narration:** {panel_data['narration']}")
            
            # Audio player
            if panel_data.get("audio"):
                try:
                    audio_data = base64.b64decode(panel_data["audio"])
                    st.audio(audio_data, format="audio/mp3")
                except Exception as e:
                    st.warning(f"Audio playback not available: {str(e)}")

def main():
    st.title("📚 Historical Comic Generator")
    st.markdown("Transform any historical event into an illustrated 4-panel comic story with AI-generated images and narration!")
    
    # Check backend status
    if not check_backend_health():
        st.error("🔧 Backend service is starting up... Please wait a moment and refresh the page.")
        if st.button("Refresh"):
            st.rerun()
        return
    
    # Input section
    st.markdown("### Enter a Historical Event")
    historical_event = st.text_area(
        "Describe the historical event you'd like to see as a comic:",
        placeholder="Example: The Boston Tea Party of 1773",
        height=100
    )
    
    # Generate button
    if st.button("Generate Comic", type="primary", disabled=not historical_event.strip()):
        if historical_event.strip():
            with st.spinner("Generating your historical comic... This may take a few moments."):
                comic_data = generate_comic(historical_event.strip())
                
                if comic_data and comic_data.get("panels"):
                    st.success("Comic generated successfully!")
                    
                    # Display comic in 2x2 grid
                    st.markdown("### Your Historical Comic")
                    
                    # First row
                    col1, col2 = st.columns(2)
                    with col1:
                        display_comic_panel(comic_data["panels"][0], "Panel 1: Before")
                    with col2:
                        display_comic_panel(comic_data["panels"][1], "Panel 2: During")
                    
                    # Second row
                    col3, col4 = st.columns(2)
                    with col3:
                        display_comic_panel(comic_data["panels"][2], "Panel 3: Turning Point")
                    with col4:
                        display_comic_panel(comic_data["panels"][3], "Panel 4: Aftermath")
                    
                    # Success message
                    st.balloons()
                else:
                    st.error("Failed to generate comic. Please try again.")
    
    # Instructions
    with st.expander("How to use"):
        st.markdown("""
        1. **Enter a historical event** in the text area above
        2. **Click "Generate Comic"** to create your 4-panel comic
        3. **Wait for the AI** to generate images, captions, and narration
        4. **View your comic** in the 2x2 grid layout
        5. **Listen to narration** using the audio controls
        
        **Examples of historical events to try:**
        - The Boston Tea Party of 1773
        - The Wright Brothers' First Flight in 1903
        - The Fall of the Berlin Wall in 1989
        - The Moon Landing in 1969
        - The Signing of the Declaration of Independence
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("*Powered by AI - Gemini for images and text, ElevenLabs for voice synthesis*")

if __name__ == "__main__":
    main()
