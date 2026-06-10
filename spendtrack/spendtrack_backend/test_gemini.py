#!/usr/bin/env python3
"""
Test script to verify Gemini API key is working correctly.
Run this script to test your Gemini configuration before using the app.
"""

import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_gemini_api():
    """Test if Gemini API key is valid and working."""
    
    api_key = os.getenv("GEMINI_API_KEY")
    
    print("=" * 60)
    print("GEMINI API KEY TEST")
    print("=" * 60)
    
    # Check if key exists
    if not api_key or api_key == "your-gemini-api-key-here":
        print("❌ ERROR: Gemini API key is not set!")
        print("\nTo fix this:")
        print("1. Go to: https://makersuite.google.com/app/apikey")
        print("2. Sign in with your Google account")
        print("3. Click 'Create API Key'")
        print("4. Copy the key")
        print("5. Open spendtrack_backend/.env")
        print("6. Replace 'your-gemini-api-key-here' with your actual key")
        print("7. Restart the backend server")
        return False
    
    print(f"✓ API Key found: {api_key[:10]}...{api_key[-4:]}")
    print("\nTesting Gemini API connection...")
    
    try:
        # Configure Gemini
        genai.configure(api_key=api_key)
        # Use Gemini 2.5 Flash - latest stable model
        model = genai.GenerativeModel('models/gemini-2.5-flash')
        
        # Test with a simple prompt
        print("Sending test prompt to Gemini...")
        response = model.generate_content("Say 'Hello! Gemini is working correctly.' in one sentence.")
        
        print("\n✅ SUCCESS! Gemini API is working!")
        print(f"\nGemini Response: {response.text}")
        print("\n" + "=" * 60)
        print("Your Gemini integration is ready to use!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: Failed to connect to Gemini API")
        print(f"\nError details: {str(e)}")
        print("\nPossible issues:")
        print("1. Invalid API key - check your key at https://makersuite.google.com/app/apikey")
        print("2. API key not activated - wait a few minutes after creating")
        print("3. Network connectivity issues")
        print("4. Gemini API service unavailable")
        return False


if __name__ == "__main__":
    test_gemini_api()
