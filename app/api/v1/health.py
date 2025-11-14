"""
Health check and monitoring endpoints.

Provides system health, database status, and metrics for production monitoring.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from datetime import datetime
import psutil
import time

from app.core.database import get_db, engine

router = APIRouter(tags=["Health & Monitoring"])

# Track application start time
START_TIME = time.time()


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint for load balancers and monitoring systems.
    
    Returns:
        - status: Application health status
        - database: Database connectivity status
        - timestamp: Current server timestamp
        - uptime: Application uptime in seconds
    
    Example Response:
        {
            "status": "healthy",
            "database": "connected",
            "timestamp": "2025-11-14T10:30:00",
            "uptime_seconds": 3600
        }
    """
    # Check database connectivity
    db_status = "connected"
    try:
        db.execute("SELECT 1")
    except Exception as e:
        db_status = f"disconnected: {str(e)}"
    
    uptime = time.time() - START_TIME
    
    return {
        "status": "healthy" if db_status == "connected" else "unhealthy",
        "database": db_status,
        "timestamp": datetime.now().isoformat(),
        "uptime_seconds": round(uptime, 2)
    }


@router.get("/metrics", status_code=status.HTTP_200_OK)
async def get_metrics(db: Session = Depends(get_db)):
    """
    Get application metrics for monitoring and observability.
    
    Returns comprehensive system metrics including:
    - Application uptime
    - Database connection pool status
    - System resource usage (CPU, memory, disk)
    - Database statistics
    
    Example Response:
        {
            "application": {
                "uptime_seconds": 3600,
                "start_time": "2025-11-14T09:30:00"
            },
            "database": {
                "status": "connected",
                "pool_size": 5,
                "pool_overflow": 10
            },
            "system": {
                "cpu_percent": 25.5,
                "memory_percent": 45.2,
                "disk_percent": 60.0
            }
        }
    """
    uptime = time.time() - START_TIME
    
    # Database status
    db_status = "connected"
    db_stats = {}
    try:
        db.execute("SELECT 1")
        
        # Get connection pool stats
        pool = engine.pool
        db_stats = {
            "status": "connected",
            "pool_size": pool.size(),
            "pool_checked_out": pool.checkedout(),
            "pool_overflow": pool.overflow(),
        }
    except Exception as e:
        db_stats = {
            "status": f"error: {str(e)}",
            "pool_size": None,
            "pool_checked_out": None,
            "pool_overflow": None,
        }
    
    # System metrics
    system_metrics = {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage('/').percent,
    }
    
    # Database table counts
    table_counts = {}
    try:
        from app.models.company import Company
        from app.models.financial_report import FinancialReport
        from app.models.balance_sheet import BalanceSheet
        from app.models.income_statement import IncomeStatement
        from app.models.financial_ratios import FinancialRatios
        from app.models.parsing_job import ParsingJob
        
        table_counts = {
            "companies": db.query(Company).count(),
            "financial_reports": db.query(FinancialReport).count(),
            "balance_sheets": db.query(BalanceSheet).count(),
            "income_statements": db.query(IncomeStatement).count(),
            "financial_ratios": db.query(FinancialRatios).count(),
            "parsing_jobs": db.query(ParsingJob).count(),
        }
    except Exception:
        table_counts = {"error": "Unable to fetch table counts"}
    
    return {
        "application": {
            "uptime_seconds": round(uptime, 2),
            "start_time": datetime.fromtimestamp(START_TIME).isoformat(),
            "current_time": datetime.now().isoformat()
        },
        "database": db_stats,
        "system": system_metrics,
        "data": table_counts
    }


@router.get("/readiness", status_code=status.HTTP_200_OK)
async def readiness_check(db: Session = Depends(get_db)):
    """
    Readiness probe for Kubernetes/container orchestration.
    
    Checks if the application is ready to accept traffic.
    Verifies database connectivity and essential services.
    
    Returns:
        - ready: Boolean indicating if app is ready
        - checks: Individual check results
    
    Example Response:
        {
            "ready": true,
            "checks": {
                "database": "ok",
                "migrations": "ok"
            }
        }
    """
    checks = {}
    ready = True
    
    # Database connectivity check
    try:
        db.execute("SELECT 1")
        checks["database"] = "ok"
    except Exception as e:
        checks["database"] = f"failed: {str(e)}"
        ready = False
    
    # Check if tables exist (migrations applied)
    try:
        from app.models.company import Company
        db.query(Company).first()
        checks["migrations"] = "ok"
    except Exception as e:
        checks["migrations"] = f"failed: {str(e)}"
        ready = False
    
    return {
        "ready": ready,
        "checks": checks,
        "timestamp": datetime.now().isoformat()
    }


@router.get("/liveness", status_code=status.HTTP_200_OK)
async def liveness_check():
    """
    Liveness probe for Kubernetes/container orchestration.
    
    Simple check to verify the application process is alive.
    Does not check dependencies (database, etc.).
    
    Returns:
        - alive: Always true if endpoint responds
        - timestamp: Current server time
    
    Example Response:
        {
            "alive": true,
            "timestamp": "2025-11-14T10:30:00"
        }
    """
    return {
        "alive": True,
        "timestamp": datetime.now().isoformat(),
        "uptime_seconds": round(time.time() - START_TIME, 2)
    }
