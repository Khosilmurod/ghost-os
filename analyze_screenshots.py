#!/usr/bin/env python3
"""
Analyze screenshots to see what's happening during app opening
"""

import os
import glob
from PIL import Image
import pytesseract
import cv2
import numpy as np

def analyze_screenshot(image_path):
    """Analyze a screenshot and extract text"""
    try:
        print(f"\n🔍 Analyzing: {os.path.basename(image_path)}")
        print("-" * 50)
        
        # Load image
        image = Image.open(image_path)
        print(f"📏 Image size: {image.size}")
        
        # Convert for OCR
        image_np = np.array(image)
        gray = cv2.cvtColor(image_np, cv2.COLOR_RGB2GRAY)
        
        # Extract text
        text = pytesseract.image_to_string(gray)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        print(f"📝 Found {len(lines)} text lines:")
        for i, line in enumerate(lines[:15]):  # Show first 15 lines
            print(f"   {i+1:2d}: {line}")
        
        if len(lines) > 15:
            print(f"   ... and {len(lines) - 15} more lines")
        
        # Look for specific keywords
        keywords = ['calculator', 'spotlight', 'search', 'app', 'application']
        found_keywords = []
        for keyword in keywords:
            if any(keyword.lower() in line.lower() for line in lines):
                found_keywords.append(keyword)
        
        if found_keywords:
            print(f"🎯 Found keywords: {', '.join(found_keywords)}")
        else:
            print("❌ No relevant keywords found")
            
        return lines
        
    except Exception as e:
        print(f"❌ Error analyzing {image_path}: {e}")
        return []

def main():
    print("🔬 Screenshot Analysis Tool")
    print("=" * 40)
    
    # Find all test screenshots
    pattern = "/tmp/test_*.png"
    screenshots = sorted(glob.glob(pattern))
    
    if not screenshots:
        print("❌ No test screenshots found!")
        print("Run simple_app_test.py first to generate screenshots")
        return
    
    print(f"Found {len(screenshots)} screenshots")
    
    all_texts = {}
    for screenshot in screenshots:
        texts = analyze_screenshot(screenshot)
        all_texts[os.path.basename(screenshot)] = texts
    
    print("\n" + "="*60)
    print("🎯 ANALYSIS SUMMARY")
    print("="*60)
    
    # Compare screenshots to see progression
    step_names = ["initial", "spotlight", "typed", "after_enter", "final"]
    
    for i, step in enumerate(step_names):
        matching_files = [f for f in all_texts.keys() if step in f]
        if matching_files:
            filename = matching_files[0]
            texts = all_texts[filename]
            print(f"\n{i+1}. {step.upper()} STATE:")
            
            if 'spotlight' in step and texts:
                spotlight_indicators = ['search', 'spotlight', 'type to search']
                if any(indicator in ' '.join(texts).lower() for indicator in spotlight_indicators):
                    print("   ✅ Spotlight is open")
                else:
                    print("   ❌ Spotlight may not be open")
            
            if 'typed' in step and texts:
                if any('calculator' in line.lower() for line in texts):
                    print("   ✅ 'Calculator' text found")
                else:
                    print("   ❌ 'Calculator' text not found")
            
            if 'after_enter' in step:
                app_indicators = ['calculator', 'calc', 'application']
                if any(indicator in ' '.join(texts).lower() for indicator in app_indicators):
                    print("   ✅ App may have opened")
                else:
                    print("   ❌ App doesn't appear to be open")
    
    print(f"\n💡 To view screenshots manually:")
    print(f"   open /tmp/")
    print(f"   # Or use Preview to open each file")

if __name__ == "__main__":
    main()
