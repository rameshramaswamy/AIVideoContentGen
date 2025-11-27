import httpx
from app.core.config import settings
from app.services.ai_engine.interfaces.base import LipSyncEngine

class SyncLabsAdapter(LipSyncEngine):
    def __init__(self):
        self.api_key = settings.SYNCLABS_KEY
        self.base_url = "https://api.synclabs.so" 
        self.headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json"
        }

    async def sync_lips(self, video_url: str, audio_url: str) -> str:
        """
        Submits a Lip Sync job.
        Returns: job_id (str)
        """
        payload = {
            "videoUrl": video_url,
            "audioUrl": audio_url,
            "synergize": True, # Optimizes for realism
            "model": "sync-1.6.0" # Use latest stable model
        }

        async with httpx.AsyncClient() as client:
            # 1. Create Job
            resp = await client.post(f"{self.base_url}/video", json=payload, headers=self.headers)
            
            if resp.status_code not in [200, 201]:
                raise Exception(f"SyncLabs Init Error: {resp.text}")
            
            data = resp.json()
            # SyncLabs returns the Job ID in the 'id' field
            return data["id"]

    async def check_sync_status(self, job_id: str) -> dict:
        """
        Polls for status.
        Returns dict with keys: status ('completed'|'processing'|'failed'), url (str|None)
        """
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{self.base_url}/video/{job_id}", headers=self.headers)
            
            if resp.status_code != 200:
                # Handle potential 404 if job isn't ready immediately
                return {"status": "processing", "url": None}

            data = resp.json()
            status_raw = data.get("status")

            # Map external status to internal standard
            output = {
                "status": "processing",
                "url": None
            }

            if status_raw == "COMPLETED":
                output["status"] = "completed"
                # SyncLabs usually provides 'videoUrl' or 'url' in result
                output["url"] = data.get("videoUrl") or data.get("url")
            elif status_raw == "FAILED":
                output["status"] = "failed"
            
            return output