"""
API Router: Upload

MHTML file upload endpoints for single and batch processing.
Following Vote #005 API Architecture standards.

Team Assignment: Takeshi Yamamoto (MHTML Parser) + Elena Volkov (API)
"""

import asyncio
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import FileUploadException, ParserException, ValidationException, ErrorCode
from app.models.parsing_job import ParsingJob, JobStatus
from app.models.company import Company
from app.schemas.parsing_job import ParsingJobResponse
from app.schemas.response import SuccessResponse, MessageResponse, PaginatedResponse, create_pagination_meta
from app.services.mhtml_parser import MHTMLParserService

router = APIRouter(prefix="/upload", tags=["Upload"])

# File size limits (Vote #005)
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB
MAX_BATCH_FILES = 100
ALLOWED_CONTENT_TYPES = ["message/rfc822", "application/x-mimearchive", "multipart/related"]


async def validate_mhtml_file(file: UploadFile) -> None:
    """
    Validate uploaded MHTML file.
    
    Raises:
        FileUploadException: If file is invalid
    """
    # Check file extension
    if not file.filename or not file.filename.endswith('.mhtml'):
        raise FileUploadException(
            message="Invalid file type. Only .mhtml files are accepted",
            code=ErrorCode.INVALID_FILE_TYPE
        )
    
    # Check file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > MAX_FILE_SIZE:
        raise FileUploadException(
            message=f"File too large. Maximum size: {MAX_FILE_SIZE / (1024*1024):.0f} MB",
            code=ErrorCode.FILE_TOO_LARGE,
            status_code=413
        )
    
    if file_size == 0:
        raise FileUploadException(
            message="File is empty",
            code=ErrorCode.INVALID_FILE_TYPE
        )


async def process_mhtml_file(
    job_id: int,
    file_content: bytes,
    filename: str,
    db: AsyncSession
) -> None:
    """
    Background task to process MHTML file.
    
    Args:
        job_id: Parsing job ID
        file_content: MHTML file content
        filename: Original filename
        db: Database session
    """
    parser = MHTMLParserService()
    
    try:
        # Update job status
        result = await db.execute(
            select(ParsingJob).where(ParsingJob.id == job_id)
        )
        job = result.scalar_one()
        job.status = JobStatus.PROCESSING
        job.started_at = datetime.utcnow()
        await db.commit()
        
        # Parse MHTML file
        parsed_data = await parser.parse_mhtml_content(file_content, filename)
        
        # Get or create company
        company_result = await db.execute(
            select(Company).where(Company.symbol == parsed_data['symbol'])
        )
        company = company_result.scalar_one_or_none()
        
        if not company:
            # Create new company from parsed data
            company = Company(
                symbol=parsed_data['symbol'],
                name_fa=parsed_data.get('company_name_fa', parsed_data['symbol']),
                name_en=parsed_data.get('company_name_en')
            )
            db.add(company)
            await db.flush()
        
        # TODO: Create FinancialReport, BalanceSheet, IncomeStatement, etc.
        # This will be implemented in reports router
        
        # Update job as completed
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.utcnow()
        job.rows_processed = parsed_data.get('row_count', 0)
        job.error_message = None
        await db.commit()
        
    except Exception as e:
        # Update job as failed
        result = await db.execute(
            select(ParsingJob).where(ParsingJob.id == job_id)
        )
        job = result.scalar_one()
        job.status = JobStatus.FAILED
        job.completed_at = datetime.utcnow()
        job.error_message = str(e)
        await db.commit()
        
        raise


@router.post("/single", response_model=SuccessResponse[ParsingJobResponse], status_code=status.HTTP_202_ACCEPTED)
async def upload_single_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(..., description="MHTML file to upload"),
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[ParsingJobResponse]:
    """
    Upload a single MHTML file for processing.
    
    **File Requirements:**
    - Format: .mhtml extension
    - Max size: 100 MB
    - Content: Enigma panel financial report
    
    **Processing:**
    - File is validated immediately
    - Parsing happens in background
    - Returns job ID for status tracking
    
    **Returns:** Parsing job details
    
    **Raises:**
    - `400`: Invalid file type or format
    - `413`: File too large
    """
    # Validate file
    await validate_mhtml_file(file)
    
    # Read file content
    file_content = await file.read()
    
    # Create parsing job
    job = ParsingJob(
        filename=file.filename,
        file_size=len(file_content),
        status=JobStatus.PENDING,
        created_at=datetime.utcnow()
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)
    
    # Schedule background processing
    background_tasks.add_task(
        process_mhtml_file,
        job_id=job.id,
        file_content=file_content,
        filename=file.filename,
        db=db
    )
    
    return SuccessResponse(
        success=True,
        data=ParsingJobResponse.model_validate(job),
        meta={"message": "File uploaded successfully. Processing in background."}
    )


@router.post("/batch", response_model=SuccessResponse[List[ParsingJobResponse]], status_code=status.HTTP_202_ACCEPTED)
async def upload_batch_files(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(..., description="Multiple MHTML files"),
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[List[ParsingJobResponse]]:
    """
    Upload multiple MHTML files for batch processing.
    
    **Batch Requirements:**
    - Max files per batch: 100
    - Each file: Max 100 MB
    - All files validated before processing starts
    
    **Processing:**
    - All files validated first
    - Parsing happens in parallel (background)
    - Returns array of job IDs
    
    **Returns:** Array of parsing job details
    
    **Raises:**
    - `400`: Too many files or invalid files
    - `413`: One or more files too large
    """
    # Check batch size
    if len(files) > MAX_BATCH_FILES:
        raise ValidationException(
            message=f"Too many files. Maximum: {MAX_BATCH_FILES} files per batch",
            details=[{"field": "files", "message": f"Received {len(files)} files"}]
        )
    
    # Validate all files first
    for file in files:
        await validate_mhtml_file(file)
    
    # Create jobs for all files
    jobs = []
    file_contents = []
    
    for file in files:
        content = await file.read()
        file_contents.append((content, file.filename))
        
        job = ParsingJob(
            filename=file.filename,
            file_size=len(content),
            status=JobStatus.PENDING,
            created_at=datetime.utcnow()
        )
        db.add(job)
        jobs.append(job)
    
    await db.commit()
    
    # Refresh to get IDs
    for job in jobs:
        await db.refresh(job)
    
    # Schedule background processing for all files
    for job, (content, filename) in zip(jobs, file_contents):
        background_tasks.add_task(
            process_mhtml_file,
            job_id=job.id,
            file_content=content,
            filename=filename,
            db=db
        )
    
    return SuccessResponse(
        success=True,
        data=[ParsingJobResponse.model_validate(job) for job in jobs],
        meta={
            "message": f"{len(jobs)} files uploaded successfully. Processing in background.",
            "total_files": len(jobs)
        }
    )


@router.get("/jobs/{job_id}", response_model=SuccessResponse[ParsingJobResponse])
async def get_job_status(
    job_id: int,
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[ParsingJobResponse]:
    """
    Get status of a parsing job.
    
    **Parameters:**
    - `job_id`: Job identifier
    
    **Returns:** Job status and details
    
    **Raises:**
    - `404`: Job not found
    """
    result = await db.execute(
        select(ParsingJob).where(ParsingJob.id == job_id)
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found"
        )
    
    return SuccessResponse(
        success=True,
        data=ParsingJobResponse.model_validate(job)
    )


@router.get("/jobs", response_model=PaginatedResponse[ParsingJobResponse])
async def list_jobs(
    limit: int = 50,
    offset: int = 0,
    status_filter: JobStatus = None,
    db: AsyncSession = Depends(get_db)
) -> PaginatedResponse[ParsingJobResponse]:
    """
    List parsing jobs with pagination.
    
    **Filters:**
    - `status`: Filter by job status (pending, processing, completed, failed)
    
    **Pagination:**
    - `limit`: Items per page (default: 50)
    - `offset`: Items to skip (default: 0)
    
    **Returns:** Paginated list of jobs
    """
    # Build query
    query = select(ParsingJob)
    
    if status_filter:
        query = query.where(ParsingJob.status == status_filter)
    
    # Get total count
    from sqlalchemy import func
    count_query = select(func.count()).select_from(ParsingJob)
    if status_filter:
        count_query = count_query.where(ParsingJob.status == status_filter)
    
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()
    
    # Apply pagination
    query = query.order_by(ParsingJob.created_at.desc()).limit(limit).offset(offset)
    
    result = await db.execute(query)
    jobs = result.scalars().all()
    
    return PaginatedResponse(
        success=True,
        data=[ParsingJobResponse.model_validate(job) for job in jobs],
        meta=create_pagination_meta(total=total, limit=limit, offset=offset)
    )
