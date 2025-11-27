"""
Test Universal Classifier
=========================
Downloads sample images from all 6 categories and tests classification.
"""

import sys
from pathlib import Path
import requests
from PIL import Image
from io import BytesIO

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from universal_classifier import UniversalClassifier


# Test images for each category
TEST_IMAGES = {
    "clothing": [
        ("https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400", "tshirt.jpg", "t-shirt"),
        ("https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400", "sneakers.jpg", "sneakers"),
    ],
    "electronics": [
        ("https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400", "smartphone.jpg", "smartphone"),
        ("https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400", "laptop.jpg", "laptop"),
    ],
    "sports": [
        ("https://images.unsplash.com/photo-1546483875-ad9014c88eba?w=400", "basketball.jpg", "basketball"),
        ("https://images.unsplash.com/photo-1622547748225-3fc4abd2cca0?w=400", "tennis_racket.jpg", "tennis racket"),
    ],
    "tools": [
        ("https://images.unsplash.com/photo-1504148455328-c376907d081c?w=400", "hammer.jpg", "hammer"),
        ("https://images.unsplash.com/photo-1530124566582-a618bc2615dc?w=400", "drill.jpg", "drill"),
    ],
    "autoparts": [
        ("https://images.unsplash.com/photo-1580273916550-e323be2ae537?w=400", "car_tire.jpg", "car tire"),
        ("https://images.unsplash.com/photo-1609545376537-9e3d66ea881c?w=400", "car_battery.jpg", "car battery"),
    ],
    "food": [
        ("https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=400", "pizza.jpg", "pizza"),
        ("https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400", "burger.jpg", "burger"),
    ]
}


def download_image(url: str, save_path: Path, timeout: int = 10) -> bool:
    """Download image from URL."""
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        
        img = Image.open(BytesIO(response.content))
        img = img.convert('RGB')
        img.save(save_path)
        
        return True
    except Exception as e:
        print(f"❌ Failed to download {save_path.name}: {e}")
        return False


def download_all_test_images():
    """Download all test images."""
    print("\n" + "="*70)
    print("📥 DOWNLOADING TEST IMAGES")
    print("="*70)
    
    test_dir = Path("test_images_universal")
    test_dir.mkdir(exist_ok=True)
    
    downloaded = {}
    
    for category, images in TEST_IMAGES.items():
        cat_dir = test_dir / category
        cat_dir.mkdir(exist_ok=True)
        
        print(f"\n📁 Category: {category}")
        downloaded[category] = []
        
        for url, filename, expected in images:
            save_path = cat_dir / filename
            
            if save_path.exists():
                print(f"  ✓ {filename} (already exists)")
                downloaded[category].append((save_path, expected))
            else:
                print(f"  ⬇️  Downloading {filename}...", end=" ")
                if download_image(url, save_path):
                    print("✅")
                    downloaded[category].append((save_path, expected))
                else:
                    print("❌")
    
    print(f"\n✅ Downloaded images to: {test_dir.absolute()}")
    return downloaded


def test_main_category(classifier: UniversalClassifier, images: dict):
    """Test main category classification."""
    print("\n" + "="*70)
    print("🎯 TEST 1: MAIN CATEGORY CLASSIFICATION")
    print("="*70)
    
    correct = 0
    total = 0
    
    for category, img_list in images.items():
        print(f"\n📂 Testing {category.upper()}:")
        
        for img_path, expected in img_list:
            result = classifier.classify(img_path, mode="main_only")
            predicted = result['predicted_category']
            confidence = result['confidence']
            
            is_correct = predicted == category
            correct += is_correct
            total += 1
            
            status = "✅" if is_correct else "❌"
            print(f"  {status} {img_path.name}: {predicted} ({confidence:.1%})")
            
            if not is_correct:
                print(f"      Expected: {category}")
                print(f"      Top 3: {result['top_3']}")
    
    accuracy = (correct / total) * 100
    print(f"\n{'='*70}")
    print(f"📊 Main Category Accuracy: {correct}/{total} ({accuracy:.1f}%)")
    print(f"{'='*70}")
    
    return accuracy


def test_hierarchical(classifier: UniversalClassifier, images: dict):
    """Test hierarchical classification."""
    print("\n" + "="*70)
    print("🎯 TEST 2: HIERARCHICAL CLASSIFICATION")
    print("="*70)
    
    correct_main = 0
    correct_sub = 0
    total = 0
    
    for category, img_list in images.items():
        print(f"\n📂 Testing {category.upper()}:")
        
        for img_path, expected_sub in img_list:
            result = classifier.classify(img_path, mode="hierarchical", top_n=3)
            
            main_cat = result['main_category']
            main_conf = result['main_category_confidence']
            sub_cat = result['subcategory']
            sub_conf = result['subcategory_confidence']
            
            main_correct = main_cat == category
            # Fuzzy match for subcategory (e.g., "t-shirt" matches "tshirt")
            sub_correct = expected_sub.lower().replace(" ", "").replace("-", "") in sub_cat.lower().replace(" ", "").replace("-", "")
            
            correct_main += main_correct
            correct_sub += sub_correct
            total += 1
            
            main_status = "✅" if main_correct else "❌"
            sub_status = "✅" if sub_correct else "❌"
            
            print(f"  🖼️  {img_path.name}:")
            print(f"      {main_status} Main: {main_cat} ({main_conf:.1%})")
            print(f"      {sub_status} Sub: {sub_cat} ({sub_conf:.1%})")
            
            if not sub_correct:
                print(f"      Expected: {expected_sub}")
                print(f"      Top 3: {[f'{cat} ({conf:.1%})' for cat, conf in result['top_subcategories'][:3]]}")
    
    main_acc = (correct_main / total) * 100
    sub_acc = (correct_sub / total) * 100
    
    print(f"\n{'='*70}")
    print(f"📊 Hierarchical Classification Results:")
    print(f"   Main Category Accuracy: {correct_main}/{total} ({main_acc:.1f}%)")
    print(f"   Subcategory Accuracy: {correct_sub}/{total} ({sub_acc:.1f}%)")
    print(f"{'='*70}")
    
    return main_acc, sub_acc


def test_batch(classifier: UniversalClassifier, images: dict):
    """Test batch processing."""
    print("\n" + "="*70)
    print("🎯 TEST 3: BATCH PROCESSING")
    print("="*70)
    
    # Collect all image paths
    all_images = []
    for img_list in images.values():
        all_images.extend([img_path for img_path, _ in img_list])
    
    print(f"\n🔄 Processing {len(all_images)} images in batch...")
    
    results = classifier.classify_batch(all_images, mode="hierarchical")
    
    success = sum(1 for r in results if r['status'] == 'success')
    print(f"✅ Successfully processed: {success}/{len(results)}")
    
    return results


def main():
    print("\n" + "="*70)
    print("🧪 UNIVERSAL CLASSIFIER TEST SUITE")
    print("="*70)
    
    # Download test images
    images = download_all_test_images()
    
    # Initialize classifier
    classifier = UniversalClassifier()
    
    # Run tests
    main_acc = test_main_category(classifier, images)
    hier_main_acc, hier_sub_acc = test_hierarchical(classifier, images)
    batch_results = test_batch(classifier, images)
    
    # Final summary
    print("\n" + "="*70)
    print("📈 FINAL SUMMARY")
    print("="*70)
    print(f"✅ Main Category Classification: {main_acc:.1f}%")
    print(f"✅ Hierarchical - Main: {hier_main_acc:.1f}%")
    print(f"✅ Hierarchical - Subcategory: {hier_sub_acc:.1f}%")
    print(f"✅ Batch Processing: {len(batch_results)} images processed")
    print("="*70)
    
    print("\n🎉 All tests completed!")


if __name__ == "__main__":
    main()
