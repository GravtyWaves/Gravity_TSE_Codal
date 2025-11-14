"""
Logging configuration and middleware for the application.

Provides structured logging with rotation, request/response logging, and
different log levels for development and production environments.
"""

import logging
import sys
import json
from pathlib import Path
from datetime import datetime
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.config import Settings


class LoggingConfig:
    """Central logging configuration."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.log_dir = Path("logs")
        self.log_dir.mkdir(exist_ok=True)
        
    def setup_logging(self):
        """
        Setup logging configuration with:
        - Console handler for development
        - Rotating file handler for application logs
        - Timed rotating handler for access logs
        - JSON formatting for production
        """
        # Root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(self.settings.log_level)
        
        # Remove existing handlers
        root_logger.handlers.clear()
        
        # Console handler (for development)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.settings.log_level)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        # Application log file handler (rotating by size)
        app_log_file = self.log_dir / "app.log"
        app_file_handler = RotatingFileHandler(
            app_log_file,
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=5,
            encoding='utf-8'
        )
        app_file_handler.setLevel(self.settings.log_level)
        
        if self.settings.environment == "production":
            # JSON formatter for production (easier log aggregation)
            app_file_handler.setFormatter(JsonFormatter())
        else:
            app_file_handler.setFormatter(console_formatter)
        
        root_logger.addHandler(app_file_handler)
        
        # Access log file handler (rotating by time)
        access_log_file = self.log_dir / "access.log"
        access_file_handler = TimedRotatingFileHandler(
            access_log_file,
            when='midnight',
            interval=1,
            backupCount=30,
            encoding='utf-8'
        )
        access_file_handler.setLevel(logging.INFO)
        access_formatter = logging.Formatter(
            '%(asctime)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        access_file_handler.setFormatter(access_formatter)
        
        # Create access logger
        access_logger = logging.getLogger("access")
        access_logger.setLevel(logging.INFO)
        access_logger.addHandler(access_file_handler)
        access_logger.propagate = False
        
        # Error log file handler
        error_log_file = self.log_dir / "error.log"
        error_file_handler = RotatingFileHandler(
            error_log_file,
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=10,
            encoding='utf-8'
        )
        error_file_handler.setLevel(logging.ERROR)
        error_file_handler.setFormatter(console_formatter)
        root_logger.addHandler(error_file_handler)
        
        logging.info("Logging configuration initialized")
        logging.info(f"Log level: {self.settings.log_level}")
        logging.info(f"Environment: {self.settings.environment}")


class JsonFormatter(logging.Formatter):
    """JSON formatter for structured logging in production."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, 'request_id'):
            log_data["request_id"] = record.request_id
        if hasattr(record, 'user_id'):
            log_data["user_id"] = record.user_id
        
        return json.dumps(log_data, ensure_ascii=False)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for logging HTTP requests and responses.
    
    Logs:
    - Request method, path, client IP
    - Response status code, processing time
    - Request/response headers (configurable)
    - Request/response body (development only)
    """
    
    def __init__(self, app: ASGIApp, settings: Settings):
        super().__init__(app)
        self.settings = settings
        self.access_logger = logging.getLogger("access")
        self.app_logger = logging.getLogger(__name__)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and log details."""
        # Generate request ID
        request_id = self._generate_request_id()
        
        # Log request
        start_time = datetime.now()
        client_ip = request.client.host if request.client else "unknown"
        
        self.access_logger.info(
            f"Request ID: {request_id} | "
            f"Method: {request.method} | "
            f"Path: {request.url.path} | "
            f"Client: {client_ip}"
        )
        
        # Log request body in development
        if self.settings.environment == "development" and request.method in ["POST", "PUT", "PATCH"]:
            try:
                body = await request.body()
                if body:
                    self.app_logger.debug(f"Request body: {body.decode('utf-8')[:500]}")
            except Exception:
                pass
        
        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            # Log exception
            self.app_logger.error(
                f"Request ID: {request_id} | Error processing request: {str(e)}",
                exc_info=True
            )
            raise
        
        # Calculate processing time
        process_time = (datetime.now() - start_time).total_seconds()
        
        # Log response
        self.access_logger.info(
            f"Request ID: {request_id} | "
            f"Status: {response.status_code} | "
            f"Duration: {process_time:.3f}s"
        )
        
        # Add custom headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(process_time)
        
        return response
    
    def _generate_request_id(self) -> str:
        """Generate unique request ID."""
        from uuid import uuid4
        return str(uuid4())


class PerformanceLogger:
    """
    Context manager for logging function/operation performance.
    
    Usage:
        with PerformanceLogger("database_query"):
            result = db.query(Model).all()
    """
    
    def __init__(self, operation_name: str, logger: logging.Logger = None):
        self.operation_name = operation_name
        self.logger = logger or logging.getLogger(__name__)
        self.start_time = None
    
    def __enter__(self):
        """Start performance tracking."""
        self.start_time = datetime.now()
        self.logger.debug(f"Starting operation: {self.operation_name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Log operation completion and duration."""
        duration = (datetime.now() - self.start_time).total_seconds()
        
        if exc_type is None:
            self.logger.info(
                f"Operation '{self.operation_name}' completed successfully in {duration:.3f}s"
            )
        else:
            self.logger.error(
                f"Operation '{self.operation_name}' failed after {duration:.3f}s: {exc_val}"
            )
        
        return False  # Don't suppress exception


def get_logger(name: str) -> logging.Logger:
    """
    Get logger instance with given name.
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Logger instance
    """
    return logging.getLogger(name)
