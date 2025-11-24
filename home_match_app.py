#!/usr/bin/env python3
"""
HomeMatch Application
A personalized real estate listing matching system using LLMs and vector databases.
This is the main entry point for running the application.
"""

import os
import sys

# Ensure the parent directory is in the path so we can import the app module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app.main import main
except ImportError as e:
    print(f"Error importing HomeMatch application: {e}")
    print("Make sure you have installed all required dependencies.")
    print("Run: pip install -r requirements.txt")
    sys.exit(1)

if __name__ == "__main__":
    # Run the main application
    main()
