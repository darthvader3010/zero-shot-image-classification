"""
Get JSON response directly (without server)
This is the simplest way to get JSON format
"""

import json
import sys
from pathlib import Path
from universal_classifier import UniversalClassifier

def classify_to_json(image_path, top_n=5):
    """
    Classify image and return JSON format response
    
    Returns:
    {
      "results": [
        {"class_name": "smartphone", "confidence": 0.85},
        {"class_name": "mobile phone", "confidence": 0.78},
        ...
      ]
    }
    """
    classifier = UniversalClassifier()
    
    # Classify image
    result = classifier.classify(image_path, mode="hierarchical", top_n=top_n)
    
    # Convert to JSON format (array with class_name and confidence)
    json_response = {
        "results": [
            {
                "class_name": cat,
                "confidence": float(conf)
            }
            for cat, conf in result['top_subcategories']
        ]
    }
    
    return json_response


if __name__ == "__main__":
    print("\n" + "="*70)
    print("📊 JSON FORMAT CLASSIFIER (Direct)")
    print("="*70)
    
    # Get image path
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        image_path = "test_images_universal/electronics/smartphone.jpg"
    
    # Check if image exists
    if not Path(image_path).exists():
        print(f"\n❌ Image not found: {image_path}")
        print("\nUsage:")
        print("  python get_json_direct.py path/to/image.jpg")
        sys.exit(1)
    
    print(f"\n📷 Image: {image_path}")
    print("🔄 Loading CLIP model and classifying...\n")
    
    # Get JSON response
    json_response = classify_to_json(image_path, top_n=5)
    
    print("="*70)
    print("✅ JSON RESPONSE:")
    print("="*70)
    
    # Pretty print the JSON
    print(json.dumps(json_response, indent=2))
    
    print("\n" + "="*70)
    print("📋 PARSED RESULTS:")
    print("="*70)
    
    for i, result in enumerate(json_response['results'], 1):
        print(f"{i}. {result['class_name']}: {result['confidence']:.2%}")
    
    print("\n✅ Done!")
    
    # Show usage
    print("\n💡 Use in your code:")
    print("   from get_json_direct import classify_to_json")
    print("   json_data = classify_to_json('image.jpg')")
    print("   print(json_data['results'][0]['class_name'])")
