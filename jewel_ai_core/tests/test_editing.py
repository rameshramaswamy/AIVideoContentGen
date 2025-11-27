import asyncio
import os
from app.services.post_production.factory import EditorFactory
from app.services.post_production.schemas import EditRequest

# Mock Keys
os.environ["SHOTSTACK_KEY"] = "YOUR_TEST_KEY_HERE"

async def test_editing_flow():
    print("🧪 Testing Shotstack Integration...")
    
    editor = EditorFactory.get_editor()
    
    # Use dummy stock clips
    clips = [
        "https://shotstack-assets.s3.ap-southeast-2.amazonaws.com/footage/wombat.mp4",
        "https://shotstack-assets.s3.ap-southeast-2.amazonaws.com/footage/echidna.mp4"
    ]
    
    # 1. Submit
    req = EditRequest(
        project_id="test_proj",
        clips=clips,
        format="9:16" # TikTok style
    )
    
    try:
        job_id = await editor.render_video(req)
        print(f"✅ Render Started: {job_id}")
        
        # 2. Poll
        while True:
            status = await editor.check_render_status(job_id)
            print(f"   Status: {status.status}")
            
            if status.status == "completed":
                print(f"🎉 VIDEO READY: {status.url}")
                break
            elif status.status == "failed":
                print("❌ Render Failed")
                break
                
            await asyncio.sleep(3)
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_editing_flow())