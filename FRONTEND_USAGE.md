# 🎨 Frontend Usage Guide

## ✅ Your Frontend is Ready!

I've created a complete web interface for your CLIP classifier that returns JSON responses.

---

## 🚀 How to Use

### 1. **Start the Server** (if not already running)

Open PowerShell and run:
```powershell
cd "d:\clip implement"
& "D:\clip implement\.venv\Scripts\python.exe" universal_mcp_server.py
```

Wait for it to load (takes 10-20 seconds):
```
======================================================================
🚀 Starting Universal CLIP Classification MCP Server
======================================================================
✅ Classifier loaded successfully!
💻 Device: CPU - CPU
📋 Main categories: 6
📋 Total subcategories: 131
🌐 Frontend available at: http://localhost:8000
📚 API docs at: http://localhost:8000/docs
======================================================================
```

### 2. **Open the Frontend**

The browser should open automatically, or visit:
```
http://localhost:8000
```

### 3. **Upload and Classify**

1. **Upload Image**: Click the upload area or drag & drop an image
2. **Set Results**: Choose how many predictions you want (1-20)
3. **Click "Classify"**: Wait a few seconds
4. **View Results**: See classifications with confidence scores
5. **Copy JSON**: Click "Copy JSON" button to get the response

---

## 📊 JSON Response Format

The system returns JSON in this format:

```json
{
  "status": "success",
  "results": [
    {
      "class_name": "smartphone",
      "confidence": 0.8523
    },
    {
      "class_name": "mobile phone",
      "confidence": 0.7821
    },
    {
      "class_name": "tablet",
      "confidence": 0.1245
    }
  ],
  "predicted_category": "smartphone",
  "confidence": 0.8523,
  "main_category": "electronics",
  "main_category_confidence": 0.9234
}
```

---

## ✨ Features

### Visual Interface
✅ **Drag & Drop** - Drag images directly onto upload area
✅ **Live Preview** - See your image before classification  
✅ **Progress Indicator** - Loading animation during classification
✅ **Results Display** - Color-coded medals (🥇🥈🥉) for top 3
✅ **Confidence Bars** - Visual confidence percentages

### JSON Output
✅ **Pretty Formatted** - Easy-to-read JSON with syntax highlighting
✅ **One-Click Copy** - Copy entire JSON response to clipboard
✅ **Complete Data** - Includes all classifications and metadata

### Error Handling
✅ **Server Status** - Shows if server is online/offline
✅ **File Validation** - Checks file type and size
✅ **Clear Errors** - User-friendly error messages

---

## 🎯 What You Can Classify

### 6 Main Categories
1. **👔 Clothing** (24 items) - shirts, pants, shoes, jackets, etc.
2. **📱 Electronics** (23 items) - phones, laptops, tablets, etc.
3. **⚽ Sports** (20 items) - balls, rackets, equipment, etc.
4. **🔧 Tools** (18 items) - hammers, drills, wrenches, etc.
5. **🚗 Auto Parts** (18 items) - tires, batteries, parts, etc.
6. **🍕 Food** (28 items) - pizza, burgers, fruits, etc.

**Total: 131 subcategories**

---

## 💻 Using the API Programmatically

### Python Example
```python
import requests

# Upload and classify
with open('image.jpg', 'rb') as f:
    files = {'file': f}
    data = {'top_n': 5}
    response = requests.post(
        'http://localhost:8000/classify/upload',
        files=files,
        data=data
    )

result = response.json()
print(result)
```

### JavaScript Example
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('top_n', 5);

const response = await fetch('http://localhost:8000/classify/upload', {
    method: 'POST',
    body: formData
});

const data = await response.json();
console.log(data.results);
```

### cURL Example
```bash
curl -X POST http://localhost:8000/classify/upload \
  -F "file=@image.jpg" \
  -F "top_n=5"
```

---

## 🔧 Troubleshooting

### Server Not Starting?
**Problem**: Server won't start or crashes
**Solution**: 
```powershell
# Make sure all dependencies are installed
& "D:\clip implement\.venv\Scripts\pip.exe" install fastapi uvicorn python-multipart

# Try starting again
& "D:\clip implement\.venv\Scripts\python.exe" universal_mcp_server.py
```

### "Cannot connect to server"?
**Problem**: Frontend shows server offline
**Solution**: 
1. Make sure the server is running (check PowerShell window)
2. Wait 10-20 seconds for CLIP model to load
3. Refresh the browser page

### "File must be an image"?
**Problem**: Upload rejected
**Solution**: Only JPG, PNG, and WebP images are supported

### Slow Classification?
**Problem**: Takes too long to classify
**Solution**: 
- First classification is always slower (model loading)
- Subsequent classifications are faster
- CPU mode is slow (~1-2 seconds per image)
- Consider reducing top_n to 3 for faster results

---

## 📸 Test Images Available

You have test images already downloaded in:
```
d:\clip implement\test_images_universal\
├── clothing/     (tshirt.jpg, sneakers.jpg)
├── electronics/  (smartphone.jpg, laptop.jpg)
├── sports/       (basketball.jpg, tennis_racket.jpg)
├── tools/        (hammer.jpg, drill.jpg)
├── autoparts/    (car_tire.jpg)
└── food/         (pizza.jpg, burger.jpg)
```

Use these to test the interface!

---

## 🎉 Quick Start Steps

1. **Start Server**:
   ```powershell
   & "D:\clip implement\.venv\Scripts\python.exe" universal_mcp_server.py
   ```

2. **Open Browser**: http://localhost:8000

3. **Upload Test Image**:
   - Use: `test_images_universal/food/pizza.jpg`

4. **Click Classify** and watch the magic! ✨

5. **Copy JSON** response for your application

---

## 📚 Additional Resources

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Categories List**: http://localhost:8000/categories

---

## ✅ What You Have

✅ **Beautiful Web Interface** - Professional, responsive design
✅ **JSON API** - Complete REST API with all endpoints
✅ **6 Categories** - clothing, electronics, sports, tools, autoparts, food
✅ **131 Subcategories** - Detailed classification
✅ **Drag & Drop Upload** - Easy image upload
✅ **Real-time Classification** - Fast AI-powered results
✅ **One-Click JSON Copy** - Easy integration
✅ **Test Images** - 11 sample images included

**Everything is ready to use!** 🚀
