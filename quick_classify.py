"""
Quick interactive classifier - classify any image
Usage: python quick_classify.py path/to/image.jpg
"""

import sys
from pathlib import Path
from universal_classifier import UniversalClassifier

# Check if image path provided
if len(sys.argv) < 2:
    print("\n❌ Please provide an image path!")
    print("\nUsage:")
    print("  python quick_classify.py path/to/image.jpg")
    print("\nExample:")
    print("  python quick_classify.py test_images_universal/food/pizza.jpg")
    sys.exit(1)

image_path = sys.argv[1]

# Check if file exists
if not Path(image_path).exists():
    print(f"\n❌ Image not found: {image_path}")
    sys.exit(1)

# Initialize and classify
print("\n🚀 Loading CLIP model...")
classifier = UniversalClassifier()

print(f"\n📷 Classifying: {image_path}")
print("="*70)

# Hierarchical classification
result = classifier.classify(image_path, mode="hierarchical", top_n=5)

print(f"\n📦 MAIN CATEGORY")
print(f"   {result['main_category']} ({result['main_category_confidence']:.1%} confidence)")

print(f"\n🎯 SUBCATEGORY")
print(f"   {result['subcategory']} ({result['subcategory_confidence']:.1%} confidence)")

print(f"\n🏆 TOP 5 PREDICTIONS")
for i, (category, confidence) in enumerate(result['top_subcategories'], 1):
    bar = "█" * int(confidence * 20)
    print(f"   {i}. {category:30s} {bar} {confidence:.1%}")

print("\n" + "="*70)
print("✅ Classification complete!")
