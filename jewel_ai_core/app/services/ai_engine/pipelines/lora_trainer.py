import httpx
from app.core.config import settings

class LoRATrainer:
    def __init__(self):
        self.api_key = settings.FAL_KEY
        self.endpoint = "https://queue.fal.run/fal-ai/flux-lora-fast-training"
        self.headers = {"Authorization": f"Key {self.api_key}"}

    async def train_model(self, zip_url: str, trigger_word: str) -> str:
        """
        zip_url: S3 URL containing 20-30 images of the jewelry.
        trigger_word: e.g., 'TOK'
        Returns: Request ID to track training.
        """
        payload = {
            "images_data_url": zip_url,
            "trigger_word": trigger_word,
            "steps": 1000, # Sufficient for object finetuning
            "learning_rate": 0.0001
        }
        
        async with httpx.AsyncClient() as client:
            resp = await client.post(self.endpoint, json=payload, headers=self.headers)
            if resp.status_code != 200:
                raise Exception(f"Training Start Error: {resp.text}")
            return resp.json()["request_id"]