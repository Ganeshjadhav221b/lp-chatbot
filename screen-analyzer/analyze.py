#!/usr/bin/env python3
"""
Quick Image Analyzer
Analyze screenshot or image file - no prompts needed.
"""

import base64
import io
import json
import os
import sys
from datetime import datetime

import boto3
import pyautogui
from PIL import Image

# Terminal colors
GREEN_COLOR = "\033[92m"
YELLOW_COLOR = "\033[93m"
RED_COLOR = "\033[91m"
RESET_COLOR = "\033[0m"

# AWS Configuration
AWS_REGION = "ap-south-1"
MODEL_ID = "apac.anthropic.claude-sonnet-4-20250514-v1:0"


def capture_screenshot():
    """Capture screenshot."""
    print(f"{YELLOW_COLOR}📸 Capturing screenshot...{RESET_COLOR}")
    return pyautogui.screenshot()


def load_image_from_file(file_path):
    """Load image from file."""
    if not os.path.exists(file_path):
        print(f"{RED_COLOR}❌ File not found: {file_path}{RESET_COLOR}")
        return None
    print(f"{YELLOW_COLOR}📂 Loading image from {file_path}...{RESET_COLOR}")
    return Image.open(file_path)


def image_to_base64(image):
    """Convert image to base64."""
    buffered = io.BytesIO()
    if image.mode in ('RGBA', 'LA', 'P'):
        image = image.convert('RGB')
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode('utf-8')


def analyze_with_ai(image_base64):
    """Analyze image with Claude."""
    print(f"{YELLOW_COLOR}🤖 Analyzing with AI...{RESET_COLOR}")
    
    bedrock = boto3.client(
        service_name='bedrock-runtime',
        region_name=AWS_REGION
    )
    
    request_body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 2000,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": image_base64
                        }
                    },
                    {
                        "type": "text",
                        "text": "Analyze this screenshot and provide a clear summary of what's on the screen. Include: 1) Main application/window, 2) Key content visible, 3) Any notable UI elements or data."
                    }
                ]
            }
        ]
    }
    
    response = bedrock.invoke_model(
        modelId=MODEL_ID,
        body=json.dumps(request_body)
    )
    
    response_body = json.loads(response['body'].read())
    return response_body['content'][0]['text']


def main():
    """Main function."""
    print(f"\n{GREEN_COLOR}Image Analyzer{RESET_COLOR}\n")
    
    try:
        # Check for command-line argument (file path)
        if len(sys.argv) > 1:
            file_path = sys.argv[1]
            image = load_image_from_file(file_path)
            if not image:
                sys.exit(1)
        else:
            # Capture screenshot
            image = capture_screenshot()
        
        # Convert
        image_base64 = image_to_base64(image)
        
        # Analyze
        result = analyze_with_ai(image_base64)
        
        # Display
        print(f"\n{GREEN_COLOR}✅ Summary:{RESET_COLOR}\n")
        print(result)
        print()
        
    except Exception as e:
        print(f"\n{RED_COLOR}❌ Error: {e}{RESET_COLOR}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

