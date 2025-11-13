from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.core.database import create_tables
from app.api.v1 import auth_clean, supervisor_clean

# Import clean models to ensure they're registered
from app.models import user_clean, hostel_clean, complaint_clean, attendance_clean, leave_application_clean

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting up...")
    try:
        create_tables()
        logger.info("Database tables created/verified")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")


# Create FastAPI app - Only supervisor features from image
app = FastAPI(
    title="Supervisor Management System API",
    description="Supervisor-specific features: Authentication, Dashboard, Complaint Handling, Attendance Operations",
    version="1.0.0",
    docs_url="/docs",
    lifespan=lifespan
)


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": True,
            "message": "Validation error",
            "details": exc.errors(),
            "status_code": 422
        }
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}


# Include only supervisor-related routers
app.include_router(auth_clean.router, prefix="/api/v1/auth", tags=["Supervisor Authentication"])
app.include_router(supervisor_clean.router, prefix="/api/v1/supervisor", tags=["Supervisor Operations"])


# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Supervisor Management System API",
        "version": "1.0.0",
        "features": [
            "Supervisor Authentication - Supervisor-specific login, single hostel context, session management",
            "Supervisor Dashboard APIs - Property-specific metrics, active complaints, pending tasks, quick-action endpoints",
            "Supervisor Complaint Handling - APIs for receiving, processing, resolving complaints with permission-based filtering",
            "Supervisor Attendance Operations - Record attendance, approve short leaves, track absences within supervisor authority"
        ],
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main_clean:app", host="0.0.0.0", port=8000, reload=True)