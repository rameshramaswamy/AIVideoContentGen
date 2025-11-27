from app.services.ai_engine.providers.flux import FluxAdapter
from app.services.ai_engine.providers.kling import KlingAdapter
from app.services.ai_engine.providers.synclabs import SyncLabsAdapter # <--- Import
import logging
logger = logging.getLogger("ai_engine")

class AIFactory:
    
    @staticmethod
    def get_image_generator(fallback: bool = False):
        """
        Returns primary image generator. 
        If fallback=True, returns a backup (e.g., Midjourney API).
        """
        if fallback:
            logger.warning("⚠️ Switching to Backup Image Provider (OpenAI DALL-E 3)")
            # return DalleAdapter()
            pass
        return FluxAdapter()

    @staticmethod
    def get_video_generator(priority: str = "quality"):
        """
        Selects generator based on priority or availability.
        """
        try:
            # Primary: Best Quality (Kling)
            return KlingAdapter()
        except Exception as e:
            logger.error(f"🔥 Primary Video Provider Failed: {e}")
            
            # Fallback: High Reliability (Runway/Luma)
            logger.warning("🔄 Activating Failover Provider (Luma Dream Machine)")
            # return LumaAdapter()
            
            # For now, if no backup implementation, re-raise
            raise e
        
    @staticmethod
    def get_lipsync_engine():
        return SyncLabsAdapter() 