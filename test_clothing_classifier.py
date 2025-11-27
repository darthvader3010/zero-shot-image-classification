"""
Test Clothing Classifier
=========================
Download sample clothing images and test the classifier.
"""

import urllib.request
from PIL import Image
import io
from pathlib import Path
from clothing_classifier import ClothingClassifier


def download_sample_images():
    """Download sample clothing images for testing."""
    print("\n" + "="*70)
    print("📥 DOWNLOADING SAMPLE CLOTHING IMAGES")
    print("="*70)
    
    # Create test directory
    test_dir = Path("test_images/clothing")
    test_dir.mkdir(parents=True, exist_ok=True)
    
    # Sample images from Unsplash (free stock photos)
    sample_images = {
        "tshirt": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400",
        "shirt": "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=400",
        "pants": "https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=400",
        "sunglasses": "https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=400",
        "jacket": "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=400",
        "dress": "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=400",
        "shoes": "https://images.unsplash.com/photo-1460353581641-37baddab0fa2?w=400",
        "hat": "https://images.unsplash.com/photo-1529958030586-3aae4ca485ff?w=400",
    }
    
    downloaded = []
    
    for name, url in sample_images.items():
        save_path = test_dir / f"{name}.jpg"
        print(f"\n📦 {name.upper()}")
        
        try:
            print(f"  📥 Downloading...")
            with urllib.request.urlopen(url, timeout=10) as response:
                image_data = response.read()
            
            image = Image.open(io.BytesIO(image_data)).convert('RGB')
            image.save(save_path, "JPEG")
            print(f"  ✅ Saved: {save_path}")
            print(f"  📐 Size: {image.size}")
            downloaded.append(save_path)
            
        except Exception as e:
            print(f"  ❌ Failed: {e}")
    
    print(f"\n{'='*70}")
    print(f"✅ Downloaded {len(downloaded)}/{len(sample_images)} images")
    print(f"{'='*70}")
    
    return downloaded


def test_single_classification(classifier, image_paths):
    """Test single image classification."""
    print("\n" + "="*70)
    print("🔍 TESTING SINGLE IMAGE CLASSIFICATION")
    print("="*70)
    
    for image_path in image_paths[:3]:  # Test first 3 images
        print(f"\n{'='*70}")
        print(f"📸 Image: {image_path.name}")
        print("="*70)
        
        try:
            result = classifier.classify(image_path)
            
            print(f"\n🎯 Predicted: {result['predicted_category']}")
            print(f"💯 Confidence: {result['confidence']:.2%}")
            print(f"🖥️  Device: {result['device']}")
            
            print(f"\n📊 Top 3 Predictions:")
            for i, (category, score) in enumerate(result['top_n'], 1):
                bar_length = int(score * 50)
                bar = "█" * bar_length + "░" * (50 - bar_length)
                print(f"  {i}. {category:20s} {bar} {score:.2%}")
            
        except Exception as e:
            print(f"❌ Error: {e}")


def test_batch_classification(classifier, image_paths):
    """Test batch classification."""
    print("\n" + "="*70)
    print("🚀 TESTING BATCH CLASSIFICATION")
    print("="*70)
    
    if len(image_paths) < 2:
        print("⚠️  Not enough images for batch test")
        return
    
    results = classifier.classify_batch(image_paths, batch_size=4)
    
    print(f"\n{'='*70}")
    print("📊 BATCH RESULTS SUMMARY")
    print("="*70)
    
    for result in results:
        if 'error' in result:
            print(f"❌ {result['image_path']}: {result['error']}")
        else:
            path = Path(result['image_path'])
            print(f"\n📸 {path.name}")
            print(f"   Predicted: {result['predicted_category']} ({result['confidence']:.2%})")
            print(f"   Top 3: ", end="")
            top_3_str = ", ".join([f"{cat} ({score:.1%})" for cat, score in result['top_3']])
            print(top_3_str)


def test_custom_categories(classifier, image_paths):
    """Test with custom category subset."""
    print("\n" + "="*70)
    print("🎨 TESTING CUSTOM CATEGORIES")
    print("="*70)
    
    if not image_paths:
        print("⚠️  No images available")
        return
    
    # Test with only upper body clothing
    custom_categories = ["t-shirt", "shirt", "jacket", "suit"]
    
    print(f"\n📋 Custom Categories: {', '.join(custom_categories)}")
    
    image_path = image_paths[0]
    print(f"\n📸 Image: {image_path.name}")
    
    result = classifier.classify(image_path, categories=custom_categories)
    
    print(f"\n🎯 Predicted: {result['predicted_category']}")
    print(f"💯 Confidence: {result['confidence']:.2%}")
    
    print(f"\n📊 All Scores:")
    for category, score in result['all_scores']:
        bar_length = int(score * 50)
        bar = "█" * bar_length + "░" * (50 - bar_length)
        print(f"  {category:20s} {bar} {score:.2%}")


def test_pil_image(classifier, image_paths):
    """Test with PIL Image (useful for YOLO crops)."""
    print("\n" + "="*70)
    print("🖼️  TESTING PIL IMAGE CLASSIFICATION")
    print("="*70)
    
    if not image_paths:
        print("⚠️  No images available")
        return
    
    print("\nThis demonstrates classifying PIL Image objects directly")
    print("(useful when you have YOLO crops in memory)")
    
    image_path = image_paths[0]
    print(f"\n📸 Loading: {image_path.name}")
    
    # Load as PIL Image
    pil_image = Image.open(image_path).convert('RGB')
    print(f"📐 Size: {pil_image.size}")
    
    # Classify the PIL Image
    result = classifier.classify_from_pil(pil_image)
    
    print(f"\n🎯 Predicted: {result['predicted_category']}")
    print(f"💯 Confidence: {result['confidence']:.2%}")


def main():
    """Run all tests."""
    print("\n" + "="*70)
    print("👕 CLIP CLOTHING CLASSIFIER - COMPREHENSIVE TEST")
    print("="*70)
    
    # Initialize classifier
    print("\n" + "="*70)
    print("🔧 INITIALIZING CLASSIFIER")
    print("="*70)
    
    classifier = ClothingClassifier()
    
    # Show categories
    classifier.print_categories()
    
    # Show device info
    info = classifier.get_device_info()
    print(f"\n💻 Device Information:")
    print(f"   Type: {info['device'].upper()}")
    print(f"   Name: {info['device_name']}")
    
    # Download sample images
    image_paths = download_sample_images()
    
    if not image_paths:
        print("\n⚠️  No images downloaded. Cannot proceed with tests.")
        print("\n💡 You can manually place clothing images in test_images/clothing/")
        print("   and run the classifier with:")
        print("   classifier.classify('test_images/clothing/yourimage.jpg')")
        return
    
    # Run tests
    test_single_classification(classifier, image_paths)
    test_batch_classification(classifier, image_paths)
    test_custom_categories(classifier, image_paths)
    test_pil_image(classifier, image_paths)
    
    # Final summary
    print("\n" + "="*70)
    print("✅ ALL TESTS COMPLETE!")
    print("="*70)
    
    print(f"""
📚 Usage Examples:

1. Single Image:
   from clothing_classifier import ClothingClassifier
   classifier = ClothingClassifier()
   result = classifier.classify("image.jpg")
   print(result['predicted_category'])

2. Batch Processing:
   images = ["img1.jpg", "img2.jpg", "img3.jpg"]
   results = classifier.classify_batch(images)

3. Custom Categories:
   categories = ["t-shirt", "shirt", "jacket"]
   result = classifier.classify("image.jpg", categories=categories)

4. With YOLO Crops (PIL Image):
   pil_image = Image.open("crop.jpg")
   result = classifier.classify_from_pil(pil_image)

📁 Downloaded images saved in: test_images/clothing/
    """)


if __name__ == "__main__":
    main()
