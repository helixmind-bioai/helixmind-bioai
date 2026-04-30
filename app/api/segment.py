from fastapi import APIRouter, HTTPException
from app.services.segmentation import segment_image

router = APIRouter()

@router.post('/segment')
def segment(path: str, model_path: str = None):
    try:
        result = segment_image(path, model_path=model_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return result
