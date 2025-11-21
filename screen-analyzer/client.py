#!/usr/bin/env python3
"""
Screen Analyzer
Captures screenshots or analyzes uploaded images using AI vision.
"""

import base64
import io
import json
import os
import sys
from datetime import datetime
from typing import Optional

import boto3
import pyautogui
from PIL import Image

# Terminal colors
BLUE_COLOR = "\033[94m"
GREEN_COLOR = "\033[92m"
YELLOW_COLOR = "\033[93m"
RED_COLOR = "\033[91m"
WHITE_COLOR = "\033[97m"
RESET_COLOR = "\033[0m"

# AWS Configuration
AWS_REGION = "ap-south-1"
MODEL_ID = "apac.anthropic.claude-sonnet-4-20250514-v1:0"


class ScreenAnalyzer:
    """Captures and analyzes screenshots or images using AI vision."""
    
    def __init__(self, region: str = AWS_REGION, model_id: str = MODEL_ID):
        """Initialize the screen analyzer."""
        self.region = region
        self.model_id = model_id
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=region
        )
    
    def capture_screenshot(self) -> Optional[Image.Image]:
        """
        Capture a screenshot of the entire screen.
        
        Returns:
            PIL Image object or None if failed
        """
        try:
            print(f"{YELLOW_COLOR}📸 Capturing screenshot...{RESET_COLOR}")
            screenshot = pyautogui.screenshot()
            return screenshot
        except Exception as e:
            print(f"{RED_COLOR}❌ Failed to capture screenshot: {e}{RESET_COLOR}")
            return None
    
    def load_image_from_file(self, file_path: str) -> Optional[Image.Image]:
        """
        Load an image from a file.
        
        Args:
            file_path: Path to the image file
            
        Returns:
            PIL Image object or None if failed
        """
        try:
            if not os.path.exists(file_path):
                print(f"{RED_COLOR}❌ File not found: {file_path}{RESET_COLOR}")
                return None
            
            print(f"{YELLOW_COLOR}📂 Loading image from {file_path}...{RESET_COLOR}")
            image = Image.open(file_path)
            return image
        except Exception as e:
            print(f"{RED_COLOR}❌ Failed to load image: {e}{RESET_COLOR}")
            return None
    
    def image_to_base64(self, image: Image.Image) -> str:
        """
        Convert PIL Image to base64 string.
        
        Args:
            image: PIL Image object
            
        Returns:
            Base64 encoded string
        """
        buffered = io.BytesIO()
        # Convert to RGB if necessary (removes alpha channel)
        if image.mode in ('RGBA', 'LA', 'P'):
            image = image.convert('RGB')
        image.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode('utf-8')
    
    def analyze_image(self, image: Image.Image, prompt: str = "Summarize what's on this screen.") -> Optional[str]:
        """
        Analyze an image using Claude vision model.
        
        Args:
            image: PIL Image object
            prompt: Analysis prompt
            
        Returns:
            Analysis result as string or None if failed
        """
        try:
            print(f"{YELLOW_COLOR}🤖 Analyzing with AI...{RESET_COLOR}")
            
            # Convert image to base64
            image_base64 = self.image_to_base64(image)
            
            # Prepare the request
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
                                "text": prompt
                            }
                        ]
                    }
                ]
            }
            
            # Call Bedrock
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            
            # Extract text from response
            if 'content' in response_body and len(response_body['content']) > 0:
                return response_body['content'][0]['text']
            else:
                return None
                
        except Exception as e:
            print(f"{RED_COLOR}❌ Failed to analyze image: {e}{RESET_COLOR}")
            import traceback
            traceback.print_exc()
            return None
    
    def analyze_screen(self, prompt: str = "Summarize what's on this screen.") -> Optional[str]:
        """
        Capture screenshot and analyze in one step.
        
        Args:
            prompt: Analysis prompt
            
        Returns:
            Analysis result or None
        """
        # Capture screenshot
        screenshot = self.capture_screenshot()
        if not screenshot:
            return None
        
        # Analyze
        result = self.analyze_image(screenshot, prompt)
        return result


def main():
    """Main entry point."""
    
    print(f"{BLUE_COLOR}{'='*60}")
    print("Image Analyzer - AI Vision")
    print(f"{'='*60}{RESET_COLOR}\n")
    
    # Initialize analyzer
    try:
        analyzer = ScreenAnalyzer()
        print(f"{GREEN_COLOR}✅ Initialized{RESET_COLOR}\n")
    except Exception as e:
        print(f"{RED_COLOR}❌ Failed to initialize: {e}{RESET_COLOR}")
        sys.exit(1)
    
    # Main loop
    while True:
        print(f"\n{BLUE_COLOR}{'='*60}{RESET_COLOR}")
        print(f"{GREEN_COLOR}Image Analysis{RESET_COLOR}")
        print(f"{BLUE_COLOR}{'='*60}{RESET_COLOR}\n")
        
        print(f"{WHITE_COLOR}Select input method:{RESET_COLOR}")
        print(f"  1. Take screenshot")
        print(f"  2. Upload image file")
        print(f"  0. Exit\n")
        
        choice = input(f"{WHITE_COLOR}Choice: {RESET_COLOR}").strip()
        
        if choice == '0' or choice.lower() == 'exit':
            print(f"\n{BLUE_COLOR}Goodbye!{RESET_COLOR}")
            break
        
        image = None
        
        if choice == '1':
            # Screenshot
            image = analyzer.capture_screenshot()
        elif choice == '2':
            # File upload
            file_path = input(f"\n{WHITE_COLOR}Image file path: {RESET_COLOR}").strip()
            if file_path:
                # Remove quotes if present
                file_path = file_path.strip('"\'')
                image = analyzer.load_image_from_file(file_path)
        else:
            print(f"{RED_COLOR}Invalid choice{RESET_COLOR}")
            continue
        
        if not image:
            continue
        
        # Get analysis prompt
        print()
        prompt = input(f"{WHITE_COLOR}Analysis prompt (or press Enter for default): {RESET_COLOR}").strip()
        
        if not prompt:
            prompt = "Analyze this image and provide a clear summary of what's shown. Include key elements, content, and any notable details."
        
        # Analyze
        print()
        result = analyzer.analyze_image(image, prompt)
        
        if result:
            print(f"\n{GREEN_COLOR}✅ Analysis:{RESET_COLOR}\n")
            print(f"{result}\n")
        else:
            print(f"\n{RED_COLOR}❌ Failed to analyze{RESET_COLOR}\n")


if __name__ == "__main__":
    main()

