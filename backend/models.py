import open_clip
import torch
from PIL import Image
import numpy as np
from typing import Union
from pathlib import Path
import logging
import io

logger = logging.getLogger(__name__)

class CLIPEmbedder:
    def __init__(
        self,
        model_name: str = "ViT-B-32",
        pretrained: str = "laion2b_s34b_b79k"
    ):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model_name = model_name
        self.pretrained = pretrained
        
        logger.info(f"Loading CLIP model: {model_name} ({pretrained}) on {self.device}")
        
        # Load model and preprocessing transforms
        self.model, _, self.preprocess = open_clip.create_model_and_transforms(
            model_name=model_name,
            pretrained=pretrained,
            device=self.device
        )
        
        # Tokenizer for text
        self.tokenizer = open_clip.get_tokenizer(model_name)
        
        # Set model to evaluation mode
        self.model.eval()
        
        logger.info("CLIP model loaded successfully")
    
    def embed_image(self, image: Union[str, Path, Image.Image, bytes]) -> np.ndarray:
        """Generate embedding for a single image"""
        try:
            # Load and preprocess image
            if isinstance(image, (str, Path)):
                image = Image.open(image).convert("RGB")
            elif isinstance(image, bytes):
                image = Image.open(io.BytesIO(image)).convert("RGB")
            elif not isinstance(image, Image.Image):
                raise ValueError(f"Unsupported image type: {type(image)}")
            
            # Preprocess and move to device
            image_tensor = self.preprocess(image).unsqueeze(0).to(self.device)
            
            # Generate embedding
            with torch.no_grad(), torch.cuda.amp.autocast():
                image_features = self.model.encode_image(image_tensor)
                # Normalize embeddings
                image_features = image_features / image_features.norm(dim=-1, keepdim=True)
            
            return image_features.cpu().numpy()[0]
        except Exception as e:
            logger.error(f"Error embedding image: {e}")
            raise
    
    def embed_text(self, text: str) -> np.ndarray:
        """Generate embedding for text query"""
        try:
            # Tokenize and encode text
            text_tokens = self.tokenizer([text]).to(self.device)
            
            with torch.no_grad(), torch.cuda.amp.autocast():
                text_features = self.model.encode_text(text_tokens)
                # Normalize embeddings
                text_features = text_features / text_features.norm(dim=-1, keepdim=True)
            
            return text_features.cpu().numpy()[0]
        except Exception as e:
            logger.error(f"Error embedding text: {e}")
            raise

# Singleton instance
_embedder_instance = None

def get_embedder() -> CLIPEmbedder:
    global _embedder_instance
    if _embedder_instance is None:
        _embedder_instance = CLIPEmbedder()
    return _embedder_instance
