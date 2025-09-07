#!/usr/bin/env python3
"""
Main entry point for the Historical Comic Generator application.
Runs both FastAPI backend and Streamlit frontend concurrently.
"""

import os
import sys
import time
import logging
import threading
import subprocess
from typing import Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_backend():
    """Run the FastAPI backend server"""
    try:
        logger.info("Starting FastAPI backend server...")
        from backend.main import run_server
        run_server()
    except Exception as e:
        logger.error(f"Error running backend: {e}")
        sys.exit(1)

def run_frontend():
    """Run the Streamlit frontend server"""
    try:
        logger.info("Starting Streamlit frontend server...")
        # Wait a moment for backend to start
        time.sleep(3)
        
        cmd = [
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port", "5000",
            "--server.address", "0.0.0.0",
            "--server.headless", "true"
        ]
        
        subprocess.run(cmd)
        
    except Exception as e:
        logger.error(f"Error running frontend: {e}")
        sys.exit(1)

def check_environment():
    """Check if required environment variables are set"""
    from fal_config import FalConfig
    
    validation = FalConfig.validate_environment()
    
    logger.info("Environment validation:")
    for var, is_valid in validation.items():
        status = "✓" if is_valid else "✗ (will use fallback)"
        logger.info(f"  {var}: {status}")
    
    return validation

def main():
    """Main entry point"""
    logger.info("=" * 50)
    logger.info("Historical Comic Generator Starting...")
    logger.info("=" * 50)
    
    # Check environment
    env_validation = check_environment()
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # Give backend time to start
    logger.info("Waiting for backend to initialize...")
    time.sleep(5)
    
    # Start frontend (this will block)
    logger.info("Starting frontend...")
    run_frontend()

if __name__ == "__main__":
    main()
