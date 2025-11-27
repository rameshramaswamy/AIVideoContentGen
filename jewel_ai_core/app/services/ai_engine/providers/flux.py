import httpx
import asyncio
from app.core.config import settings
from app.services.ai_engine.interfaces.base import ImageGenerator

class FluxAdapter(ImageGenerator):
    def __init__(self):
        self.api_key = settings.FAL_KEY
        self.endpoint = f"https://queue.fal.run/{settings.FLUX_ENDPOINT}"
        self.headers = {
            "Authorization": f"Key {self.api_key}",
            "Content-Type": "application/json"
        }

    def _enhance_prompt(self, user_prompt: str) -> str:
        """
        Injects professional photography terms specific to Jewelry.
        """
        # 1. Lighting & Physics
        modifiers = [
            "studio lighting",
            "octane render",
            "ray tracing reflections", 
            "high dispersion diamond", # Makes diamonds sparkle with color
            "micro-details",
            "sharp focus",
            "8k resolution"
        ]
        
        # 2. Negative Prompts (What to avoid)
        # Flux doesn't always support negative prompts natively in the text string, 
        # but adding "no blur, no distortion" helps.
        
        return f"{user_prompt}, {', '.join(modifiers)}"
    
    async def generate_image(self, prompt: str, width: int = 1024, height: int = 1024, extra_params: dict = {}) -> str:
        # Jewelry specific prompts to force realism
        final_prompt = self._enhance_prompt(prompt)
        
        payload = {
            "prompt": final_prompt,
            "image_size": "custom",
            "width": width,
            "height": height,
            # OPTIMIZATION: Seed Randomization
            # If user doesn't provide a seed, randomizing it ensures we don't get duplicates.
            "seed": extra_params.get("seed", None), 
            "num_inference_steps": 40,
            "guidance_scale": 3.5, # Lower guidance = more photorealism in Flux
            "safety_tolerance": "2",
            **extra_params
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            # 1. Submit Job
            response = await client.post(self.endpoint, json=payload, headers=self.headers)
            if response.status_code != 200:
                raise Exception(f"Flux API Error: {response.text}")
            
            data = response.json()
            # Fal returns result immediately or via queue. 
            # Ideally, we handle queue, but for MVP assuming direct response or quick polling logic here.
            # Simplified for brevity:
            if "images" in data:
                return data["images"][0]["url"]
            
            # If queued, simplified polling (In real prod, this logic moves to Celery)
            request_id = data.get("request_id")
            return await self._poll_result(request_id)

    async def _poll_result(self, request_id: str):
        url = f"https://queue.fal.run/requests/{request_id}/status"
        async with httpx.AsyncClient() as client:
            for _ in range(30):
                resp = await client.get(url, headers=self.headers)
                data = resp.json()
                if data["status"] == "COMPLETED":
                    return data["logs"][0]["images"][0]["url"] # Structure depends on Fal API version
                await asyncio.sleep(2)
        raise Exception("Flux Generation Timed Out")