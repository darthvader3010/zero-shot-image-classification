"""
Test Universal MCP Server
=========================
Test client for the Universal CLIP MCP Server API.
"""

import requests
import json
from pathlib import Path
import base64


# Server URL
BASE_URL = "http://localhost:8000"


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "="*70)
    print(f"🧪 {title}")
    print("="*70)


def test_health():
    """Test health check endpoint."""
    print_section("TEST 1: Health Check")
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.status_code == 200


def test_categories():
    """Test categories endpoint."""
    print_section("TEST 2: Get Categories")
    
    # Get all categories
    response = requests.get(f"{BASE_URL}/categories")
    print(f"Status: {response.status_code}")
    
    data = response.json()
    print(f"\nMain Categories ({data['total_main']}):")
    for cat in data['main_categories']:
        print(f"  • {cat}")
    
    print(f"\nTotal Subcategories: {data['total_subcategories']}")
    
    # Get subcategories for electronics
    print("\n" + "-"*70)
    print("Electronics Subcategories:")
    response = requests.get(f"{BASE_URL}/categories/electronics")
    data = response.json()
    print(f"  Count: {data['count']}")
    print(f"  Items: {', '.join(data['subcategories'][:10])}...")
    
    return response.status_code == 200


def test_classify_image(image_path: str):
    """Test image classification (hierarchical)."""
    print_section(f"TEST 3: Classify Image - {Path(image_path).name}")
    
    payload = {
        "image_path": image_path,
        "top_n": 5
    }
    
    response = requests.post(f"{BASE_URL}/classify", json=payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n📊 Classification Results:")
        print(f"Response: {json.dumps(data, indent=2)}")
        
        print(f"\n🏆 Top Predictions:")
        for i, result in enumerate(data['results'][:5], 1):
            print(f"  {i}. {result['class_name']}: {result['confidence']:.2%}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_classify_main(image_path: str):
    """Test main category classification."""
    print_section(f"TEST 4: Main Category Only - {Path(image_path).name}")
    
    payload = {
        "image_path": image_path,
        "top_n": 3
    }
    
    response = requests.post(f"{BASE_URL}/classify/main", json=payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n📊 Main Category Results:")
        for i, result in enumerate(data['results'], 1):
            print(f"  {i}. {result['class_name']}: {result['confidence']:.2%}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_classify_subcategory(image_path: str, main_category: str):
    """Test subcategory classification."""
    print_section(f"TEST 5: Subcategory - {main_category} - {Path(image_path).name}")
    
    payload = {
        "image_path": image_path,
        "main_category": main_category,
        "top_n": 5
    }
    
    response = requests.post(f"{BASE_URL}/classify/subcategory", json=payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n📊 {main_category.title()} Subcategories:")
        for i, result in enumerate(data['results'], 1):
            print(f"  {i}. {result['class_name']}: {result['confidence']:.2%}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_batch_classify(image_paths: list):
    """Test batch classification."""
    print_section("TEST 6: Batch Classification")
    
    payload = {
        "image_paths": image_paths,
        "top_n": 3
    }
    
    response = requests.post(f"{BASE_URL}/classify/batch", json=payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n📊 Batch Results ({len(data['results'])} images):")
        
        for result in data['results']:
            if result['status'] == 'success':
                img_name = Path(result['image_path']).name
                main_cat = result['main_category']
                top_class = result['classifications'][0]
                print(f"\n  📷 {img_name}")
                print(f"     Main: {main_cat} ({result['main_category_confidence']:.2%})")
                print(f"     Sub: {top_class['class_name']} ({top_class['confidence']:.2%})")
            else:
                print(f"\n  ❌ {Path(result['image_path']).name}: {result['error']}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_upload_image(image_path: str):
    """Test file upload classification."""
    print_section(f"TEST 7: File Upload - {Path(image_path).name}")
    
    with open(image_path, 'rb') as f:
        files = {'file': (Path(image_path).name, f, 'image/jpeg')}
        params = {'top_n': 5}
        
        response = requests.post(f"{BASE_URL}/classify/upload", files=files, params=params)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n📊 Upload Classification Results:")
        for i, result in enumerate(data['results'][:3], 1):
            print(f"  {i}. {result['class_name']}: {result['confidence']:.2%}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_base64_image(image_path: str):
    """Test base64 image classification."""
    print_section(f"TEST 8: Base64 Image - {Path(image_path).name}")
    
    # Read and encode image
    with open(image_path, 'rb') as f:
        image_data = base64.b64encode(f.read()).decode('utf-8')
    
    payload = {
        "image_data": image_data,
        "top_n": 5
    }
    
    response = requests.post(f"{BASE_URL}/classify/base64", json=payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n📊 Base64 Classification Results:")
        for i, result in enumerate(data['results'][:3], 1):
            print(f"  {i}. {result['class_name']}: {result['confidence']:.2%}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def main():
    """Run all tests."""
    print("\n" + "="*70)
    print("🚀 UNIVERSAL MCP SERVER TEST SUITE")
    print("="*70)
    print(f"Server: {BASE_URL}")
    print("="*70)
    
    # Check if server is running
    try:
        requests.get(f"{BASE_URL}/health", timeout=2)
    except requests.exceptions.RequestException:
        print("\n❌ ERROR: Server is not running!")
        print("\nTo start the server, run:")
        print("  python universal_mcp_server.py")
        return
    
    # Test images directory
    test_dir = Path("test_images_universal")
    
    # Check if test images exist
    if not test_dir.exists():
        print(f"\n❌ Test images directory not found: {test_dir}")
        print("\nRun test_universal_classifier.py first to download test images:")
        print("  python test_universal_classifier.py")
        return
    
    # Find some test images
    electronics_dir = test_dir / "electronics"
    clothing_dir = test_dir / "clothing"
    sports_dir = test_dir / "sports"
    
    test_images = []
    if electronics_dir.exists():
        test_images.extend(list(electronics_dir.glob("*.jpg"))[:2])
    if clothing_dir.exists():
        test_images.extend(list(clothing_dir.glob("*.jpg"))[:1])
    if sports_dir.exists():
        test_images.extend(list(sports_dir.glob("*.jpg"))[:1])
    
    if not test_images:
        print(f"\n❌ No test images found in {test_dir}")
        return
    
    # Convert to absolute paths
    test_images = [str(img.absolute()) for img in test_images]
    
    # Run tests
    results = []
    
    results.append(("Health Check", test_health()))
    results.append(("Categories", test_categories()))
    
    if test_images:
        results.append(("Classify Image", test_classify_image(test_images[0])))
        results.append(("Main Category", test_classify_main(test_images[0])))
        
        # Test subcategory with electronics image
        if "electronics" in str(test_images[0]):
            results.append(("Subcategory", test_classify_subcategory(test_images[0], "electronics")))
        
        # Batch test
        results.append(("Batch Classify", test_batch_classify(test_images[:3])))
        
        # Upload test
        results.append(("Upload Image", test_upload_image(test_images[0])))
        
        # Base64 test
        results.append(("Base64 Image", test_base64_image(test_images[0])))
    
    # Summary
    print("\n" + "="*70)
    print("📊 TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "="*70)
    print(f"✅ Passed: {passed}/{total} ({passed/total*100:.1f}%)")
    print("="*70)


if __name__ == "__main__":
    main()
