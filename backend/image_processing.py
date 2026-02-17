import aiofiles
import os
from pathlib import Path
from PIL import Image
from datetime import datetime, timezone
import uuid
from typing import Optional, Tuple
import hashlib
import logging

logger = logging.getLogger(__name__)

class ImageProcessor:
    def __init__(self, upload_dir: str = "./uploads"):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.allowed_extensions = {"jpg", "jpeg", "png", "gif", "webp"}
        self.max_upload_size = 10 * 1024 * 1024  # 10MB
    
    async def validate_file(self, filename: str, content: bytes) -> Tuple[bool, Optional[str]]:
        """Validate uploaded file"""
        # Check file extension
        file_ext = filename.split(".")[-1].lower()
        if file_ext not in self.allowed_extensions:
            return False, f"File type .{file_ext} not allowed"
        
        # Check file size
        file_size = len(content)
        if file_size > self.max_upload_size:
            return False, f"File size {file_size} exceeds maximum {self.max_upload_size}"
        
        return True, None
    
    async def save_image(
        self,
        filename: str,
        content: bytes,
        unique_id: Optional[str] = None
    ) -> Tuple[str, str, dict]:
        """Save uploaded image and return metadata"""
        unique_id = unique_id or str(uuid.uuid4())
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Generate unique filename
        ext = filename.split(".")[-1]
        safe_filename = f"{unique_id}.{ext}"
        file_path = self.upload_dir / safe_filename
        
        # Save file to disk
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(content)
        
        # Optimize image
        await self.optimize_image(file_path)
        
        # Extract image metadata
        image = Image.open(file_path)
        width, height = image.size
        
        metadata = {
            "id": unique_id,
            "filename": filename,
            "image_path": str(file_path),
            "upload_timestamp": timestamp,
            "image_width": width,
            "image_height": height,
            "file_size": len(content),
            "content_hash": hashlib.sha256(content).hexdigest()
        }
        
        return unique_id, str(file_path), metadata
    
    async def optimize_image(self, image_path: Path, max_size: int = 800):
        """Optimize image for storage"""
        try:
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode in ('RGBA', 'LA', 'P'):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                    img = background
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Resize maintaining aspect ratio
                img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                
                # Save optimized
                img.save(image_path, optimize=True, quality=85)
                logger.info(f"Optimized image: {image_path}")
        except Exception as e:
            logger.error(f"Error optimizing image: {e}")
    
    async def delete_image(self, image_path: str) -> bool:
        """Delete image from storage"""
        try:
            Path(image_path).unlink()
            return True
        except Exception as e:
            logger.error(f"Error deleting image: {e}")
            return False

# Singleton instance
_processor_instance = None

def get_image_processor() -> ImageProcessor:
    global _processor_instance
    if _processor_instance is None:
        _processor_instance = ImageProcessor()
    return _processor_instance
