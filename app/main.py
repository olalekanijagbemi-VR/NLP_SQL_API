from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.api.routes import router, limiter
from app.core.logging import configure_logging
from app.core.config import get_settings

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(
    title=settings.app_name,
    description="Headless Analytics API: Natural Language to SQL",
    version="0.1.0",
)

# Setup Rate Limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Include Routes
app.include_router(router, prefix="/v1")

@app.get("/health")
def health_check():
    return {"status": "ok"}
