"""
Main FastAPI application
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import logging
from pathlib import Path

from app.config import settings, STATIC_PATH
from app.api import router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AI Watermark Remover",
    description="Automatically detect and remove watermarks from videos",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api", tags=["api"])

# Serve static files
app.mount("/static", StaticFiles(directory=str(STATIC_PATH)), name="static")


@app.get("/")
async def root():
    """Serve main page"""
    index_file = STATIC_PATH / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "Watermark Remover API", "docs": "/docs"}


@app.on_event("startup")
async def startup_event():
    """Application startup"""
    logger.info("="*50)
    logger.info(f"Starting {settings.app_name}")
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"Upload dir: {settings.upload_dir}")
    logger.info(f"Output dir: {settings.output_dir}")
    logger.info("="*50)


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown"""
    logger.info("Shutting down application")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
