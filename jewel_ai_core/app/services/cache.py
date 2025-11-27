# app/services/cache.py
import json
from functools import wraps
from app.core.config import settings
import redis
from fastapi import Request, Response

# Initialize Redis Connection for Caching
redis_client = redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)

def cache_response(expire: int = 60):
    """
    Decorator to cache API responses in Redis.
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # 1. Generate a unique cache key based on function name & args
            # Note: In a real app, use a more robust key generation strategy
            request = kwargs.get('request')
            if request:
                key = f"cache:{request.url.path}"
            else:
                key = f"cache:{func.__name__}:{str(kwargs)}"

            # 2. Check Redis
            cached_val = redis_client.get(key)
            if cached_val:
                print(f"⚡ Cache Hit: {key}")
                return json.loads(cached_val)

            # 3. Execute Function (Hit DB)
            result = func(*args, **kwargs)
            
            # 4. Save to Redis
            # We handle Pydantic models by using jsonable_encoder usually, 
            # here assuming dict return for simplicity in this snippet
            redis_client.setex(key, expire, json.dumps(result))
            
            return result
        return wrapper
    return decorator