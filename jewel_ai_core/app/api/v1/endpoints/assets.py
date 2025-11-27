from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.services.storage import storage # From Phase 1
from app.core.config import settings

router = APIRouter()

class PresignedRequest(BaseModel):
    filename: str

@router.post("/presigned")
def get_upload_url(req: PresignedRequest):
    # Generates a secure URL so frontend can upload directly to S3
    # This reduces load on your API server
    
    # In prod: get tenant_id from auth token
    tenant_id = "demo_tenant" 
    project_id = "temp_project"
    
    url, key = storage.generate_presigned_url(tenant_id, project_id, req.filename)
    return {"upload_url": url, "s3_key": key}