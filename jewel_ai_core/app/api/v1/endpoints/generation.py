# app/api/v1/endpoints/generation.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.models.domain import GenerationJob, JobStatus
from app.worker.tasks import generate_video_task
from pydantic import BaseModel, validator
import logging
from app.core.config import Settings, get_settings

# Logger
logger = logging.getLogger("api")
router = APIRouter()

class GenerateRequest(BaseModel):
    project_id: str
    prompt: str
    asset_s3_key: str

    # OPTIMIZATION: Input Validation
    @validator('prompt')
    def prompt_must_be_meaningful(cls, v):
        if len(v) < 10:
            raise ValueError('Prompt must be at least 10 characters')
        return v

    @validator('asset_s3_key')
    def validate_file_extension(cls, v):
        allowed = ('.jpg', '.png', '.jpeg')
        if not v.lower().endswith(allowed):
            raise ValueError('Only image files (.jpg, .png) are allowed')
        return v

@router.post("/create", status_code=status.HTTP_201_CREATED)
async def create_generation_job(
    request: GenerateRequest, 
     db: AsyncSession = Depends(get_db) ,
    settings: Settings = Depends(get_settings) # Injected!
):
    logger.info(f"API_REQUEST project={request.project_id}")

    try:
        # 1. Create DB Record (Async)
        new_job = GenerationJob(
            project_id=request.project_id,
            prompt_text=request.prompt,
            status=JobStatus.PENDING
        )
        db.add(new_job)
        await db.commit() # <--- AWAIT COMMIT
        await db.refresh(new_job) # <--- AWAIT REFRESH
        
        # 2. Trigger Celery Task 
        # (Celery is still sync/fire-and-forget, so no await needed here usually, 
        # unless using an async celery client, but standard .delay() is fine)
        task = generate_video_task.delay(
            job_id=new_job.id,
            prompt=request.prompt,
            asset_url=request.asset_s3_key
        )
        
        return {"job_id": new_job.id, "task_id": task.id, "status": "queued"}

    except Exception as e:
        logger.error(f"API_FAILURE error={str(e)}")
        raise HTTPException(status_code=500, detail="Internal Server Error")