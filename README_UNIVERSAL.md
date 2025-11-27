# Universal CLIP Classifier

Multi-category image classification system using OpenAI's CLIP model. Supports 6 main categories with 60+ subcategories, powered by a FastAPI MCP server with JSON API.

## 🎯 Features

- **Zero-shot classification** - No training required
- **6 main categories**: Clothing, Electronics, Sports, Tools, Auto Parts, Food
- **60+ subcategories** for detailed classification
- **Hierarchical classification** - Detect main category → subcategory
- **Hardware acceleration** - Supports Apple Silicon (MPS), NVIDIA CUDA, and CPU
- **RESTful API** - FastAPI server with JSON responses
- **Multiple input methods** - File path, upload, base64
- **Batch processing** - Classify multiple images at once

## 📦 Categories

### Main Categories
- **Clothing** (24 items): t-shirt, shirt, pants, jeans, jacket, dress, shoes, sneakers, boots, hat, sunglasses, handbag, etc.
- **Electronics** (23 items): smartphone, laptop, tablet, smartwatch, headphones, camera, monitor, keyboard, mouse, etc.
- **Sports** (20 items): basketball, soccer ball, tennis racket, baseball bat, bicycle, helmet, running shoes, yoga mat, etc.
- **Tools** (18 items): hammer, screwdriver, wrench, drill, saw, measuring tape, toolbox, ladder, etc.
- **Auto Parts** (18 items): tire, wheel, car battery, spark plug, brake pad, headlight, mirror, bumper, etc.
- **Food** (28 items): pizza, burger, sandwich, pasta, salad, sushi, chicken, steak, fruits, cake, coffee, etc.

## 🚀 Quick Start

### 1. Installation

```powershell
# Create virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install torch torchvision
pip install git+https://github.com/openai/CLIP.git
pip install fastapi uvicorn pillow requests
```

### 2. Test the Classifier

```powershell
# Download test images and run classification tests
python test_universal_classifier.py
```

Expected output:
- Downloads 12 test images (2 per category)
- Tests main category classification
- Tests hierarchical classification (main + subcategory)
- Shows accuracy metrics

### 3. Start the MCP Server

```powershell
# Start server on http://localhost:8000
python universal_mcp_server.py
```

Server endpoints:
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health
- Categories: http://localhost:8000/categories

### 4. Test the API

```powershell
# Run API tests (in a new terminal)
python test_universal_mcp.py
```

This tests all API endpoints:
- Health check
- Get categories
- Classify image (hierarchical)
- Main category classification
- Subcategory classification
- Batch processing
- File upload
- Base64 encoding

## 📚 Usage Examples

### Python Library Usage

```python
from universal_classifier import UniversalClassifier

# Initialize classifier
classifier = UniversalClassifier()

# 1. Hierarchical classification (main + subcategory)
result = classifier.classify("image.jpg", mode="hierarchical")
print(f"Main: {result['main_category']}")
print(f"Sub: {result['subcategory']}")
print(f"Confidence: {result['subcategory_confidence']:.2%}")

# 2. Main category only
result = classifier.classify("image.jpg", mode="main_only")
print(f"Category: {result['predicted_category']}")

# 3. Subcategory within known category
result = classifier.classify(
    "image.jpg",
    mode="sub_only",
    main_category="electronics"
)
print(f"Electronics type: {result['predicted_category']}")

# 4. Batch processing
results = classifier.classify_batch(
    ["img1.jpg", "img2.jpg", "img3.jpg"],
    mode="hierarchical"
)
for r in results:
    print(f"{r['image_path']}: {r['subcategory']}")
```

### API Client Usage

```python
from universal_client_examples import UniversalCLIPClient

# Initialize client
client = UniversalCLIPClient("http://localhost:8000")

# Classify an image
result = client.classify("image.jpg", top_n=5)
for item in result['results']:
    print(f"{item['class_name']}: {item['confidence']:.2%}")

# Get available categories
categories = client.get_categories()
print(f"Main categories: {categories['main_categories']}")

# Batch classify
results = client.classify_batch(["img1.jpg", "img2.jpg"])
```

### Direct API Calls

```python
import requests

# Classify image
response = requests.post(
    "http://localhost:8000/classify",
    json={"image_path": "image.jpg", "top_n": 5}
)
result = response.json()

# Response format:
# {
#   "results": [
#     {"class_name": "smartphone", "confidence": 0.85},
#     {"class_name": "mobile phone", "confidence": 0.78},
#     {"class_name": "tablet", "confidence": 0.12}
#   ]
# }
```

### cURL Examples

```bash
# Health check
curl http://localhost:8000/health

# Get categories
curl http://localhost:8000/categories

# Classify image
curl -X POST http://localhost:8000/classify \
  -H "Content-Type: application/json" \
  -d '{"image_path": "test_images_universal/electronics/smartphone.jpg", "top_n": 5}'

# Upload and classify
curl -X POST http://localhost:8000/classify/upload \
  -F "file=@image.jpg" \
  -F "top_n=5"
```

## 🔧 API Reference

### Endpoints

#### `GET /health`
Health check
```json
{
  "status": "healthy",
  "device": "cuda",
  "device_name": "NVIDIA GeForce RTX 3080"
}
```

#### `GET /categories`
List all categories
```json
{
  "main_categories": ["clothing", "electronics", "sports", "tools", "autoparts", "food"],
  "subcategories": {...},
  "total_main": 6,
  "total_subcategories": 131
}
```

#### `POST /classify`
Hierarchical classification (main + subcategory)
```json
// Request
{
  "image_path": "image.jpg",
  "top_n": 5
}

// Response
{
  "results": [
    {"class_name": "smartphone", "confidence": 0.85},
    {"class_name": "mobile phone", "confidence": 0.78},
    {"class_name": "tablet", "confidence": 0.12}
  ]
}
```

#### `POST /classify/main`
Main category only
```json
// Request
{
  "image_path": "image.jpg",
  "top_n": 3
}

// Response
{
  "results": [
    {"class_name": "electronics", "confidence": 0.92},
    {"class_name": "tools", "confidence": 0.05},
    {"class_name": "sports", "confidence": 0.02}
  ]
}
```

#### `POST /classify/subcategory`
Subcategory within main category
```json
// Request
{
  "image_path": "image.jpg",
  "main_category": "electronics",
  "top_n": 5
}

// Response
{
  "results": [
    {"class_name": "smartphone", "confidence": 0.85},
    {"class_name": "laptop computer", "confidence": 0.10},
    {"class_name": "tablet", "confidence": 0.03}
  ]
}
```

#### `POST /classify/batch`
Batch classification
```json
// Request
{
  "image_paths": ["img1.jpg", "img2.jpg"],
  "top_n": 3
}

// Response
{
  "results": [
    {
      "image_path": "img1.jpg",
      "main_category": "electronics",
      "main_category_confidence": 0.92,
      "classifications": [
        {"class_name": "smartphone", "confidence": 0.85},
        {"class_name": "tablet", "confidence": 0.10}
      ],
      "status": "success"
    }
  ]
}
```

#### `POST /classify/upload`
Upload file
- Form data: `file` (image file)
- Query param: `top_n` (default: 5)

#### `POST /classify/base64`
Base64 encoded image
```json
{
  "image_data": "base64_encoded_string",
  "top_n": 5
}
```

## ⚡ Performance

### Device Support

The classifier automatically detects the best available device:

- **NVIDIA GPU (CUDA)**: ~0.02-0.05s per image
- **Apple Silicon (MPS)**: ~0.08-0.15s per image
- **CPU**: ~0.5-1.0s per image

### Accuracy

Based on test results with 12 images (2 per category):

- **Main Category Classification**: ~90-100%
- **Subcategory Classification**: ~70-90%

Note: Accuracy varies by category complexity and image quality.

## 📁 Project Structure

```
d:\clip implement\
├── universal_classifier.py          # Main classifier class
├── universal_mcp_server.py          # FastAPI MCP server
├── universal_client_examples.py     # Client usage examples
├── test_universal_classifier.py     # Classifier tests
├── test_universal_mcp.py           # API tests
└── test_images_universal/          # Downloaded test images
    ├── clothing/
    ├── electronics/
    ├── sports/
    ├── tools/
    ├── autoparts/
    └── food/
```

## 🎯 Classification Modes

### 1. Hierarchical Mode (Recommended)
First detects main category, then subcategory within that category.

```python
result = classifier.classify("image.jpg", mode="hierarchical")
# Returns: main_category, subcategory, confidences
```

**Pros**: Most accurate for subcategory
**Cons**: Slower (2 classification steps)

### 2. Main Category Only
Only detects the main category (clothing, electronics, etc.)

```python
result = classifier.classify("image.jpg", mode="main_only")
# Returns: predicted_category, confidence
```

**Pros**: Fastest, good for filtering
**Cons**: No detailed subcategory

### 3. Subcategory Only
Classifies within a known main category

```python
result = classifier.classify(
    "image.jpg",
    mode="sub_only",
    main_category="electronics"
)
# Returns: predicted_category within electronics
```

**Pros**: Fast when main category known
**Cons**: Requires knowing main category first

### 4. Custom Categories
Use your own category list

```python
result = classifier.classify(
    "image.jpg",
    mode="custom",
    custom_categories=["iPhone", "Samsung Galaxy", "Google Pixel"]
)
```

## 🔍 Known Limitations

1. **Visually similar objects**: May confuse hammer/wrench, smartphone/tablet
2. **Text reading**: Cannot read text in images
3. **Counting**: Cannot count objects (e.g., "3 apples")
4. **Spatial relationships**: Cannot understand "left/right/above/below"
5. **Fine-grained details**: Struggles with specific brands/models
6. **Occluded objects**: Accuracy drops with partial visibility
7. **Multiple objects**: Designed for single-object images

## 🛠️ Troubleshooting

### Server won't start
```powershell
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Start on different port
python universal_mcp_server.py --port 8001
```

### Slow performance
```python
# Check device being used
classifier = UniversalClassifier()
print(classifier.get_device_info())

# Force CPU (if GPU causing issues)
import os
os.environ['CUDA_VISIBLE_DEVICES'] = ''
```

### Out of memory
```python
# Reduce batch size
results = classifier.classify_batch(images[:5])  # Process in smaller batches

# Or use CPU
os.environ['CUDA_VISIBLE_DEVICES'] = ''
```

### Import errors
```powershell
# Reinstall CLIP
pip uninstall clip
pip install git+https://github.com/openai/CLIP.git

# Check Python version (3.8+)
python --version
```

## 📝 License

This project uses OpenAI's CLIP model, which is released under the MIT License.

## 🙏 Acknowledgments

- OpenAI CLIP: https://github.com/openai/CLIP
- Paper: "Learning Transferable Visual Models From Natural Language Supervision"

## 📧 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the examples in `universal_client_examples.py`
3. Test with `test_universal_classifier.py` and `test_universal_mcp.py`
