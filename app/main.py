"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/main.py
Description  : FastAPI application entry point
Language     : Python 3.11+
Framework    : FastAPI 0.104+

================================================================================
AUTHORSHIP
================================================================================
Primary Author    : Elena Volkov (Backend Developer)
Contributors      : Dr. Sarah Chen (Architecture)
Cost              : $225 (1.5 hours × $150/hour)

================================================================================
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
import logging

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.config import Settings
from app.core.database import check_database_connection, close_database_connections
from app.core.exceptions import TSECodalException
from app.api.v1 import companies, upload, reports, analysis, health

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load settings
settings = Settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """
    Application lifespan events.
    
    Handles startup and shutdown tasks:
    - Database connection verification
    - Resource initialization
    - Cleanup on shutdown
    """
    # Startup
    logger.info("🚀 Starting Gravity TSE Codal API...")
    logger.info(f"Environment: {settings.app_env}")
    logger.info(f"Debug mode: {settings.debug}")
    
    # Check database connection
    try:
        await check_database_connection()
        logger.info("✅ Database connection verified")
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        if settings.app_env == "production":
            raise  # Fail fast in production
    
    logger.info("✅ Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Gravity TSE Codal API...")
    await close_database_connections()
    logger.info("✅ Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    **Gravity TSE Codal Financial Data Microservice**
    
    Independent microservice for parsing, storing, and serving Iranian Stock Exchange (TSE) 
    financial data from Codal MHTML reports.
    
    ## Features
    
    * ✅ **10 Financial Report Types** - Balance Sheet, Income Statement, COGS, etc.
    * ✅ **MHTML Parser** - Extract data from Enigma panel reports
    * ✅ **Bilingual Support** - Persian and English fields
    * ✅ **RESTful API** - Complete CRUD operations
    * ✅ **File Upload** - Single and batch MHTML processing
    * ✅ **Financial Analysis** - Calculated ratios and metrics
    * ✅ **GravityTSE Integration** - Optional conditional integration
    
    ## Report Types
    
    1. ترازنامه (Balance Sheet)
    2. سود و زیان (Income Statement)
    3. بهای تمام شده (Cost of Goods Sold)
    4. درآمدهای عملیاتی (Operating Revenue)
    5. سربار (Overhead Costs)
    6. عملکرد ماهانه (Monthly Performance)
    7. گردش موجودی (Inventory Turnover)
    8. مواد اولیه (Raw Materials)
    9. نسبت‌های مالی (Financial Ratios)
    10. هزینه‌های عمومی (General Expenses)
    
    ## Quick Start
    
    1. Upload MHTML file: `POST /api/v1/upload/single`
    2. Query reports: `GET /api/v1/reports`
    3. Get analysis: `GET /api/v1/analysis/ratios/{report_id}`
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url=f"{settings.api_prefix}/openapi.json",
    lifespan=lifespan,
    debug=settings.debug,
)


# =============================================================================
# Middleware Configuration
# =============================================================================

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GZip Compression
app.add_middleware(GZipMiddleware, minimum_size=1000)


# =============================================================================
# API Routers (Vote #005)
# =============================================================================

app.include_router(companies.router, prefix="/api/v1")
app.include_router(upload.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(analysis.router, prefix="/api/v1")
app.include_router(health.router, prefix="/api/v1")  # Health & Monitoring endpoints


# =============================================================================
# Exception Handlers (Vote #005 Standards)
# =============================================================================

@app.exception_handler(TSECodalException)
async def tse_codal_exception_handler(
    request: Request,
    exc: TSECodalException
) -> JSONResponse:
    """Handle custom TSE Codal exceptions."""
    logger.warning(f"TSE Codal exception: {exc.code} - {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.to_dict()
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, 
    exc: RequestValidationError
) -> JSONResponse:
    """Handle Pydantic validation errors (Vote #005 format)."""
    logger.warning(f"Validation error: {exc.errors()}")
    
    # Format validation errors according to Vote #005 standards
    details = []
    for error in exc.errors():
        details.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "code": error["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Input validation failed",
                "details": details
            }
        }
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(
    request: Request, 
    exc: SQLAlchemyError
) -> JSONResponse:
    """Handle database errors (Vote #005 format)."""
    logger.error(f"Database error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "DATABASE_ERROR",
                "message": "Database operation failed",
                "details": [{"message": str(exc)}] if settings.debug else []
            }
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request, 
    exc: Exception
) -> JSONResponse:
    """Handle unexpected errors (Vote #005 format)."""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred",
                "details": [{"message": str(exc)}] if settings.debug else []
            }
        }
    )


# =============================================================================
# Health Check Endpoints
# =============================================================================

@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns API status and basic information.
    """
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
    }


@app.get("/health/detailed", tags=["Health"])
async def detailed_health_check():
    """
    Detailed health check with database connection status.
    
    Returns:
        Detailed health information including database connectivity
    """
    db_status = "unknown"
    db_message = ""
    
    try:
        await check_database_connection()
        db_status = "healthy"
        db_message = "Database connection successful"
    except Exception as e:
        db_status = "unhealthy"
        db_message = str(e)
        logger.error(f"Database health check failed: {e}")
    
    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "components": {
            "database": {
                "status": db_status,
                "message": db_message,
            },
            "api": {
                "status": "healthy",
                "message": "API is operational",
            },
        },
    }


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint with API information.
    
    Returns:
        Basic API information and links
    """
    return {
        "message": "Gravity TSE Codal Financial Data API",
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
        "api": settings.api_prefix,
    }


# =============================================================================
# API Router Registration
# =============================================================================
# TODO: Add routers when implemented
# from app.api.v1 import companies, reports, upload, analysis
# app.include_router(companies.router, prefix=f"{settings.api_prefix}/companies", tags=["Companies"])
# app.include_router(reports.router, prefix=f"{settings.api_prefix}/reports", tags=["Reports"])
# app.include_router(upload.router, prefix=f"{settings.api_prefix}/upload", tags=["Upload"])
# app.include_router(analysis.router, prefix=f"{settings.api_prefix}/analysis", tags=["Analysis"])


# =============================================================================
# Application Entry Point
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
