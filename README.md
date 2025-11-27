# CLIP Subcategory Classification Demo 🎯

A working example demonstrating **Stage 2: CLIP-based subcategory classification** without any retraining.

## 🧠 What This Demo Does

This demo shows how to use OpenAI's CLIP model to classify cropped images (e.g., from YOLO output) into specific subcategories using **zero-shot learning** - no training required!

### Features:
- ✅ Load pretrained CLIP model (ViT-B/32)
- ✅ Define custom subcategories (text labels)
- ✅ Classify any image into subcategories
- ✅ Get confidence scores for all categories
- ✅ Works with cropped images from YOLO or any image

## 🚀 Quick Start

### 1. Installation

All dependencies are already installed:
- ✓ PyTorch & torchvision
- ✓ CLIP (from OpenAI GitHub)
- ✓ Supporting libraries (ftfy, regex, tqdm, Pillow)

### 2. Get a Test Image

You need an image to test with. You can:

**Option A: Download a test image**
```powershell
# Download a sample smartphone image
Invoke-WebRequest -Uri "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400" -OutFile "test_image.jpg"
```

**Option B: Use your own image**
- Take a photo with your phone
- Download any image from the web
- Use a cropped image from YOLO detection
- Just place it in the `d:\clip implement` directory and name it `test_image.jpg`

### 3. Run the Demo

```powershell
"D:/clip implement/.venv/Scripts/python.exe" clip_classifier_demo.py
```

## 📖 How It Works

### Example: Electronics Classification

```python
# Define your subcategories
categories = [
    "smartphone",
    "laptop computer",
    "tablet",
    "desktop computer",
    "smartwatch",
    "wireless earbuds"
]

# Classify the image
results = classify_image("test_image.jpg", categories, model, preprocess, device)

# Output:
# 🎯 Predicted Category: smartphone
# 💯 Confidence: 87.34%
```

### Built-in Category Sets

The demo includes three preset category sets:

1. **Electronics** (default)
   - smartphone, laptop, tablet, desktop, smartwatch, earbuds, mouse, keyboard

2. **Animals**
   - dog, cat, bird, fish, rabbit, horse, elephant, lion

3. **Vehicles**
   - car, truck, motorcycle, bicycle, bus, train, airplane, boat

### Custom Categories

You can easily define your own categories:

```python
# In clip_classifier_demo.py, modify the categories:
categories = ["apple", "banana", "orange", "grape", "watermelon"]
```

## 🎨 Example Output

```
============================================================
🚀 CLIP Subcategory Classification Demo
============================================================
Loading CLIP model on cuda...
✓ CLIP model loaded successfully!

============================================================
📸 Image: test_image.jpg
============================================================

🎯 Predicted Category: smartphone
💯 Confidence: 87.34%

📊 All Scores:
----------------------------------------
smartphone           ████████████████████████████████████████████ 87.34%
tablet               ████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ 8.92%
laptop computer      ██░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ 2.45%
smartwatch           █░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ 1.12%
```

## 🔧 Code Structure

```python
# Main classification function
def classify_image(image_path, categories, model, preprocess, device):
    # 1. Load and preprocess image
    image = Image.open(image_path)
    image_input = preprocess(image).unsqueeze(0)
    
    # 2. Create text prompts
    text_prompts = [f"a photo of a {category}" for category in categories]
    
    # 3. Encode image and text
    image_features = model.encode_image(image_input)
    text_features = model.encode_text(text_inputs)
    
    # 4. Calculate similarity scores
    similarity = (image_features @ text_features.T).softmax(dim=-1)
    
    return results
```

## 💡 Use Cases

This demo is perfect for:

1. **Post-YOLO Classification**: Take cropped detections from YOLO and classify them into specific subcategories
2. **Product Categorization**: Classify product images into specific types
3. **Visual Search**: Find the best matching category for any image
4. **Zero-shot Learning**: No training data needed - just define categories with text!

## 🎯 Integration with YOLO

To use this with YOLO detections:

```python
# After YOLO detection
for detection in yolo_results:
    # Crop the detected object
    cropped_image = crop_bbox(image, detection.bbox)
    cropped_image.save("temp_crop.jpg")
    
    # Classify with CLIP
    results = classify_image("temp_crop.jpg", categories, model, preprocess, device)
    print(f"Object: {results['predicted_category']} ({results['confidence']:.2%})")
```

## 📝 Customization Tips

### Better Prompts
For better accuracy, use more descriptive prompts:
```python
text_prompts = [
    "a photo of a modern smartphone with touchscreen",
    "a photo of a laptop computer",
    "a photo of a tablet device"
]
```

### Domain-Specific Categories
Define categories specific to your use case:
```python
# Food classification
categories = ["pizza", "burger", "sushi", "pasta", "salad"]

# Clothing classification  
categories = ["t-shirt", "jeans", "dress", "jacket", "shoes"]

# Medical imaging
categories = ["x-ray chest", "mri brain", "ct scan", "ultrasound"]
```

## 🔬 Technical Details

- **Model**: ViT-B/32 (Vision Transformer)
- **Framework**: PyTorch + CLIP
- **Device**: Automatically uses GPU (CUDA) if available, falls back to CPU
- **Method**: Zero-shot learning via image-text similarity
- **No Training Required**: Works out of the box!

## 📚 Next Steps

1. Try the demo with different images
2. Define your own custom categories
3. Integrate with YOLO for full detection + classification pipeline
4. Experiment with different prompt formats for better accuracy

---

**Note**: First run will download the CLIP model (~350MB). Subsequent runs will be much faster!
