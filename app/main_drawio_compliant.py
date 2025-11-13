"""
Main FastAPI application - DrawIO Compliant Implementation
Exactly matching DrawIO specifications and image requirements
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.core.database import create_tables
from app.api.v1 import auth_drawio_compliant, supervisor_drawio_compliant

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting DrawIO Compliant Hostel Management System...")
    try:
        create_tables()
        logger.info("Database tables created/verified")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")


# Create FastAPI app - DrawIO Compliant
app = FastAPI(
    title="Hostel Management System API - DrawIO Compliant",
    description="Backend implementation exactly matching DrawIO specifications and image requirements",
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
    return {
        "status": "healthy", 
        "version": "1.0.0",
        "compliance": "DrawIO Specifications",
        "features": [
            "Supervisor Authentication - Supervisor-specific login, single hostel context, session management",
            "Supervisor Dashboard APIs - Property-specific metrics, active complaints, pending tasks, quick-action endpoints", 
            "Supervisor Complaint Handling - APIs for receiving, processing, resolving complaints with permission-based filtering",
            "Supervisor Attendance Operations - Record attendance, approve short leaves, track absences within supervisor authority"
        ]
    }


# Include DrawIO compliant routers
app.include_router(auth_drawio_compliant.router, prefix="/api/v1/auth", tags=["DrawIO Compliant Authentication"])
app.include_router(supervisor_drawio_compliant.router, prefix="/api/v1/supervisor", tags=["DrawIO Compliant Supervisor"])


# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Hostel Management System API - DrawIO Compliant Implementation",
        "version": "1.0.0",
        "compliance": "Exactly matches DrawIO specifications and image requirements",
        "entities": [
            "BaseEntity", "User", "Student", "Admin", "Supervisor", "Hostel", 
            "Room", "Bed", "Booking", "Payment", "Complaint", "Notice", 
            "LeaveApplication", "Review", "Referral"
        ],
        "supervisor_features": [
            "Supervisor Authentication - single hostel context, session management",
            "Dashboard APIs - property-specific metrics, active complaints, pending tasks",
            "Complaint Handling - receiving, processing, resolving with permission-based filtering", 
            "Attendance Operations - record attendance, approve short leaves, track absences"
        ],
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main_drawio_compliant:app", host="0.0.0.0", port=8001, reload=True)