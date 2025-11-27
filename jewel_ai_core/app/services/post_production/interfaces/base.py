from abc import ABC, abstractmethod
from app.services.post_production.schemas import EditRequest, EditResponse

class VideoEditor(ABC):
    @abstractmethod
    async def render_video(self, request: EditRequest) -> str:
        """Submits render job, returns Job ID"""
        pass

    @abstractmethod
    async def check_render_status(self, job_id: str) -> EditResponse:
        """Checks status of the render"""
        pass