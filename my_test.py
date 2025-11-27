"""
Simple example: Classify your own images
"""

from universal_classifier import UniversalClassifier

# Initialize classifier (one time)
print("Loading CLIP model...")
classifier = UniversalClassifier()

# Example 1: Classify a single image
print("\n" + "="*60)
print("Example 1: Single Image Classification")
print("="*60)

# Change this to your image path
image_path = "test_images_universal/electronics/smartphone.jpg"

result = classifier.classify(image_path, mode="hierarchical", top_n=5)

print(f"📷 Image: {image_path}")
print(f"📦 Main Category: {result['main_category']} ({result['main_category_confidence']:.1%})")
print(f"🎯 Subcategory: {result['subcategory']} ({result['subcategory_confidence']:.1%})")
print(f"\n🏆 Top 5 Predictions:")
for i, (category, confidence) in enumerate(result['top_subcategories'], 1):
    print(f"  {i}. {category}: {confidence:.1%}")


# Example 2: Classify multiple images
print("\n" + "="*60)
print("Example 2: Batch Classification")
print("="*60)

images = [
    "test_images_universal/food/pizza.jpg",
    "test_images_universal/clothing/tshirt.jpg",
    "test_images_universal/sports/basketball.jpg"
]

results = classifier.classify_batch(images, mode="hierarchical", top_n=3)

for r in results:
    if r['status'] == 'success':
        print(f"\n📷 {r['image_path']}")
        print(f"   Main: {r['main_category']} ({r['main_category_confidence']:.1%})")
        print(f"   Sub: {r['subcategory']} ({r['subcategory_confidence']:.1%})")


# Example 3: Get main category only (faster)
print("\n" + "="*60)
print("Example 3: Main Category Only (Fast)")
print("="*60)

result = classifier.classify(image_path, mode="main_only")
print(f"📷 Image: {image_path}")
print(f"📦 Main Category: {result['predicted_category']} ({result['confidence']:.1%})")
print(f"\nTop 3 categories:")
for cat, conf in result['top_3']:
    print(f"  • {cat}: {conf:.1%}")


print("\n✅ Done! Now try with your own images!")
print("💡 Just change 'image_path' to your image file path")
