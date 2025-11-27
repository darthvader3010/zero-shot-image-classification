"""
Quick script to download a test image for the CLIP demo
"""

import urllib.request
from PIL import Image
import io

def download_test_image():
    """Download a sample image for testing."""
    print("📥 Downloading test image...")
    
    # Using a sample smartphone image from a free source
    # You can change this URL to test different objects
    urls = {
        "smartphone": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400",
        "laptop": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400",
        "cat": "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=400",
    }
    
    # Default to smartphone
    url = urls["smartphone"]
    
    try:
        # Download the image
        with urllib.request.urlopen(url) as response:
            image_data = response.read()
        
        # Open and save the image
        image = Image.open(io.BytesIO(image_data))
        image.save("test_image.jpg", "JPEG")
        
        print("✅ Test image downloaded successfully!")
        print("📸 Saved as: test_image.jpg")
        print(f"📐 Image size: {image.size}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to download image: {e}")
        print("\n💡 Alternative: Please manually place an image in this directory")
        print("   and name it 'test_image.jpg'")
        return False


if __name__ == "__main__":
    download_test_image()
