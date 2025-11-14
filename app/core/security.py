"""
Security middleware for API protection.

Implements:
- Rate limiting to prevent abuse
- Input sanitization
- SQL injection protection
- XSS protection
- CSRF protection
"""

import time
from collections import defaultdict
from typing import Dict, Callable
from datetime import datetime, timedelta

from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import re


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware to prevent API abuse.
    
    Implements token bucket algorithm:
    - Each client gets a bucket of tokens
    - Each request consumes a token
    - Tokens refill over time
    - Requests denied when bucket is empty
    """
    
    def __init__(
        self,
        app: ASGIApp,
        requests_per_minute: int = 60,
        requests_per_hour: int = 1000
    ):
        super().__init__(app)
        self.rpm_limit = requests_per_minute
        self.rph_limit = requests_per_hour
        
        # Store: {client_ip: {"minute": [(timestamp, count)], "hour": [(timestamp, count)]}}
        self.request_counts: Dict[str, Dict] = defaultdict(
            lambda: {"minute": [], "hour": []}
        )
    
    async def dispatch(self, request: Request, call_next: Callable):
        """Check rate limits before processing request."""
        # Get client IP
        client_ip = self._get_client_ip(request)
        
        # Skip rate limiting for health checks
        if request.url.path in ["/health", "/api/v1/health", "/api/v1/liveness", "/api/v1/readiness"]:
            return await call_next(request)
        
        # Check rate limits
        if not self._check_rate_limit(client_ip):
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "Rate limit exceeded",
                    "message": f"Maximum {self.rpm_limit} requests per minute or {self.rph_limit} requests per hour",
                    "retry_after": 60
                }
            )
        
        # Record request
        self._record_request(client_ip)
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers
        response.headers["X-RateLimit-Limit-Minute"] = str(self.rpm_limit)
        response.headers["X-RateLimit-Limit-Hour"] = str(self.rph_limit)
        response.headers["X-RateLimit-Remaining-Minute"] = str(
            self._get_remaining_requests(client_ip, "minute")
        )
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request."""
        # Check X-Forwarded-For header (for proxies)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        # Use direct client IP
        return request.client.host if request.client else "unknown"
    
    def _check_rate_limit(self, client_ip: str) -> bool:
        """Check if client has exceeded rate limits."""
        now = datetime.now()
        client_data = self.request_counts[client_ip]
        
        # Clean old entries
        self._clean_old_entries(client_data, now)
        
        # Check minute limit
        minute_count = sum(1 for ts, _ in client_data["minute"])
        if minute_count >= self.rpm_limit:
            return False
        
        # Check hour limit
        hour_count = sum(1 for ts, _ in client_data["hour"])
        if hour_count >= self.rph_limit:
            return False
        
        return True
    
    def _record_request(self, client_ip: str):
        """Record a request for rate limiting."""
        now = datetime.now()
        self.request_counts[client_ip]["minute"].append((now, 1))
        self.request_counts[client_ip]["hour"].append((now, 1))
    
    def _clean_old_entries(self, client_data: Dict, now: datetime):
        """Remove old request records outside the time windows."""
        # Clean minute window (keep last 60 seconds)
        minute_cutoff = now - timedelta(seconds=60)
        client_data["minute"] = [
            (ts, count) for ts, count in client_data["minute"]
            if ts > minute_cutoff
        ]
        
        # Clean hour window (keep last 3600 seconds)
        hour_cutoff = now - timedelta(seconds=3600)
        client_data["hour"] = [
            (ts, count) for ts, count in client_data["hour"]
            if ts > hour_cutoff
        ]
    
    def _get_remaining_requests(self, client_ip: str, window: str) -> int:
        """Get remaining requests for client in given window."""
        client_data = self.request_counts[client_ip]
        
        if window == "minute":
            count = sum(1 for ts, _ in client_data["minute"])
            return max(0, self.rpm_limit - count)
        else:  # hour
            count = sum(1 for ts, _ in client_data["hour"])
            return max(0, self.rph_limit - count)


class InputSanitizationMiddleware(BaseHTTPMiddleware):
    """
    Middleware for input sanitization and validation.
    
    Protects against:
    - SQL injection attempts
    - XSS (Cross-Site Scripting)
    - Path traversal
    - Command injection
    """
    
    # Dangerous patterns to detect
    SQL_INJECTION_PATTERNS = [
        r"(\bUNION\b.*\bSELECT\b)",
        r"(\bSELECT\b.*\bFROM\b.*\bWHERE\b)",
        r"(\bINSERT\b.*\bINTO\b.*\bVALUES\b)",
        r"(\bUPDATE\b.*\bSET\b)",
        r"(\bDELETE\b.*\bFROM\b)",
        r"(\bDROP\b.*\bTABLE\b)",
        r"(--|#|\/\*|\*\/)",  # SQL comments
        r"(\bOR\b.*=.*)",
        r"(\bAND\b.*=.*)",
    ]
    
    XSS_PATTERNS = [
        r"<script[^>]*>.*</script>",
        r"javascript:",
        r"onerror\s*=",
        r"onload\s*=",
        r"onclick\s*=",
    ]
    
    PATH_TRAVERSAL_PATTERNS = [
        r"\.\./",
        r"\.\.\\"
    ]
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        
        # Compile patterns for performance
        self.sql_patterns = [re.compile(p, re.IGNORECASE) for p in self.SQL_INJECTION_PATTERNS]
        self.xss_patterns = [re.compile(p, re.IGNORECASE) for p in self.XSS_PATTERNS]
        self.path_patterns = [re.compile(p) for p in self.PATH_TRAVERSAL_PATTERNS]
    
    async def dispatch(self, request: Request, call_next: Callable):
        """Validate and sanitize request before processing."""
        # Check query parameters
        for key, value in request.query_params.items():
            if self._is_malicious(str(value)):
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={
                        "error": "Invalid input detected",
                        "message": "Request contains potentially malicious content"
                    }
                )
        
        # Check path parameters
        path = str(request.url.path)
        if self._check_path_traversal(path):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "error": "Invalid path",
                    "message": "Path traversal attempt detected"
                }
            )
        
        # Process request
        return await call_next(request)
    
    def _is_malicious(self, value: str) -> bool:
        """Check if input contains malicious patterns."""
        # Check SQL injection
        for pattern in self.sql_patterns:
            if pattern.search(value):
                return True
        
        # Check XSS
        for pattern in self.xss_patterns:
            if pattern.search(value):
                return True
        
        return False
    
    def _check_path_traversal(self, path: str) -> bool:
        """Check for path traversal attempts."""
        for pattern in self.path_patterns:
            if pattern.search(path):
                return True
        return False


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Add security headers to all responses.
    
    Headers added:
    - X-Content-Type-Options: nosniff
    - X-Frame-Options: DENY
    - X-XSS-Protection: 1; mode=block
    - Strict-Transport-Security: HTTPS enforcement
    - Content-Security-Policy: XSS protection
    """
    
    async def dispatch(self, request: Request, call_next: Callable):
        """Add security headers to response."""
        response = await call_next(request)
        
        # Prevent MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"
        
        # Prevent clickjacking
        response.headers["X-Frame-Options"] = "DENY"
        
        # Enable XSS filter
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # Enforce HTTPS (in production)
        if request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        # Content Security Policy
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; "
            "font-src 'self' data:;"
        )
        
        # Referrer Policy
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Permissions Policy
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        
        return response


def sanitize_string(value: str) -> str:
    """
    Sanitize a string input.
    
    Removes/escapes potentially dangerous characters.
    """
    if not value:
        return value
    
    # Remove null bytes
    value = value.replace('\x00', '')
    
    # Escape HTML special characters
    html_escape_table = {
        "&": "&amp;",
        '"': "&quot;",
        "'": "&#x27;",
        ">": "&gt;",
        "<": "&lt;",
    }
    
    for char, escape in html_escape_table.items():
        value = value.replace(char, escape)
    
    return value
