from pydantic import BaseModel
from typing import List, Optional, Literal

class EditRequest(BaseModel):
    project_id: str
    clips: List[str] # List of S3 URLs to raw AI videos
    audio_url: Optional[str] = None
    logo_url: Optional[str] = None
    format: Literal["9:16", "16:9", "1:1"] = "9:16"
    captions: Optional[str] = None # Text to overlay

class EditResponse(BaseModel):
    job_id: str
    status: str
    url: Optional[str] = None
    poster: Optional[str] = None # Thumbnail