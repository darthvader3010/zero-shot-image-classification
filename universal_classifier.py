"""
Universal CLIP Classifier
=========================
Multi-category image classifier supporting:
- Clothing (13 items)
- Electronics (8 items)
- Sports (10 items)
- Tools (10 items)
- Auto Parts (10 items)
- Food (12 items)

Features:
- Zero-shot classification (no training needed)
- Apple Silicon (MPS), CUDA, and CPU support
- Batch processing
- Hierarchical classification (category → subcategory)
- JSON-ready results
"""

import torch
import clip
from PIL import Image
from pathlib import Path
from typing import List, Dict, Optional, Union
import time


class UniversalClassifier:
    """
    Universal CLIP classifier for multiple product categories.
    
    Supports hierarchical classification:
    1. Main category (clothes, electronics, sports, tools, autoparts, food)
    2. Subcategory within the detected category
    """
    
    # Main categories
    MAIN_CATEGORIES = {
        "clothing": "clothing items and fashion",
        "electronics": "electronic devices and gadgets",
        "sports": "sports equipment and gear",
        "tools": "hardware tools and equipment",
        "autoparts": "automotive parts and accessories",
        "food": "food and beverages"
    }
    
    # Subcategories for each main category
    SUBCATEGORIES = {
        "clothing": [
            "t-shirt",
            "shirt",
            "pants",
            "jeans",
            "jacket",
            "coat",
            "dress",
            "skirt",
            "shoes",
            "sneakers",
            "boots",
            "sandals",
            "hat",
            "cap",
            "sunglasses",
            "handbag",
            "backpack",
            "belt",
            "tie",
            "scarf",
            "gloves",
            "socks",
            "sweater",
            "hoodie"
        ],
        "electronics": [
            "smartphone",
            "mobile phone",
            "laptop computer",
            "desktop computer",
            "tablet",
            "smartwatch",
            "fitness tracker",
            "headphones",
            "earbuds",
            "speaker",
            "bluetooth speaker",
            "camera",
            "digital camera",
            "television",
            "monitor",
            "keyboard",
            "computer mouse",
            "gaming console",
            "drone",
            "power bank",
            "charger",
            "USB cable",
            "router"
        ],
        "sports": [
            "basketball",
            "soccer ball",
            "football",
            "tennis ball",
            "tennis racket",
            "baseball bat",
            "baseball glove",
            "golf club",
            "hockey stick",
            "skateboard",
            "bicycle",
            "bike helmet",
            "running shoes",
            "gym dumbbell",
            "yoga mat",
            "boxing gloves",
            "swimming goggles",
            "water bottle",
            "sports bag",
            "gym bag"
        ],
        "tools": [
            "hammer",
            "screwdriver",
            "wrench",
            "pliers",
            "drill",
            "power drill",
            "saw",
            "handsaw",
            "measuring tape",
            "level tool",
            "chisel",
            "utility knife",
            "toolbox",
            "ladder",
            "paint brush",
            "roller",
            "sandpaper",
            "clamp"
        ],
        "autoparts": [
            "car tire",
            "wheel",
            "car battery",
            "spark plug",
            "oil filter",
            "air filter",
            "brake pad",
            "windshield wiper",
            "car headlight",
            "side mirror",
            "car bumper",
            "exhaust pipe",
            "radiator",
            "alternator",
            "starter motor",
            "fuel pump",
            "car jack",
            "jumper cables"
        ],
        "food": [
            "pizza",
            "burger",
            "sandwich",
            "hot dog",
            "pasta",
            "salad",
            "soup",
            "sushi",
            "rice",
            "noodles",
            "chicken",
            "steak",
            "fish",
            "shrimp",
            "apple",
            "banana",
            "orange",
            "strawberry",
            "bread",
            "cake",
            "cookie",
            "donut",
            "ice cream",
            "coffee",
            "tea",
            "juice",
            "soda",
            "water bottle"
        ]
    }
    
    def __init__(self, model_name: str = "ViT-B/32"):
        """
        Initialize the universal classifier.
        
        Args:
            model_name: CLIP model to use (default: ViT-B/32)
        """
        print("\n" + "="*70)
        print("🚀 Initializing Universal CLIP Classifier")
        print("="*70)
        
        # Detect best available device
        if torch.cuda.is_available():
            self.device = "cuda"
            device_name = torch.cuda.get_device_name(0)
            print(f"🎮 Using NVIDIA GPU: {device_name}")
        elif torch.backends.mps.is_available():
            self.device = "mps"
            print(f"🍎 Using Apple Silicon GPU (MPS)")
        else:
            self.device = "cpu"
            print(f"💻 Using CPU")
        
        # Load CLIP model
        print(f"📦 Loading {model_name} model...")
        self.model, self.preprocess = clip.load(model_name, device=self.device)
        self.model.eval()
        
        print(f"✅ Model loaded successfully!")
        print(f"📋 Main categories: {len(self.MAIN_CATEGORIES)}")
        print(f"📦 Total subcategories: {sum(len(v) for v in self.SUBCATEGORIES.values())}")
        print("="*70 + "\n")
    
    def get_device_info(self) -> Dict[str, str]:
        """Get information about the device being used."""
        if self.device == "cuda":
            return {
                "device": "cuda",
                "device_name": torch.cuda.get_device_name(0)
            }
        elif self.device == "mps":
            return {
                "device": "mps",
                "device_name": "Apple Silicon GPU"
            }
        else:
            return {
                "device": "cpu",
                "device_name": "CPU"
            }
    
    def _classify_with_categories(
        self,
        image_path: Union[str, Path],
        categories: List[str],
        top_n: int = 3
    ) -> Dict:
        """
        Internal method to classify image with given categories.
        
        Args:
            image_path: Path to image file
            categories: List of category names
            top_n: Number of top predictions to return
            
        Returns:
            Dictionary with classification results
        """
        # Load and preprocess image
        image = Image.open(image_path).convert('RGB')
        image_input = self.preprocess(image).unsqueeze(0).to(self.device)
        
        # Prepare text prompts
        text_prompts = [f"a photo of a {category}" for category in categories]
        text_inputs = clip.tokenize(text_prompts).to(self.device)
        
        # Calculate features
        with torch.no_grad():
            image_features = self.model.encode_image(image_input)
            text_features = self.model.encode_text(text_inputs)
            
            # Normalize
            image_features /= image_features.norm(dim=-1, keepdim=True)
            text_features /= text_features.norm(dim=-1, keepdim=True)
            
            # Calculate similarity
            similarity = (100.0 * image_features @ text_features.T).softmax(dim=-1)
            probs = similarity.cpu().numpy()[0]
        
        # Get top N predictions
        top_indices = probs.argsort()[-top_n:][::-1]
        top_predictions = [
            (categories[i], float(probs[i])) for i in top_indices
        ]
        
        return {
            'predicted_category': top_predictions[0][0],
            'confidence': top_predictions[0][1],
            f'top_{top_n}': top_predictions,
            'all_scores': {cat: float(probs[i]) for i, cat in enumerate(categories)}
        }
    
    def classify_main_category(
        self,
        image_path: Union[str, Path]
    ) -> Dict:
        """
        Classify image into main category (clothing, electronics, sports, etc.).
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with main category classification
        """
        categories = list(self.MAIN_CATEGORIES.keys())
        result = self._classify_with_categories(image_path, categories, top_n=3)
        result['classification_type'] = 'main_category'
        return result
    
    def classify_subcategory(
        self,
        image_path: Union[str, Path],
        main_category: str,
        top_n: int = 5
    ) -> Dict:
        """
        Classify image into subcategory within a main category.
        
        Args:
            image_path: Path to image file
            main_category: Main category name
            top_n: Number of top predictions
            
        Returns:
            Dictionary with subcategory classification
        """
        if main_category not in self.SUBCATEGORIES:
            raise ValueError(f"Unknown category: {main_category}. Must be one of {list(self.SUBCATEGORIES.keys())}")
        
        subcategories = self.SUBCATEGORIES[main_category]
        result = self._classify_with_categories(image_path, subcategories, top_n=top_n)
        result['classification_type'] = 'subcategory'
        result['main_category'] = main_category
        return result
    
    def classify_hierarchical(
        self,
        image_path: Union[str, Path],
        top_n: int = 5
    ) -> Dict:
        """
        Hierarchical classification: First detect main category, then subcategory.
        
        Args:
            image_path: Path to image file
            top_n: Number of top subcategory predictions
            
        Returns:
            Dictionary with complete classification results
        """
        # Step 1: Classify main category
        main_result = self.classify_main_category(image_path)
        
        # Step 2: Classify subcategory within detected main category
        sub_result = self.classify_subcategory(
            image_path,
            main_result['predicted_category'],
            top_n=top_n
        )
        
        return {
            'main_category': main_result['predicted_category'],
            'main_category_confidence': main_result['confidence'],
            'subcategory': sub_result['predicted_category'],
            'subcategory_confidence': sub_result['confidence'],
            'top_subcategories': sub_result[f'top_{top_n}'],
            'classification_type': 'hierarchical'
        }
    
    def classify(
        self,
        image_path: Union[str, Path],
        mode: str = "hierarchical",
        main_category: Optional[str] = None,
        custom_categories: Optional[List[str]] = None,
        top_n: int = 5
    ) -> Dict:
        """
        Flexible classification with multiple modes.
        
        Args:
            image_path: Path to image file
            mode: Classification mode - "hierarchical", "main_only", "sub_only", or "custom"
            main_category: Main category (required for "sub_only" mode)
            custom_categories: Custom category list (for "custom" mode)
            top_n: Number of top predictions
            
        Returns:
            Dictionary with classification results
        """
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        if mode == "hierarchical":
            return self.classify_hierarchical(image_path, top_n=top_n)
        
        elif mode == "main_only":
            return self.classify_main_category(image_path)
        
        elif mode == "sub_only":
            if not main_category:
                raise ValueError("main_category required for sub_only mode")
            return self.classify_subcategory(image_path, main_category, top_n=top_n)
        
        elif mode == "custom":
            if not custom_categories:
                raise ValueError("custom_categories required for custom mode")
            return self._classify_with_categories(image_path, custom_categories, top_n=top_n)
        
        else:
            raise ValueError(f"Unknown mode: {mode}. Use 'hierarchical', 'main_only', 'sub_only', or 'custom'")
    
    def classify_batch(
        self,
        image_paths: List[Union[str, Path]],
        mode: str = "hierarchical",
        top_n: int = 5
    ) -> List[Dict]:
        """
        Classify multiple images in batch.
        
        Args:
            image_paths: List of image file paths
            mode: Classification mode
            top_n: Number of top predictions
            
        Returns:
            List of classification results
        """
        results = []
        
        for img_path in image_paths:
            try:
                result = self.classify(img_path, mode=mode, top_n=top_n)
                result['image_path'] = str(img_path)
                result['status'] = 'success'
                results.append(result)
            except Exception as e:
                results.append({
                    'image_path': str(img_path),
                    'status': 'error',
                    'error': str(e)
                })
        
        return results


def demo():
    """Demo the universal classifier."""
    print("\n" + "="*70)
    print("🎯 UNIVERSAL CLIP CLASSIFIER DEMO")
    print("="*70)
    
    # Initialize classifier
    classifier = UniversalClassifier()
    
    # Show available categories
    print("\n📋 Available Categories:")
    for main_cat, desc in classifier.MAIN_CATEGORIES.items():
        sub_count = len(classifier.SUBCATEGORIES[main_cat])
        print(f"  • {main_cat}: {desc} ({sub_count} subcategories)")
    
    print("\n" + "="*70)
    print("💡 Usage Examples:")
    print("="*70)
    print("""
# Hierarchical classification (recommended)
result = classifier.classify("image.jpg", mode="hierarchical")
print(f"Main: {result['main_category']}")
print(f"Sub: {result['subcategory']}")

# Main category only
result = classifier.classify("image.jpg", mode="main_only")
print(f"Category: {result['predicted_category']}")

# Subcategory within known category
result = classifier.classify("image.jpg", mode="sub_only", main_category="electronics")
print(f"Electronics type: {result['predicted_category']}")

# Custom categories
result = classifier.classify(
    "image.jpg",
    mode="custom",
    custom_categories=["smartphone", "laptop", "tablet"]
)

# Batch processing
results = classifier.classify_batch(["img1.jpg", "img2.jpg", "img3.jpg"])
    """)
    
    print("\n✅ Classifier ready to use!")


if __name__ == "__main__":
    demo()
