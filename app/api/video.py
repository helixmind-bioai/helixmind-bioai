from fastapi import APIRouter, HTTPException
from app.services.video_analysis import analyze_video

router = APIRouter()

@router.get('/analyze-video')
def analyze_video_endpoint(path: str, max_frames: int = 30):
    try:
        result = analyze_video(path, max_frames=max_frames)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return result
