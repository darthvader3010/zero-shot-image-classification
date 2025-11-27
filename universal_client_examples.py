"""
Universal CLIP Client Examples
==============================
Example code for interacting with the Universal CLIP MCP Server.
"""

import requests
import json
from pathlib import Path
import base64


class UniversalCLIPClient:
    """Client for Universal CLIP MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize client with server URL."""
        self.base_url = base_url
    
    def health_check(self):
        """Check if server is healthy."""
        response = requests.get(f"{self.base_url}/health")
        return response.json()
    
    def get_categories(self):
        """Get all available categories."""
        response = requests.get(f"{self.base_url}/categories")
        return response.json()
    
    def get_subcategories(self, main_category: str):
        """Get subcategories for a main category."""
        response = requests.get(f"{self.base_url}/categories/{main_category}")
        return response.json()
    
    def classify(self, image_path: str, top_n: int = 5):
        """
        Classify an image (hierarchical mode).
        
        Args:
            image_path: Path to image file
            top_n: Number of top predictions to return
            
        Returns:
            Dictionary with classification results
        """
        payload = {
            "image_path": image_path,
            "top_n": top_n
        }
        response = requests.post(f"{self.base_url}/classify", json=payload)
        return response.json()
    
    def classify_main(self, image_path: str, top_n: int = 3):
        """
        Classify into main category only.
        
        Args:
            image_path: Path to image file
            top_n: Number of top predictions
            
        Returns:
            Dictionary with main category results
        """
        payload = {
            "image_path": image_path,
            "top_n": top_n
        }
        response = requests.post(f"{self.base_url}/classify/main", json=payload)
        return response.json()
    
    def classify_subcategory(self, image_path: str, main_category: str, top_n: int = 5):
        """
        Classify into subcategory within a main category.
        
        Args:
            image_path: Path to image file
            main_category: Main category name
            top_n: Number of top predictions
            
        Returns:
            Dictionary with subcategory results
        """
        payload = {
            "image_path": image_path,
            "main_category": main_category,
            "top_n": top_n
        }
        response = requests.post(f"{self.base_url}/classify/subcategory", json=payload)
        return response.json()
    
    def classify_batch(self, image_paths: list, top_n: int = 5):
        """
        Classify multiple images in batch.
        
        Args:
            image_paths: List of image file paths
            top_n: Number of top predictions per image
            
        Returns:
            Dictionary with batch results
        """
        payload = {
            "image_paths": image_paths,
            "top_n": top_n
        }
        response = requests.post(f"{self.base_url}/classify/batch", json=payload)
        return response.json()
    
    def classify_upload(self, image_path: str, top_n: int = 5):
        """
        Upload and classify an image file.
        
        Args:
            image_path: Path to image file
            top_n: Number of top predictions
            
        Returns:
            Dictionary with classification results
        """
        with open(image_path, 'rb') as f:
            files = {'file': (Path(image_path).name, f, 'image/jpeg')}
            params = {'top_n': top_n}
            response = requests.post(f"{self.base_url}/classify/upload", files=files, params=params)
        return response.json()
    
    def classify_base64(self, image_path: str, top_n: int = 5):
        """
        Classify a base64-encoded image.
        
        Args:
            image_path: Path to image file
            top_n: Number of top predictions
            
        Returns:
            Dictionary with classification results
        """
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        payload = {
            "image_data": image_data,
            "top_n": top_n
        }
        response = requests.post(f"{self.base_url}/classify/base64", json=payload)
        return response.json()


def example_basic_usage():
    """Example: Basic classification."""
    print("\n" + "="*70)
    print("Example 1: Basic Classification")
    print("="*70)
    
    client = UniversalCLIPClient()
    
    # Check health
    health = client.health_check()
    print(f"Server Status: {health['status']}")
    print(f"Device: {health['device_name']}")
    
    # Classify an image
    image_path = "test_images_universal/electronics/smartphone.jpg"
    result = client.classify(image_path, top_n=5)
    
    print(f"\n📊 Classification Results:")
    for i, item in enumerate(result['results'], 1):
        print(f"  {i}. {item['class_name']}: {item['confidence']:.2%}")


def example_main_category():
    """Example: Main category classification."""
    print("\n" + "="*70)
    print("Example 2: Main Category Classification")
    print("="*70)
    
    client = UniversalCLIPClient()
    
    image_path = "test_images_universal/sports/basketball.jpg"
    result = client.classify_main(image_path)
    
    print(f"\n📊 Main Categories:")
    for i, item in enumerate(result['results'], 1):
        print(f"  {i}. {item['class_name']}: {item['confidence']:.2%}")


def example_subcategory():
    """Example: Subcategory classification."""
    print("\n" + "="*70)
    print("Example 3: Subcategory Classification")
    print("="*70)
    
    client = UniversalCLIPClient()
    
    # First, get available subcategories
    categories = client.get_subcategories("electronics")
    print(f"Electronics subcategories: {categories['count']}")
    print(f"Examples: {', '.join(categories['subcategories'][:10])}...")
    
    # Classify within electronics
    image_path = "test_images_universal/electronics/laptop.jpg"
    result = client.classify_subcategory(image_path, "electronics", top_n=5)
    
    print(f"\n📊 Electronics Subcategories:")
    for i, item in enumerate(result['results'], 1):
        print(f"  {i}. {item['class_name']}: {item['confidence']:.2%}")


def example_batch():
    """Example: Batch classification."""
    print("\n" + "="*70)
    print("Example 4: Batch Classification")
    print("="*70)
    
    client = UniversalCLIPClient()
    
    # Collect multiple images
    test_dir = Path("test_images_universal")
    image_paths = []
    
    for category in ["electronics", "clothing", "sports"]:
        cat_dir = test_dir / category
        if cat_dir.exists():
            image_paths.extend([str(p) for p in cat_dir.glob("*.jpg")[:1]])
    
    # Classify in batch
    result = client.classify_batch(image_paths, top_n=3)
    
    print(f"\n📊 Batch Results ({len(result['results'])} images):")
    for item in result['results']:
        if item['status'] == 'success':
            img_name = Path(item['image_path']).name
            main_cat = item['main_category']
            top_class = item['classifications'][0]
            print(f"\n  📷 {img_name}")
            print(f"     Main: {main_cat} ({item['main_category_confidence']:.2%})")
            print(f"     Sub: {top_class['class_name']} ({top_class['confidence']:.2%})")


def example_upload():
    """Example: File upload."""
    print("\n" + "="*70)
    print("Example 5: File Upload")
    print("="*70)
    
    client = UniversalCLIPClient()
    
    image_path = "test_images_universal/clothing/tshirt.jpg"
    result = client.classify_upload(image_path, top_n=5)
    
    print(f"\n📊 Upload Results:")
    for i, item in enumerate(result['results'], 1):
        print(f"  {i}. {item['class_name']}: {item['confidence']:.2%}")


def example_categories():
    """Example: List all categories."""
    print("\n" + "="*70)
    print("Example 6: List Categories")
    print("="*70)
    
    client = UniversalCLIPClient()
    
    # Get all categories
    categories = client.get_categories()
    
    print(f"\nMain Categories ({categories['total_main']}):")
    for cat in categories['main_categories']:
        sub_count = len(categories['subcategories'][cat])
        print(f"  • {cat}: {sub_count} subcategories")
    
    print(f"\nTotal Subcategories: {categories['total_subcategories']}")


def example_simple_api():
    """Example: Simple direct API calls."""
    print("\n" + "="*70)
    print("Example 7: Simple API Calls (No Client)")
    print("="*70)
    
    base_url = "http://localhost:8000"
    
    # Health check
    response = requests.get(f"{base_url}/health")
    print(f"Health: {response.json()}")
    
    # Classify image
    payload = {
        "image_path": "test_images_universal/food/pizza.jpg",
        "top_n": 3
    }
    response = requests.post(f"{base_url}/classify", json=payload)
    result = response.json()
    
    print(f"\nTop Predictions:")
    for item in result['results']:
        print(f"  • {item['class_name']}: {item['confidence']:.2%}")


def main():
    """Run all examples."""
    print("\n" + "="*70)
    print("🎓 UNIVERSAL CLIP CLIENT EXAMPLES")
    print("="*70)
    print("\nMake sure the server is running:")
    print("  python universal_mcp_server.py")
    print("="*70)
    
    try:
        # Check if server is running
        client = UniversalCLIPClient()
        client.health_check()
        
        # Run examples
        example_basic_usage()
        example_main_category()
        example_subcategory()
        example_batch()
        example_upload()
        example_categories()
        example_simple_api()
        
        print("\n" + "="*70)
        print("✅ All examples completed!")
        print("="*70)
        
    except requests.exceptions.RequestException:
        print("\n❌ ERROR: Server is not running!")
        print("\nStart the server first:")
        print("  python universal_mcp_server.py")


if __name__ == "__main__":
    main()
