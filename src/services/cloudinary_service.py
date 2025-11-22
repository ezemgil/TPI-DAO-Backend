import cloudinary
import cloudinary.uploader
import cloudinary.api
from typing import Optional, Dict, Any
import os
from ..config import CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET


class CloudinaryService:
    def __init__(self):
        cloudinary.config(
            cloud_name=CLOUDINARY_CLOUD_NAME,
            api_key=CLOUDINARY_API_KEY,
            api_secret=CLOUDINARY_API_SECRET,
            secure=True
        )
    
    def upload_image(
        self, 
        file_content: bytes, 
        folder: str = "medicos",
        public_id: Optional[str] = None,
        transformation: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        try:
            upload_options = {
                "folder": folder,
                "resource_type": "image",
                "format": "jpg",
                "transformation": transformation or [
                    {"width": 800, "height": 800, "crop": "limit"},
                    {"quality": "auto:good"},
                    {"fetch_format": "auto"}
                ]
            }
            
            if public_id:
                upload_options["public_id"] = public_id
                upload_options["overwrite"] = True
            
            result = cloudinary.uploader.upload(file_content, **upload_options)
            
            return {
                "url": result.get("secure_url"),
                "public_id": result.get("public_id"),
                "width": result.get("width"),
                "height": result.get("height"),
                "format": result.get("format"),
                "bytes": result.get("bytes")
            }
        except Exception as e:
            raise Exception(f"Error al subir imagen a Cloudinary: {str(e)}")
    
    def delete_image(self, public_id: str) -> bool:
        try:
            result = cloudinary.uploader.destroy(public_id)
            return result.get("result") == "ok"
        except Exception as e:
            print(f"Error al eliminar imagen de Cloudinary: {str(e)}")
            return False
    
    def extract_public_id_from_url(self, url: str) -> Optional[str]:
      
        try:
            if "cloudinary.com" in url:
                parts = url.split("/upload/")
                if len(parts) == 2:
                    path = parts[1]
                    if path.startswith("v") and "/" in path:
                        path = "/".join(path.split("/")[1:])
                    public_id = os.path.splitext(path)[0]
                    return public_id
            return None
        except Exception:
            return None


cloudinary_service = CloudinaryService()
