# app/main.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.api.v1.endpoints import generation
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import ORJSONResponse 

app = FastAPI(title=settings.PROJECT_NAME,default_response_class=ORJSONResponse)

# --- OPTIMIZATION: Security Middleware ---
# 1. CORS: Allow your Frontend (Next.js) to talk to Backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In Prod: Change to ["https://your-dashboard.com"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. GZip: Compress large JSON responses (essential for asset lists)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# --- OPTIMIZATION: Global Exception Handler ---
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Catches ANY unhandled error in the system.
    Returns a clean JSON response instead of crashing.
    """
    # Log the error here (to Sentry/Datadog)
    print(f"🔥 CRITICAL ERROR: {str(exc)}") 
    
    return JSONResponse(
        status_code=500,
        content={
            "error_code": "INTERNAL_ERROR",
            "message": "Something went wrong. Our team has been notified.",
            "path": request.url.path
        },
    )

app.include_router(generation.router, prefix=f"{settings.API_V1_STR}/generation", tags=["Generation"])

@app.get("/")
def health_check():
    return {"status": "active", "service": "JewelAI Orchestrator"}