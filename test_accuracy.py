"""
CLIP Subcategory Accuracy Test
================================
Download images of each subcategory and test CLIP's classification accuracy.
This validates that CLIP can distinguish between similar electronics.
"""

import urllib.request
from PIL import Image
import io
import os
from pathlib import Path



def download_image(url, save_path):
    """Download an image from URL and save it."""
    try:
        print(f"  📥 Downloading {save_path}...")
        with urllib.request.urlopen(url, timeout=10) as response:
            image_data = response.read()
        
        # Open and save the image
        image = Image.open(io.BytesIO(image_data)).convert('RGB')
        image.save(save_path, "JPEG")
        print(f"  ✅ Saved! Size: {image.size}")
        return True
    except Exception as e:
        print(f"  ❌ Failed: {e}")
        return False


def download_test_images():
    """Download one image for each electronics subcategory."""
    print("\n" + "="*60)
    print("📸 DOWNLOADING TEST IMAGES")
    print("="*60)
    
    # Create test_images directory
    test_dir = Path("test_images")
    test_dir.mkdir(exist_ok=True)
    
    # Image URLs for each category (using Unsplash free images)
    test_images = {
        "smartphone": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400",
        "laptop": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400",
        "tablet": "https://images.unsplash.com/photo-1561154464-82e9adf32764?w=400",
        "desktop": "https://images.unsplash.com/photo-1587831990711-23ca6441447b?w=400",
        "smartwatch": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400",
        "earbuds": "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=400",
        "mouse": "https://images.unsplash.com/photo-1527814050087-3793815479db?w=400",
        "keyboard": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400",
    }
    
    downloaded = []
    failed = []
    
    for category, url in test_images.items():
        save_path = test_dir / f"{category}.jpg"
        print(f"\n📦 {category.upper()}")
        
        if download_image(url, save_path):
            downloaded.append((category, str(save_path)))
        else:
            failed.append(category)
    
    print("\n" + "="*60)
    print(f"✅ Downloaded: {len(downloaded)}/{len(test_images)} images")
    if failed:
        print(f"⚠️  Failed: {', '.join(failed)}")
    print("="*60)
    
    return downloaded


def test_classification_accuracy():
    """Test CLIP's accuracy on each subcategory."""
    print("\n" + "="*60)
    print("🧪 TESTING CLIP CLASSIFICATION ACCURACY")
    print("="*60)
    
    # Define categories
    categories = [
        "smartphone",
        "laptop computer",
        "tablet",
        "desktop computer",
        "smartwatch",
        "wireless earbuds",
        "computer mouse",
        "keyboard"
    ]
    
    print(f"\n📋 Categories: {len(categories)}")
    for i, cat in enumerate(categories, 1):
        print(f"   {i}. {cat}")
    
    # Download test images
    test_images = download_test_images()
    
    if not test_images:
        print("\n❌ No images downloaded. Cannot proceed with testing.")
        return
    
    # Initialize classifier
    print("\n" + "="*60)
    print("🔧 Initializing CLIP Classifier...")
    print("="*60)
    classifier = ScalableCLIPClassifier()
    
    # Test each image
    print("\n" + "="*60)
    print("🔍 CLASSIFICATION RESULTS")
    print("="*60)
    
    results = []
    correct = 0
    total = 0
    
    for true_category, image_path in test_images:
        print(f"\n{'='*60}")
        print(f"🖼️  Testing: {true_category.upper()}")
        print(f"📁 Image: {image_path}")
        print("="*60)
        
        # Classify
        result = classifier.classify_single(image_path, categories)
        
        # Check if correct (fuzzy match since category names differ slightly)
        predicted = result.predicted_category.lower()
        is_correct = (
            true_category in predicted or 
            predicted.replace(" computer", "") == true_category or
            (true_category == "earbuds" and "earbuds" in predicted) or
            (true_category == "mouse" and "mouse" in predicted)
        )
        
        if is_correct:
            correct += 1
            status = "✅ CORRECT"
        else:
            status = "❌ INCORRECT"
        
        total += 1
        
        print(f"\n{status}")
        print(f"Expected: {true_category}")
        print(f"Predicted: {result.predicted_category} ({result.confidence:.2%})")
        print(f"\n📊 Top 3 Predictions:")
        for i, (cat, score) in enumerate(list(result.all_scores.items())[:3], 1):
            bar_length = int(score * 50)
            bar = "█" * bar_length + "░" * (50 - bar_length)
            print(f"  {i}. {cat:20s} {bar} {score:.2%}")
        
        results.append({
            'true_category': true_category,
            'predicted': result.predicted_category,
            'confidence': result.confidence,
            'correct': is_correct,
            'all_scores': result.all_scores
        })
    
    # Summary
    print("\n" + "="*60)
    print("📈 ACCURACY SUMMARY")
    print("="*60)
    
    accuracy = (correct / total * 100) if total > 0 else 0
    
    print(f"\n✨ Overall Accuracy: {correct}/{total} = {accuracy:.1f}%")
    print(f"⏱️  Average time per image: {classifier.get_stats()['average_time_per_image']:.3f}s")
    
    print("\n📊 Detailed Results:")
    print("-" * 60)
    for r in results:
        status = "✅" if r['correct'] else "❌"
        print(f"{status} {r['true_category']:15s} → {r['predicted']:20s} ({r['confidence']:.1%})")
    
    # Confusion analysis
    print("\n" + "="*60)
    print("🔬 CONFUSION ANALYSIS")
    print("="*60)
    
    incorrect = [r for r in results if not r['correct']]
    if incorrect:
        print("\n⚠️  Misclassifications:")
        for r in incorrect:
            print(f"\n   Expected: {r['true_category']}")
            print(f"   Got: {r['predicted']} ({r['confidence']:.2%})")
            print(f"   Reason: Likely visual similarity")
            
            # Show what the correct category scored
            correct_category_scores = [
                (cat, score) for cat, score in r['all_scores'].items()
                if r['true_category'] in cat.lower()
            ]
            if correct_category_scores:
                print(f"   Correct category scored: {correct_category_scores[0][1]:.2%}")
    else:
        print("\n🎉 No misclassifications! Perfect accuracy!")
    
    # Save results
    print("\n" + "="*60)
    
    return accuracy, results


def analyze_confidence_distribution(results):
    """Analyze the confidence scores."""
    print("\n💡 CONFIDENCE ANALYSIS")
    print("="*60)
    
    correct_confidences = [r['confidence'] for r in results if r['correct']]
    incorrect_confidences = [r['confidence'] for r in results if not r['correct']]
    
    if correct_confidences:
        avg_correct = sum(correct_confidences) / len(correct_confidences)
        print(f"✅ Correct predictions - Avg confidence: {avg_correct:.2%}")
        print(f"   Range: {min(correct_confidences):.2%} - {max(correct_confidences):.2%}")
    
    if incorrect_confidences:
        avg_incorrect = sum(incorrect_confidences) / len(incorrect_confidences)
        print(f"❌ Incorrect predictions - Avg confidence: {avg_incorrect:.2%}")
        print(f"   Range: {min(incorrect_confidences):.2%} - {max(incorrect_confidences):.2%}")
    
    print("\n💭 Interpretation:")
    if correct_confidences and avg_correct > 0.5:
        print("   ✓ CLIP is confident in correct predictions (good!)")
    if incorrect_confidences and avg_incorrect < 0.5:
        print("   ✓ CLIP is uncertain about wrong predictions (good!)")
    elif incorrect_confidences and avg_incorrect > 0.7:
        print("   ⚠ CLIP is confident but wrong (visual similarity issue)")


def main():
    """Run the complete accuracy test."""
    print("\n" + "="*60)
    print("🎯 CLIP SUBCATEGORY CLASSIFICATION ACCURACY TEST")
    print("="*60)
    print("""
This test will:
1. Download real images of each electronics subcategory
2. Classify each image with CLIP
3. Check if predictions match the true category
4. Report accuracy and analyze errors
    """)
    
    print("\nStarting test...")
    
    try:
        accuracy, results = test_classification_accuracy()
        
        if results:
            analyze_confidence_distribution(results)
        
        print("\n" + "="*60)
        print("🏁 TEST COMPLETE!")
        print("="*60)
        print(f"\n🎯 Final Accuracy: {accuracy:.1f}%")
        
        if accuracy >= 80:
            print("\n🌟 EXCELLENT! CLIP performs very well on electronics classification.")
        elif accuracy >= 60:
            print("\n✅ GOOD! CLIP can distinguish between most electronics categories.")
        else:
            print("\n⚠️  FAIR. Some categories may need better prompts or fine-tuning.")
        
        print("\n📁 Test images saved in: ./test_images/")
        print("\n💡 Tip: Try adjusting the prompt format for better accuracy!")
        print('   Example: "a product photo of a {category}" instead of "a photo of a {category}"')
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
