from fastapi import FastAPI, APIRouter, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
from contextlib import asynccontextmanager
from typing import Optional

# Import custom modules
from db import get_db
from models import get_embedder
from image_processing import get_image_processor

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Carpet AI Search System")
    
    # Initialize embedder (loads CLIP model)
    embedder = get_embedder()
    logger.info(f"Loaded CLIP model: {embedder.model_name} on {embedder.device}")
    
    # Initialize database
    db = get_db()
    logger.info("Connected to LanceDB")
    
    # Initialize image processor
    processor = get_image_processor()
    logger.info(f"Image upload directory: {processor.upload_dir}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")

# Create the main app
app = FastAPI(
    title="Carpet AI Search System",
    description="Semantic carpet search using CLIP and LanceDB",
    version="1.0.0",
    lifespan=lifespan
)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Mount static files for serving uploaded images
UPLOAD_DIR = Path("./uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(UPLOAD_DIR)), name="static")

# Health check endpoint
@api_router.get("/health")
async def health_check():
    embedder = get_embedder()
    return {
        "status": "healthy",
        "model": embedder.model_name,
        "device": embedder.device
    }

# Admin Upload Endpoint
@api_router.post("/upload")
async def upload_carpet(
    file: UploadFile = File(...),
    name: str = Form(...),
    category: str = Form(...),
    price: float = Form(...)
):
    """Upload and index a new carpet image"""
    db = get_db()
    processor = get_image_processor()
    embedder = get_embedder()
    
    try:
        # Read file content
        content = await file.read()
        
        # Validate file
        is_valid, error_msg = await processor.validate_file(file.filename, content)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Save image
        unique_id, file_path, metadata = await processor.save_image(file.filename, content)
        
        # Generate embedding
        image_embedding = embedder.embed_image(file_path)
        
        # Prepare record for database
        record = {
            "id": unique_id,
            "name": name,
            "category": category,
            "price": price,
            "filename": metadata["filename"],
            "image_path": metadata["image_path"],
            "upload_timestamp": metadata["upload_timestamp"],
            "image_width": metadata["image_width"],
            "image_height": metadata["image_height"],
            "file_size": metadata["file_size"],
            "vector": image_embedding.tolist()
        }
        
        # Add to database
        db.add_carpet(record)
        
        return {
            "status": "success",
            "id": unique_id,
            "message": "Carpet uploaded and indexed successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading carpet: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Text Search Endpoint
@api_router.post("/search")
async def search_carpets(
    text_query: Optional[str] = Form(None),
    image_query: Optional[UploadFile] = File(None)
):
    """Search for carpets by text description or image"""
    db = get_db()
    embedder = get_embedder()
    processor = get_image_processor()
    
    try:
        query_vector = None
        
        if image_query:
            # Image-based search
            content = await image_query.read()
            is_valid, error_msg = await processor.validate_file(image_query.filename, content)
            if not is_valid:
                raise HTTPException(status_code=400, detail=error_msg)
            
            query_vector = embedder.embed_image(content)
        elif text_query:
            # Text-based search
            query_vector = embedder.embed_text(text_query)
        else:
            raise HTTPException(status_code=400, detail="Provide either text_query or image_query")
        
        # Search database
        results = db.search_by_vector(query_vector.tolist(), limit=12)
        
        # Format results for frontend
        formatted_results = []
        for r in results:
            # Calculate similarity score (convert distance to similarity)
            distance = r.get("_distance", 0)
            similarity = max(0, 100 - (distance * 100))  # Convert to percentage
            
            formatted_results.append({
                "id": r.get("id"),
                "name": r.get("name"),
                "category": r.get("category"),
                "price": r.get("price"),
                "image_url": f"/static/{Path(r.get('image_path')).name}",
                "similarity": round(similarity, 1)
            })
        
        return formatted_results
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching carpets: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Get all carpets (for admin view)
@api_router.get("/carpets")
async def get_all_carpets():
    """Get all carpets in the database"""
    db = get_db()
    
    try:
        carpets = db.get_all_carpets()
        
        # Format results
        formatted = []
        for c in carpets:
            formatted.append({
                "id": c.get("id"),
                "name": c.get("name"),
                "category": c.get("category"),
                "price": c.get("price"),
                "image_url": f"/static/{Path(c.get('image_path')).name}"
            })
        
        return formatted
    except Exception as e:
        logger.error(f"Error getting carpets: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Include the router in the main app
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)
