from pydantic import BaseModel, HttpUrl
from typing import Optional, List


class RepoAnalysisRequest(BaseModel):
    github_url: Optional[HttpUrl] = None
    local_path: Optional[str] = None


class ReportRequest(BaseModel):
    patient_id: str
    requester_name: Optional[str] = None
    company: Optional[str] = None
    image_path: Optional[str] = None


class VideoAnalysisRequest(BaseModel):
    path: str
    max_frames: Optional[int] = 30


class SegmentRequest(BaseModel):
    path: str
    model_path: Optional[str] = None
