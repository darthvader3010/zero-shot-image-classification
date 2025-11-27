"""
Get JSON response from the classifier
This returns the exact JSON format you requested
"""

import requests
import json
import sys
from pathlib import Path

def classify_and_get_json(image_path, top_n=5):
    """
    Classify image and return JSON response
    
    Returns JSON format:
    {
      "results": [
        {"class_name": "smartphone", "confidence": 0.85},
        {"class_name": "mobile phone", "confidence": 0.78},
        {"class_name": "tablet", "confidence": 0.12}
      ]
    }
    """
    
    url = "http://localhost:8000/classify"
    
    payload = {
        "image_path": image_path,
        "top_n": top_n
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Server not running!")
        print("\nStart the server first:")
        print("  & 'D:\\clip implement\\.venv\\Scripts\\python.exe' universal_mcp_server.py")
        return None
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return None


if __name__ == "__main__":
    print("\n" + "="*70)
    print("📊 JSON FORMAT CLASSIFIER")
    print("="*70)
    
    # Get image path from command line or use default
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        image_path = "test_images_universal/electronics/smartphone.jpg"
    
    # Check if image exists
    if not Path(image_path).exists():
        print(f"\n❌ Image not found: {image_path}")
        print("\nUsage:")
        print("  python get_json_response.py path/to/image.jpg")
        sys.exit(1)
    
    print(f"\n📷 Classifying: {image_path}")
    print(f"🌐 API: http://localhost:8000/classify")
    print("\n⏳ Sending request...\n")
    
    # Get JSON response
    json_response = classify_and_get_json(image_path, top_n=5)
    
    if json_response:
        print("="*70)
        print("✅ JSON RESPONSE:")
        print("="*70)
        
        # Pretty print the JSON
        print(json.dumps(json_response, indent=2))
        
        print("\n" + "="*70)
        print("📋 RESULTS BREAKDOWN:")
        print("="*70)
        
        # Show results in readable format
        for i, result in enumerate(json_response['results'], 1):
            class_name = result['class_name']
            confidence = result['confidence']
            print(f"{i}. {class_name}: {confidence:.2%}")
        
        print("\n✅ Done!")
        
        # Show how to access the data programmatically
        print("\n💡 Access data in your code:")
        print("   json_response['results'][0]['class_name']  →", json_response['results'][0]['class_name'])
        print("   json_response['results'][0]['confidence'] →", f"{json_response['results'][0]['confidence']:.4f}")
