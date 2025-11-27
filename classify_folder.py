"""
Classify all images in a folder
Usage: python classify_folder.py path/to/folder
"""

import sys
from pathlib import Path
from universal_classifier import UniversalClassifier

if len(sys.argv) < 2:
    print("\n❌ Please provide a folder path!")
    print("\nUsage:")
    print("  python classify_folder.py path/to/folder")
    print("\nExample:")
    print("  python classify_folder.py test_images_universal/food")
    sys.exit(1)

folder_path = Path(sys.argv[1])

if not folder_path.exists():
    print(f"\n❌ Folder not found: {folder_path}")
    sys.exit(1)

# Find all images
image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
images = [
    str(p) for p in folder_path.rglob('*') 
    if p.suffix.lower() in image_extensions
]

if not images:
    print(f"\n❌ No images found in: {folder_path}")
    sys.exit(1)

print(f"\n📁 Found {len(images)} images in {folder_path}")
print("="*70)

# Initialize classifier
print("\n🚀 Loading CLIP model...")
classifier = UniversalClassifier()

# Classify all images
print(f"\n🔄 Classifying {len(images)} images...\n")
results = classifier.classify_batch(images, mode="hierarchical", top_n=3)

# Display results
for i, r in enumerate(results, 1):
    if r['status'] == 'success':
        filename = Path(r['image_path']).name
        print(f"{i}. 📷 {filename}")
        print(f"   Main: {r['main_category']} ({r['main_category_confidence']:.1%})")
        print(f"   Sub:  {r['subcategory']} ({r['subcategory_confidence']:.1%})")
        print()
    else:
        print(f"{i}. ❌ {Path(r['image_path']).name}: {r['error']}\n")

# Summary
success = sum(1 for r in results if r['status'] == 'success')
print("="*70)
print(f"✅ Successfully classified {success}/{len(images)} images")

# Category breakdown
categories = {}
for r in results:
    if r['status'] == 'success':
        cat = r['main_category']
        categories[cat] = categories.get(cat, 0) + 1

print(f"\n📊 Category Breakdown:")
for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
    print(f"   {cat}: {count} images")
