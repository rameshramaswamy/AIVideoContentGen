from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, Literal
from enum import Enum

class AIStatus(str, Enum):
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class AIResponse(BaseModel):
    """
    Standardized response from ANY AI Provider (Kling, Flux, Runway).
    """
    job_id: str
    status: AIStatus
    url: Optional[str] = None
    error_message: Optional[str] = None
    
    # OPTIMIZATION: Cost Metering
    # We track the provider cost so we can bill the tenant later.
    provider_name: str
    cost_in_credits: float = 0.0  # Internal credit currency
    execution_time_ms: Optional[float] = None