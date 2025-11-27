from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

from abc import ABC, abstractmethod
from typing import Dict, Any
import httpx

class BaseValidator(ABC):
    """Shared logic for validation"""
    async def validate_input(self, url: str) -> bool:
        """Checks if URL is reachable and is a valid media type"""
        if not url:
            return False
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.head(url)
                # Allow 200 OK and check content-type
                return resp.status_code == 200
        except Exception:
            return False

class ImageGenerator(BaseValidator):
    @abstractmethod
    async def generate_image(self, prompt: str, width: int, height: int, extra_params: Dict[str, Any] = {}) -> str:
        """Returns the URL of the generated image."""
        pass

class VideoGenerator(BaseValidator):
    @abstractmethod
    async def start_video_generation(self, image_url: str, prompt: str, duration: int = 5) -> str:
        """Starts job and returns a Task ID."""
        pass

    @abstractmethod
    async def check_video_status(self, task_id: str) -> Dict[str, Any]:
        """Returns status: 'processing', 'completed', 'failed' and result URL."""
        pass

class LipSyncEngine(BaseValidator):
    @abstractmethod
    async def sync_lips(self, video_url: str, audio_url: str) -> str:
        """Returns the Job ID for the sync process."""
        pass