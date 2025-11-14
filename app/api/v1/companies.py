"""
API Router: Companies

CRUD endpoints for company management.
Following Vote #005 API Architecture standards.

Team Assignment: Elena Volkov (Backend Developer)
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import NotFoundException, ValidationException
from app.models.company import Company
from app.schemas.company import (
    CompanyCreate,
    CompanyUpdate,
    CompanyResponse,
    CompanyListItem,
    CompanyFilter
)
from app.schemas.response import (
    SuccessResponse,
    PaginatedResponse,
    MessageResponse,
    PaginationParams,
    create_pagination_meta
)

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.get("", response_model=PaginatedResponse[CompanyListItem])
async def list_companies(
    # Pagination
    limit: int = Query(50, ge=1, le=1000, description="Number of items to return"),
    offset: int = Query(0, ge=0, description="Number of items to skip"),
    
    # Filters
    symbol: Optional[str] = Query(None, description="Filter by exact symbol"),
    search: Optional[str] = Query(None, description="Search in company names"),
    industry_fa: Optional[str] = Query(None, description="Filter by industry (Persian)"),
    sector_fa: Optional[str] = Query(None, description="Filter by sector (Persian)"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    
    db: AsyncSession = Depends(get_db)
) -> PaginatedResponse[CompanyListItem]:
    """
    List all companies with pagination and filtering.
    
    **Filters:**
    - `symbol`: Exact match on stock symbol
    - `search`: Search in Persian or English company names
    - `industry_fa`: Filter by industry
    - `sector_fa`: Filter by sector
    - `is_active`: Filter by active status
    
    **Pagination:**
    - `limit`: Items per page (default: 50, max: 1000)
    - `offset`: Items to skip (default: 0)
    
    **Returns:** Paginated list of companies with metadata
    """
    # Build query
    query = select(Company)
    
    # Apply filters
    if symbol:
        query = query.where(Company.symbol == symbol)
    
    if search:
        search_filter = or_(
            Company.name_fa.ilike(f"%{search}%"),
            Company.name_en.ilike(f"%{search}%")
        )
        query = query.where(search_filter)
    
    if industry_fa:
        query = query.where(Company.industry_fa == industry_fa)
    
    if sector_fa:
        query = query.where(Company.sector_fa == sector_fa)
    
    if is_active is not None:
        query = query.where(Company.is_active == is_active)
    
    # Get total count
    count_query = select(func.count()).select_from(Company)
    if symbol or search or industry_fa or sector_fa or is_active is not None:
        # Apply same filters to count query
        count_query = select(func.count()).select_from(query.subquery())
    
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()
    
    # Apply pagination and ordering
    query = query.order_by(Company.symbol).limit(limit).offset(offset)
    
    # Execute query
    result = await db.execute(query)
    companies = result.scalars().all()
    
    # Create response
    return PaginatedResponse(
        success=True,
        data=[CompanyListItem.model_validate(company) for company in companies],
        meta=create_pagination_meta(total=total, limit=limit, offset=offset)
    )


@router.get("/{company_id}", response_model=SuccessResponse[CompanyResponse])
async def get_company(
    company_id: int,
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[CompanyResponse]:
    """
    Get a single company by ID.
    
    **Parameters:**
    - `company_id`: Unique company identifier
    
    **Returns:** Company details
    
    **Raises:**
    - `404`: Company not found
    """
    result = await db.execute(
        select(Company).where(Company.id == company_id)
    )
    company = result.scalar_one_or_none()
    
    if not company:
        raise NotFoundException(
            message=f"Company with ID {company_id} not found"
        )
    
    return SuccessResponse(
        success=True,
        data=CompanyResponse.model_validate(company)
    )


@router.post("", response_model=SuccessResponse[CompanyResponse], status_code=status.HTTP_201_CREATED)
async def create_company(
    company_data: CompanyCreate,
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[CompanyResponse]:
    """
    Create a new company.
    
    **Request Body:** CompanyCreate schema
    
    **Returns:** Created company with ID
    
    **Raises:**
    - `400`: Validation error or duplicate symbol
    """
    # Check if symbol already exists
    existing = await db.execute(
        select(Company).where(Company.symbol == company_data.symbol)
    )
    if existing.scalar_one_or_none():
        raise ValidationException(
            message=f"Company with symbol '{company_data.symbol}' already exists",
            details=[{"field": "symbol", "message": "Symbol must be unique"}]
        )
    
    # Create new company
    company = Company(**company_data.model_dump())
    db.add(company)
    await db.commit()
    await db.refresh(company)
    
    return SuccessResponse(
        success=True,
        data=CompanyResponse.model_validate(company)
    )


@router.put("/{company_id}", response_model=SuccessResponse[CompanyResponse])
async def update_company(
    company_id: int,
    company_data: CompanyUpdate,
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[CompanyResponse]:
    """
    Update an existing company.
    
    **Parameters:**
    - `company_id`: Company to update
    
    **Request Body:** CompanyUpdate schema (all fields optional)
    
    **Returns:** Updated company
    
    **Raises:**
    - `404`: Company not found
    - `400`: Validation error or duplicate symbol
    """
    # Get existing company
    result = await db.execute(
        select(Company).where(Company.id == company_id)
    )
    company = result.scalar_one_or_none()
    
    if not company:
        raise NotFoundException(
            message=f"Company with ID {company_id} not found"
        )
    
    # Check symbol uniqueness if changing
    update_data = company_data.model_dump(exclude_unset=True)
    if "symbol" in update_data and update_data["symbol"] != company.symbol:
        existing = await db.execute(
            select(Company).where(Company.symbol == update_data["symbol"])
        )
        if existing.scalar_one_or_none():
            raise ValidationException(
                message=f"Company with symbol '{update_data['symbol']}' already exists",
                details=[{"field": "symbol", "message": "Symbol must be unique"}]
            )
    
    # Update fields
    for field, value in update_data.items():
        setattr(company, field, value)
    
    await db.commit()
    await db.refresh(company)
    
    return SuccessResponse(
        success=True,
        data=CompanyResponse.model_validate(company)
    )


@router.delete("/{company_id}", response_model=MessageResponse)
async def delete_company(
    company_id: int,
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """
    Delete a company.
    
    **Parameters:**
    - `company_id`: Company to delete
    
    **Returns:** Success message
    
    **Raises:**
    - `404`: Company not found
    
    **Note:** This will fail if company has associated financial reports (foreign key constraint).
    """
    result = await db.execute(
        select(Company).where(Company.id == company_id)
    )
    company = result.scalar_one_or_none()
    
    if not company:
        raise NotFoundException(
            message=f"Company with ID {company_id} not found"
        )
    
    await db.delete(company)
    await db.commit()
    
    return MessageResponse(
        success=True,
        message=f"Company '{company.symbol}' deleted successfully",
        meta={"deleted_id": company_id}
    )
