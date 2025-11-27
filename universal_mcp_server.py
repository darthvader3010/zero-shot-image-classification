"""
Universal CLIP MCP Server
=========================
FastAPI server for multi-category image classification.

API Endpoints:
--------------
POST /classify
    - Classify image (hierarchical mode)
    - Body: {"image_path": "path/to/image.jpg"}
    - Returns: {"results": [{"class_name": "smartphone", "confidence": 0.85}, ...]}

POST /classify/main
    - Classify into main category only
    - Body: {"image_path": "path/to/image.jpg"}
    - Returns: {"results": [{"class_name": "electronics", "confidence": 0.92}, ...]}

POST /classify/subcategory
    - Classify into subcategory within known main category
    - Body: {"image_path": "path/to/image.jpg", "main_category": "electronics"}
    - Returns: {"results": [{"class_name": "smartphone", "confidence": 0.85}, ...]}

POST /classify/batch
    - Classify multiple images
    - Body: {"image_paths": ["img1.jpg", "img2.jpg"]}
    - Returns: {"results": [{"image_path": "...", "classifications": [...]}]}

POST /classify/upload
    - Upload and classify image file
    - Form data: file (image file)
    - Returns: {"results": [{"class_name": "smartphone", "confidence": 0.85}, ...]}

POST /classify/base64
    - Classify base64-encoded image
    - Body: {"image_data": "base64_string"}
    - Returns: {"results": [{"class_name": "smartphone", "confidence": 0.85}, ...]}

GET /categories
    - List all available categories
    - Returns: {"main_categories": [...], "subcategories": {...}}

GET /categories/{main_category}
    - List subcategories for a main category
    - Returns: {"main_category": "electronics", "subcategories": [...]}

GET /health
    - Health check endpoint
    - Returns: {"status": "healthy", "device": "cpu/cuda/mps"}
"""

from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import base64
from pathlib import Path
from PIL import Image
from io import BytesIO
import tempfile

from universal_classifier import UniversalClassifier

# Initialize FastAPI app
app = FastAPI(
    title="Universal CLIP MCP Server",
    description="Multi-category image classification API",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize classifier (lazy loading)
classifier = None


def get_classifier():
    """Get or initialize classifier (singleton pattern)."""
    global classifier
    if classifier is None:
        classifier = UniversalClassifier()
    return classifier


# Request/Response models
class ClassifyRequest(BaseModel):
    image_path: str
    top_n: Optional[int] = 5


class ClassifyMainRequest(BaseModel):
    image_path: str
    top_n: Optional[int] = 3


class ClassifySubcategoryRequest(BaseModel):
    image_path: str
    main_category: str
    top_n: Optional[int] = 5


class BatchClassifyRequest(BaseModel):
    image_paths: List[str]
    top_n: Optional[int] = 5


class Base64ClassifyRequest(BaseModel):
    image_data: str  # base64 encoded image
    top_n: Optional[int] = 5


class ClassificationResult(BaseModel):
    class_name: str
    confidence: float


class ClassifyResponse(BaseModel):
    results: List[ClassificationResult]


@app.on_event("startup")
async def startup_event():
    """Initialize classifier on startup."""
    print("\n🚀 Starting Universal CLIP MCP Server...")
    get_classifier()
    print("✅ Server ready!\n")


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the frontend HTML page."""
    html_file = Path("static/index.html")
    if html_file.exists():
        return FileResponse(html_file)
    else:
        return HTMLResponse("""
        <html>
            <head><title>Universal CLIP Classifier</title></head>
            <body style="font-family: Arial; padding: 50px; text-align: center;">
                <h1>🎨 Universal CLIP MCP Server</h1>
                <p>Frontend page not found. The HTML file should be at: static/index.html</p>
                <p>API Documentation: <a href="/docs">/docs</a></p>
            </body>
        </html>
        """)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    clf = get_classifier()
    device_info = clf.get_device_info()
    return {
        "status": "healthy",
        "device": device_info["device"],
        "device_name": device_info["device_name"]
    }


@app.get("/categories")
async def get_categories():
    """Get all available categories."""
    clf = get_classifier()
    return {
        "main_categories": list(clf.MAIN_CATEGORIES.keys()),
        "subcategories": {
            cat: clf.SUBCATEGORIES[cat] 
            for cat in clf.MAIN_CATEGORIES.keys()
        },
        "total_main": len(clf.MAIN_CATEGORIES),
        "total_subcategories": sum(len(v) for v in clf.SUBCATEGORIES.values())
    }


@app.get("/categories/{main_category}")
async def get_subcategories(main_category: str):
    """Get subcategories for a specific main category."""
    clf = get_classifier()
    
    if main_category not in clf.SUBCATEGORIES:
        raise HTTPException(
            status_code=404,
            detail=f"Category '{main_category}' not found. Available: {list(clf.MAIN_CATEGORIES.keys())}"
        )
    
    return {
        "main_category": main_category,
        "description": clf.MAIN_CATEGORIES[main_category],
        "subcategories": clf.SUBCATEGORIES[main_category],
        "count": len(clf.SUBCATEGORIES[main_category])
    }


@app.post("/classify", response_model=ClassifyResponse)
async def classify_image(request: ClassifyRequest):
    """
    Hierarchical classification: main category + subcategory.
    Returns array of classifications with confidence scores.
    """
    clf = get_classifier()
    
    # Check if image exists
    if not Path(request.image_path).exists():
        raise HTTPException(status_code=404, detail=f"Image not found: {request.image_path}")
    
    try:
        # Classify with hierarchical mode
        result = clf.classify(
            request.image_path,
            mode="hierarchical",
            top_n=request.top_n
        )
        
        # Format response as array
        results = [
            ClassificationResult(
                class_name=result['subcategory'],
                confidence=result['subcategory_confidence']
            )
        ]
        
        # Add top subcategories
        for cat, conf in result['top_subcategories'][1:]:  # Skip first (already included)
            results.append(ClassificationResult(
                class_name=cat,
                confidence=conf
            ))
        
        return ClassifyResponse(results=results)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/classify/main", response_model=ClassifyResponse)
async def classify_main_category(request: ClassifyMainRequest):
    """
    Classify into main category only (clothing, electronics, sports, etc.).
    Returns array of main category classifications.
    """
    clf = get_classifier()
    
    if not Path(request.image_path).exists():
        raise HTTPException(status_code=404, detail=f"Image not found: {request.image_path}")
    
    try:
        result = clf.classify(
            request.image_path,
            mode="main_only"
        )
        
        # Format as array
        results = []
        for cat, conf in result['top_3']:
            results.append(ClassificationResult(
                class_name=cat,
                confidence=conf
            ))
        
        return ClassifyResponse(results=results)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/classify/subcategory", response_model=ClassifyResponse)
async def classify_subcategory(request: ClassifySubcategoryRequest):
    """
    Classify into subcategory within a known main category.
    Returns array of subcategory classifications.
    """
    clf = get_classifier()
    
    if not Path(request.image_path).exists():
        raise HTTPException(status_code=404, detail=f"Image not found: {request.image_path}")
    
    if request.main_category not in clf.SUBCATEGORIES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid main_category: {request.main_category}. Must be one of {list(clf.MAIN_CATEGORIES.keys())}"
        )
    
    try:
        result = clf.classify(
            request.image_path,
            mode="sub_only",
            main_category=request.main_category,
            top_n=request.top_n
        )
        
        # Format as array
        results = []
        for cat, conf in result[f'top_{request.top_n}']:
            results.append(ClassificationResult(
                class_name=cat,
                confidence=conf
            ))
        
        return ClassifyResponse(results=results)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/classify/batch")
async def classify_batch(request: BatchClassifyRequest):
    """
    Classify multiple images in batch.
    Returns array of results, one per image.
    """
    clf = get_classifier()
    
    try:
        results = clf.classify_batch(
            request.image_paths,
            mode="hierarchical",
            top_n=request.top_n
        )
        
        # Format response
        batch_results = []
        for r in results:
            if r['status'] == 'success':
                classifications = [
                    {
                        "class_name": cat,
                        "confidence": conf
                    }
                    for cat, conf in r['top_subcategories']
                ]
                batch_results.append({
                    "image_path": r['image_path'],
                    "main_category": r['main_category'],
                    "main_category_confidence": r['main_category_confidence'],
                    "classifications": classifications,
                    "status": "success"
                })
            else:
                batch_results.append({
                    "image_path": r['image_path'],
                    "status": "error",
                    "error": r['error']
                })
        
        return {"results": batch_results}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/classify/upload")
async def classify_upload(file: UploadFile = File(...), top_n: int = Form(5)):
    """
    Upload and classify an image file.
    Returns JSON with array of classifications and confidence scores.
    """
    clf = get_classifier()
    
    # Validate file type
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        # Read image data
        image_data = await file.read()
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp:
            tmp.write(image_data)
            tmp_path = tmp.name
        
        # Classify
        result = clf.classify(
            tmp_path,
            mode="hierarchical",
            top_n=top_n
        )
        
        # Clean up temp file
        Path(tmp_path).unlink()
        
        # Format response - create array of detected classes
        detected_classes = []
        for cat, conf in result['top_subcategories']:
            detected_classes.append({
                "class_name": cat,
                "confidence": round(conf, 4)
            })
        
        return {
            "status": "success",
            "results": detected_classes,
            "predicted_category": result['subcategory'],
            "confidence": round(result['subcategory_confidence'], 4),
            "main_category": result['main_category'],
            "main_category_confidence": round(result['main_category_confidence'], 4)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/classify/base64", response_model=ClassifyResponse)
async def classify_base64(request: Base64ClassifyRequest):
    """
    Classify a base64-encoded image.
    Returns array of classifications.
    """
    clf = get_classifier()
    
    try:
        # Decode base64 image
        image_data = base64.b64decode(request.image_data)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp:
            tmp.write(image_data)
            tmp_path = tmp.name
        
        # Classify
        result = clf.classify(
            tmp_path,
            mode="hierarchical",
            top_n=request.top_n
        )
        
        # Clean up temp file
        Path(tmp_path).unlink()
        
        # Format response
        results = []
        for cat, conf in result['top_subcategories']:
            results.append(ClassificationResult(
                class_name=cat,
                confidence=conf
            ))
        
        return ClassifyResponse(results=results)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*70)
    print("🚀 Starting Universal CLIP MCP Server")
    print("="*70)
    print("📡 Server will be available at: http://localhost:8000")
    print("📚 API docs: http://localhost:8000/docs")
    print("🔍 Interactive API: http://localhost:8000/redoc")
    print("="*70 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
