# app/worker/tasks.py
from app.worker.celery_app import celery_app
from celery.exceptions import SoftTimeLimitExceeded
import time
import logging
from app.worker.celery_app import celery_app
from app.services.ai_engine.factory import AIFactory
import asyncio
from app.services.ai_engine.schemas import AIStatus
from app.services.post_production.factory import EditorFactory
from app.services.post_production.schemas import EditRequest


# OPTIMIZATION: Setup Structured Logging
logger = logging.getLogger("celery_worker")

# Helper to run async code in sync Celery
def run_async(coro):
    """Helper to run async code in sync Celery"""
    loop = asyncio.new_event_loop()
    try:
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(coro)
    finally:
        loop.close()

# OPTIMIZATION: Robust Task Definition
@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),  # Retry on ANY crash
    retry_backoff=True,          # Wait 2s, 4s, 8s... (Exponential)
    retry_kwargs={'max_retries': 5}, # Give up after 5 tries
    soft_time_limit=600          # Kill task if it takes > 10 mins (stuck process)
)   
def generate_video_task(self, job_id: str, prompt: str, asset_url: str):
    logger.info(f"JOB_START job_id={job_id} prompt='{prompt[:20]}...'")
    
    print(f"🚀 Starting AI Pipeline for {job_id}")
    
    """
    Stateful Task:
    - If task_id is None: Start the generation.
    - If task_id exists: Check status.
    """
    try:
        video_engine = AIFactory.get_video_generator()

        # STEP 1: Start Job (If not already started)
        if not task_id:
            logger.info(f"🚀 [Job {job_id}] Starting Video Generation")
            
            # OPTIMIZATION: Validate Input before calling Expensive API
            if not run_async(video_engine.validate_input(asset_url)):
                logger.error(f"❌ [Job {job_id}] Invalid Asset URL")
                return {"status": "failed", "reason": "Invalid Input URL"}

            task_id = run_async(video_engine.start_video_generation(
                image_url=asset_url,
                prompt=prompt
            ))
            logger.info(f"📋 [Job {job_id}] External Task ID: {task_id}")
            
            # Re-queue this task to check status in 30 seconds
            # This frees the worker immediately!
            raise self.retry(countdown=30, kwargs={'task_id': task_id})

        # STEP 2: Check Status (Non-blocking)
        logger.info(f"🔍 [Job {job_id}] Checking Status for {task_id}")
        response = run_async(video_engine.check_video_status(task_id))

        if response.status == AIStatus.COMPLETED:
            logger.info(f"✅ Job Done. Cost: {response.cost_in_credits} credits.")
            
            # TODO: Call Module E (Data) to deduct credits from User's Balance
            # db.deduct_credits(job_id, response.cost_in_credits)
            
            return {"status": "completed", "url": response.url, "cost": response.cost_in_credits}
        
        elif response.status == AIStatus.FAILED:
            # OPTIMIZATION: Failover Trigger
            # If the error implies a service outage (500), we could trigger a retry with a different provider here
            if "Internal Server Error" in str(response.error_message):
                # This is where we would call AIFactory.get_video_generator(fallback=True)
                # and restart the job with a new task_id
                pass

            return {"status": "failed", "reason": response.error_message}
        
        else:
            raise self.retry(countdown=30, kwargs={'task_id': task_id})
        
    except SoftTimeLimitExceeded:
        logger.error(f"JOB_TIMEOUT job_id={job_id}")
        # Logic to mark DB status as FAILED
        return {"status": "failed", "reason": "timeout"}
        
    except Exception as e:
        logger.error(f"JOB_ERROR job_id={job_id} error={str(e)}")
        raise self.retry(exc=e)
    
@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),  # Retry on ANY crash
    retry_backoff=True,          # Wait 2s, 4s, 8s... (Exponential)
    retry_kwargs={'max_retries': 5}, # Give up after 5 tries
    soft_time_limit=600          # Kill task if it takes > 10 mins (stuck process)
)   
def generate_talking_head_task(self, job_id: str, video_url: str, audio_url: str):
    """
    Orchestrates the Lip Sync Process:
    1. Send Video + Audio to SyncLabs
    2. Poll for result
    3. Update DB
    """
    print(f"🗣️ Starting Lip Sync for Job {job_id}")
    
    try:
        # 1. Init Adapter
        sync_engine = AIFactory.get_lipsync_engine()
        
        # 2. Start Job
        task_id = run_async(sync_engine.sync_lips(video_url, audio_url))
        print(f"   ↳ SyncLabs ID: {task_id}")
        
        # 3. Poll Loop
        status = "processing"
        final_url = None
        
        while status == "processing":
            import time
            time.sleep(5) # Poll every 5s
            
            result = run_async(sync_engine.check_sync_status(task_id))
            status = result["status"]
            
            if status == "completed":
                final_url = result["url"]
            elif status == "failed":
                raise Exception("SyncLabs Job Failed")
        
        # 4. Success
        # In a real app: update_db_status(job_id, final_url)
        return {"status": "completed", "url": final_url}

    except Exception as e:
        print(f"❌ Sync Error: {e}")
        raise self.retry(exc=e)
    
@celery_app.task(bind=True, retry_backoff=True)
def assemble_video_task(self, job_id: str, clip_urls: list, format: str = "9:16"):
    """
    Phase 4 Task: Takes raw AI clips and edits them into a final ad.
    """
    print(f"🎬 Starting Post-Production for Job {job_id}")
    
    try:
        editor = EditorFactory.get_editor()
        
        # 1. Start Render
        req = EditRequest(
            project_id=job_id,
            clips=clip_urls,
            format=format
        )
        
        render_id = run_async(editor.render_video(req))
        print(f"   ↳ Render Job: {render_id}")
        
        # 2. Poll for Completion
        status = "processing"
        final_video_url = None
        
        while status == "processing":
            import time
            time.sleep(5) # Poll every 5s
            
            result = run_async(editor.check_render_status(render_id))
            status = result.status
            
            if status == "completed":
                final_video_url = result.url
            elif status == "failed":
                raise Exception("Editing Render Failed")
        
        print(f"✅ Final Ad Ready: {final_video_url}")
        return {"status": "completed", "url": final_video_url}

    except Exception as e:
        print(f"❌ Editing Error: {e}")
        raise self.retry(exc=e)