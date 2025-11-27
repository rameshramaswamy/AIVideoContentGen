import asyncio
import os
from app.services.ai_engine.factory import AIFactory

# Mock Environment for Testing
os.environ["FAL_KEY"] = "your_test_key_here"
os.environ["KLING_KEY"] = "your_test_key_here"

async def test_image_gen():
    print("🧪 Testing Flux Image Gen...")
    generator = AIFactory.get_image_generator()
    try:
        url = await generator.generate_image(prompt="A gold ring with ruby", width=512, height=512)
        print(f"✅ Image Success: {url}")
        return url
    except Exception as e:
        print(f"❌ Image Failed: {e}")
        return None

async def test_video_gen(image_url):
    print("🧪 Testing Kling Video Gen...")
    generator = AIFactory.get_video_generator()
    try:
        task_id = await generator.start_video_generation(image_url, prompt="slow rotation")
        print(f"✅ Video Job Started: {task_id}")
    except Exception as e:
        print(f"❌ Video Failed: {e}")

async def main():
    img_url = await test_image_gen()
    if img_url:
        await test_video_gen(img_url)

if __name__ == "__main__":
    asyncio.run(main())