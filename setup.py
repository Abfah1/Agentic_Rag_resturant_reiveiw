#!/usr/bin/env python3
"""
Setup script for the Agentic RAG Restaurant Recommendation System
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
        print("Installing required packages...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("Requirements installed successfully!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error installing requirements: {e}")
            return False

def create_env_file():
    """Create .env file if it doesn't exist"""
    if not os.path.exists(".env"):
        print("Creating .env file...")
        with open(".env", "w") as f:
            f.write("GOOGLE_API_KEY=your_gemini_api_key_here\n")
        print(".env file created! Please add your Google API key.")
        return True
    else:
        print(".env file already exists")
        return True

def main():
    """Main setup function"""
    print("Setting up Agentic RAG Restaurant Recommendation System")
    print("=" * 60)
    
    # Install requirements
    if not install_requirements():
        print("Setup failed during package installation")
        return False
    
    # Create .env file
    if not create_env_file():
        print("Setup failed during .env file creation")
        return False
    
    print("\nSetup completed successfully!")
    print("\nNext steps:")
    print("1. Get your Google API key from: https://makersuite.google.com/app/apikey")
    print("2. Add your API key to the .env file")
    print("3. Run the system with: streamlit run streamlit_app.py")
    print("4. Or run the command line version: python agentic_rag_system.py")
    
    return True

if __name__ == "__main__":
    main()
