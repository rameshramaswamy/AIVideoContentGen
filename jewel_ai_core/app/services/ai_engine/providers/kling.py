import httpx
import jwt # You might need pyjwt
import time
from app.core.config import settings
from app.services.ai_engine.interfaces.base import VideoGenerator
from app.services.ai_engine.schemas import AIResponse, AIStatus

class KlingAdapter(VideoGenerator):
    def __init__(self):
        self.api_key = settings.KLING_KEY
        self.base_url = "https://api.klingai.com/v1" 
        # Note: Kling API auth methods vary (JWT vs Bearer). 
        # Using Bearer for standard implementation.
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def start_video_generation(self, image_url: str, prompt: str, duration: int = 5) -> str:
        payload = {
            "model_name": "kling-v1",
            "mode": "pro", # Pro mode handles jewelry reflections better
            "prompt": prompt,
            "image": image_url,
            "cfg_scale": 0.5, # Low CFG keeps the ring shape rigid (prevents melting)
            "duration": duration
        }
        
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.post(
                    f"{self.base_url}/videos/image2video", 
                    json=payload, 
                    headers=self.headers,
                    timeout=30.0 # Strict timeout
                )
            except httpx.TimeoutException:
                raise Exception("Kling API Timeout - Service might be degraded")

            if resp.status_code == 429:
                raise Exception("Rate Limit Exceeded - Backing off")
            
            if resp.status_code >= 500:
                # Logic to trigger Circuit Breaker (e.g., set a Redis flag to pause all jobs for 5 mins)
                raise Exception("Kling API Internal Error")

            if resp.status_code != 200:
                raise Exception(f"Kling Error: {resp.text}")
            
            data = resp.json()
            return data["task_id"]

    async def check_video_status(self, task_id: str) -> AIResponse:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{self.base_url}/videos/{task_id}", headers=self.headers)
            data = resp.json()
            
            # Map Kling Status to Standard Status
            raw_status = data.get("task_status")
            status = AIStatus.PROCESSING
            url = None
            error = None
            cost = 0.0

            if raw_status == "succeed":
                status = AIStatus.COMPLETED
                url = data["task_result"]["videos"][0]["url"]
                # OPTIMIZATION: Calculate Cost
                # Example: Kling Pro Mode costs ~10 credits per 5s video
                cost = 10.0 
            elif raw_status == "failed":
                status = AIStatus.FAILED
                error = data.get("task_status_msg", "Unknown Provider Error")

            return AIResponse(
                job_id=task_id,
                status=status,
                url=url,
                error_message=error,
                provider_name="kling_ai",
                cost_in_credits=cost
            )