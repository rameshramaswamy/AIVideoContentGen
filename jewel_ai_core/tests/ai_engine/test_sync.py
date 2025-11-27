# test_sync.py
import asyncio
from app.services.ai_engine.factory import AIFactory

async def test():
    adapter = AIFactory.get_lipsync_engine()
    # Use dummy public assets for testing
    vid = "https://assets.synclabs.so/demo/video.mp4" 
    aud = "https://assets.synclabs.so/demo/audio.mp3"
    
    job_id = await adapter.sync_lips(vid, aud)
    print(f"Job ID: {job_id}")
    
    status = {"status": "processing"}
    while status["status"] == "processing":
        status = await adapter.check_sync_status(job_id)
        print(f"Status: {status['status']}")
        await asyncio.sleep(2)
        
    print(f"Result: {status['url']}")

asyncio.run(test())