import httpx
from app.core.config import settings
from app.services.post_production.interfaces.base import VideoEditor
from app.services.post_production.schemas import EditRequest, EditResponse
from app.services.post_production.templates.social_media import SocialTemplate

class ShotstackAdapter(VideoEditor):
    def __init__(self):
        self.api_key = settings.SHOTSTACK_KEY
        self.env = settings.SHOTSTACK_ENV
        self.base_url = f"https://api.shotstack.io/{self.env}"
        self.headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json"
        }

    async def render_video(self, request: EditRequest) -> str:
        # 1. Select Template Logic
        # (In future, switch logic based on request.template_id)
        
        payload = SocialTemplate.build_timeline(
            clips=request.clips,
            audio_url=request.audio_url or settings.DEFAULT_MUSIC_URL,
            logo_url=request.logo_url or settings.DEFAULT_LOGO_URL,
            aspect_ratio=request.format
        )

        # 2. Post to Shotstack Render API
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/render", 
                json=payload, 
                headers=self.headers
            )
            
            if resp.status_code != 201:
                raise Exception(f"Shotstack Error: {resp.text}")
            
            data = resp.json()
            return data["response"]["id"]

    async def check_render_status(self, job_id: str) -> EditResponse:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/render/{job_id}", 
                headers=self.headers
            )
            
            if resp.status_code != 200:
                raise Exception("Failed to check render status")
            
            data = resp.json()["response"]
            status_raw = data["status"]
            
            # Map status
            status = "processing"
            if status_raw == "done":
                status = "completed"
            elif status_raw == "failed":
                status = "failed"
            
            return EditResponse(
                job_id=job_id,
                status=status,
                url=data.get("url"),
                poster=data.get("poster")
            )