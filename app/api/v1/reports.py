"""
Financial Reports API Router

This module provides endpoints for accessing financial reports data including
balance sheets, income statements, and financial ratios.

Author: Elite Development Team
Date: November 14, 2025
"""

from typing import Optional, List
from datetime import datetime

from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy import select, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.exceptions import (
    NotFoundException,
    ValidationException,
    ErrorCode
)
from app.models.financial_report import FinancialReport
from app.models.balance_sheet import BalanceSheet
from app.models.income_statement import IncomeStatement
from app.models.financial_ratios import FinancialRatios
from app.models.company import Company
from app.models.report_type import ReportType
from app.schemas.financial_report import (
    FinancialReportResponse,
    FinancialReportListItem
)
from app.schemas.balance_sheet import BalanceSheetResponse
from app.schemas.income_statement import IncomeStatementResponse
from app.schemas.financial_ratios import FinancialRatiosResponse
from app.schemas.response import (
    PaginatedResponse,
    SuccessResponse,
    create_pagination_meta
)

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("", response_model=PaginatedResponse[FinancialReportListItem])
async def list_financial_reports(
    symbol: Optional[str] = Query(None, description="Filter by company symbol (e.g., کاوه)"),
    company_id: Optional[int] = Query(None, description="Filter by company ID"),
    report_type: Optional[str] = Query(None, description="Filter by report type (e.g., ترازنامه)"),
    report_type_id: Optional[int] = Query(None, description="Filter by report type ID"),
    fiscal_year: Optional[int] = Query(None, ge=1300, le=1500, description="Filter by fiscal year (Jalali)"),
    period: Optional[int] = Query(None, ge=1, le=12, description="Filter by period (1-12)"),
    from_date: Optional[datetime] = Query(None, description="Filter reports from this date"),
    to_date: Optional[datetime] = Query(None, description="Filter reports to this date"),
    limit: int = Query(50, ge=1, le=1000, description="Number of items per page"),
    offset: int = Query(0, ge=0, description="Number of items to skip"),
    db: AsyncSession = Depends(get_db)
) -> PaginatedResponse[FinancialReportListItem]:
    """
    List financial reports with filtering and pagination.
    
    Filter by company symbol, report type, fiscal year, period, or date range.
    Returns paginated list of reports with basic information.
    
    **Examples:**
    - `/api/v1/reports?symbol=کاوه&fiscal_year=1402`
    - `/api/v1/reports?report_type=ترازنامه&limit=20`
    - `/api/v1/reports?from_date=2024-01-01&to_date=2024-12-31`
    """
    # Build query
    query = select(FinancialReport).options(
        selectinload(FinancialReport.company),
        selectinload(FinancialReport.report_type)
    )
    
    # Apply filters
    filters = []
    
    if symbol:
        # Join with company table to filter by symbol
        query = query.join(Company)
        filters.append(Company.symbol == symbol)
    
    if company_id:
        filters.append(FinancialReport.company_id == company_id)
    
    if report_type:
        # Join with report_type table to filter by name
        query = query.join(ReportType)
        filters.append(
            or_(
                ReportType.type_name_fa == report_type,
                ReportType.type_name_en == report_type
            )
        )
    
    if report_type_id:
        filters.append(FinancialReport.report_type_id == report_type_id)
    
    if fiscal_year:
        filters.append(FinancialReport.fiscal_year == fiscal_year)
    
    if period:
        filters.append(FinancialReport.period == period)
    
    if from_date:
        filters.append(FinancialReport.report_date >= from_date)
    
    if to_date:
        filters.append(FinancialReport.report_date <= to_date)
    
    if filters:
        query = query.where(and_(*filters))
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination
    query = query.offset(offset).limit(limit).order_by(
        FinancialReport.report_date.desc(),
        FinancialReport.fiscal_year.desc(),
        FinancialReport.period.desc()
    )
    
    # Execute query
    result = await db.execute(query)
    reports = result.scalars().all()
    
    # Convert to response schema
    items = [
        FinancialReportListItem(
            id=report.id,
            company_id=report.company_id,
            company_symbol=report.company.symbol if report.company else None,
            company_name_fa=report.company.company_name_fa if report.company else None,
            company_name_en=report.company.company_name_en if report.company else None,
            report_type_id=report.report_type_id,
            report_type_fa=report.report_type.type_name_fa if report.report_type else None,
            report_type_en=report.report_type.type_name_en if report.report_type else None,
            fiscal_year=report.fiscal_year,
            period=report.period,
            report_date=report.report_date,
            is_audited=report.is_audited,
            is_consolidated=report.is_consolidated,
            created_at=report.created_at
        )
        for report in reports
    ]
    
    return PaginatedResponse(
        success=True,
        data=items,
        meta=create_pagination_meta(
            total=total,
            limit=limit,
            offset=offset
        )
    )


@router.get("/{report_id}", response_model=SuccessResponse[FinancialReportResponse])
async def get_financial_report(
    report_id: int,
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[FinancialReportResponse]:
    """
    Get detailed information about a specific financial report.
    
    Returns complete report data including company information,
    report type, fiscal year, period, and all metadata.
    
    **Raises:**
    - 404: Report not found
    """
    query = select(FinancialReport).options(
        selectinload(FinancialReport.company),
        selectinload(FinancialReport.report_type)
    ).where(FinancialReport.id == report_id)
    
    result = await db.execute(query)
    report = result.scalar_one_or_none()
    
    if not report:
        raise NotFoundException(
            message=f"Financial report with ID {report_id} not found",
            error_code=ErrorCode.NOT_FOUND,
            details={"report_id": report_id}
        )
    
    return SuccessResponse(
        success=True,
        data=FinancialReportResponse.model_validate(report)
    )


@router.get("/{report_id}/balance-sheet", response_model=SuccessResponse[BalanceSheetResponse])
async def get_balance_sheet(
    report_id: int,
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[BalanceSheetResponse]:
    """
    Get balance sheet data for a specific financial report.
    
    Returns detailed balance sheet information including:
    - Assets (current and non-current)
    - Liabilities (current and non-current)
    - Equity
    - All line items with values
    
    **Raises:**
    - 404: Report not found or balance sheet not available
    """
    # First, verify report exists
    report_query = select(FinancialReport).where(FinancialReport.id == report_id)
    report_result = await db.execute(report_query)
    report = report_result.scalar_one_or_none()
    
    if not report:
        raise NotFoundException(
            message=f"Financial report with ID {report_id} not found",
            error_code=ErrorCode.NOT_FOUND,
            details={"report_id": report_id}
        )
    
    # Get balance sheet data
    query = select(BalanceSheet).where(BalanceSheet.report_id == report_id)
    result = await db.execute(query)
    balance_sheet = result.scalar_one_or_none()
    
    if not balance_sheet:
        raise NotFoundException(
            message=f"Balance sheet data not available for report ID {report_id}",
            error_code=ErrorCode.NOT_FOUND,
            details={"report_id": report_id, "data_type": "balance_sheet"}
        )
    
    return SuccessResponse(
        success=True,
        data=BalanceSheetResponse.model_validate(balance_sheet)
    )


@router.get("/{report_id}/income-statement", response_model=SuccessResponse[IncomeStatementResponse])
async def get_income_statement(
    report_id: int,
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[IncomeStatementResponse]:
    """
    Get income statement data for a specific financial report.
    
    Returns detailed income statement information including:
    - Operating revenue
    - Cost of goods sold
    - Operating expenses
    - Operating profit/loss
    - Non-operating income/expenses
    - Net profit/loss
    - Earnings per share (EPS)
    
    **Raises:**
    - 404: Report not found or income statement not available
    """
    # First, verify report exists
    report_query = select(FinancialReport).where(FinancialReport.id == report_id)
    report_result = await db.execute(report_query)
    report = report_result.scalar_one_or_none()
    
    if not report:
        raise NotFoundException(
            message=f"Financial report with ID {report_id} not found",
            error_code=ErrorCode.NOT_FOUND,
            details={"report_id": report_id}
        )
    
    # Get income statement data
    query = select(IncomeStatement).where(IncomeStatement.report_id == report_id)
    result = await db.execute(query)
    income_statement = result.scalar_one_or_none()
    
    if not income_statement:
        raise NotFoundException(
            message=f"Income statement data not available for report ID {report_id}",
            error_code=ErrorCode.NOT_FOUND,
            details={"report_id": report_id, "data_type": "income_statement"}
        )
    
    return SuccessResponse(
        success=True,
        data=IncomeStatementResponse.model_validate(income_statement)
    )


@router.get("/{report_id}/ratios", response_model=SuccessResponse[FinancialRatiosResponse])
async def get_financial_ratios(
    report_id: int,
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[FinancialRatiosResponse]:
    """
    Get financial ratios for a specific financial report.
    
    Returns calculated financial ratios including:
    - Liquidity ratios (current ratio, quick ratio)
    - Profitability ratios (ROE, ROA, profit margin)
    - Leverage ratios (debt-to-equity, debt ratio)
    - Efficiency ratios (asset turnover, inventory turnover)
    - Market ratios (P/E ratio, P/B ratio, EPS)
    
    **Raises:**
    - 404: Report not found or ratios not available
    """
    # First, verify report exists
    report_query = select(FinancialReport).where(FinancialReport.id == report_id)
    report_result = await db.execute(report_query)
    report = report_result.scalar_one_or_none()
    
    if not report:
        raise NotFoundException(
            message=f"Financial report with ID {report_id} not found",
            error_code=ErrorCode.NOT_FOUND,
            details={"report_id": report_id}
        )
    
    # Get financial ratios data
    query = select(FinancialRatios).where(FinancialRatios.report_id == report_id)
    result = await db.execute(query)
    ratios = result.scalar_one_or_none()
    
    if not ratios:
        raise NotFoundException(
            message=f"Financial ratios data not available for report ID {report_id}",
            error_code=ErrorCode.NOT_FOUND,
            details={"report_id": report_id, "data_type": "financial_ratios"}
        )
    
    return SuccessResponse(
        success=True,
        data=FinancialRatiosResponse.model_validate(ratios)
    )
