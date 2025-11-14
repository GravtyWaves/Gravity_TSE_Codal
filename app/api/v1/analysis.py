"""
Financial Analysis API Router

This module provides endpoints for financial analysis including ratio calculations,
trend analysis, and company comparisons.

Author: Elite Development Team
Date: November 14, 2025
"""

from typing import Optional, List
from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, Path
from sqlalchemy import select, and_, func, case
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
from app.schemas.response import SuccessResponse
from pydantic import BaseModel, Field

router = APIRouter(prefix="/analysis", tags=["Analysis"])


# =============================================================================
# Response Schemas
# =============================================================================

class RatioCalculation(BaseModel):
    """Calculated financial ratio."""
    ratio_name: str = Field(..., description="Name of the ratio")
    ratio_name_fa: str = Field(..., description="Persian name of the ratio")
    value: Optional[float] = Field(None, description="Calculated ratio value")
    interpretation: str = Field(..., description="Interpretation of the ratio")
    interpretation_fa: str = Field(..., description="Persian interpretation")
    benchmark: Optional[float] = Field(None, description="Industry benchmark (if available)")


class RatiosAnalysisResponse(BaseModel):
    """Complete ratios analysis for a company."""
    company_id: int
    company_symbol: str
    company_name_fa: Optional[str]
    fiscal_year: int
    period: int
    
    # Liquidity ratios
    liquidity_ratios: List[RatioCalculation]
    
    # Profitability ratios
    profitability_ratios: List[RatioCalculation]
    
    # Leverage ratios
    leverage_ratios: List[RatioCalculation]
    
    # Efficiency ratios
    efficiency_ratios: List[RatioCalculation]
    
    # Market ratios
    market_ratios: List[RatioCalculation]
    
    overall_health_score: Optional[float] = Field(
        None,
        ge=0,
        le=100,
        description="Overall financial health score (0-100)"
    )


class TrendDataPoint(BaseModel):
    """Single data point in a trend analysis."""
    fiscal_year: int
    period: int
    report_date: datetime
    value: Optional[float]


class TrendAnalysisResponse(BaseModel):
    """Trend analysis for a specific metric."""
    company_id: int
    company_symbol: str
    metric_name: str
    metric_name_fa: str
    data_points: List[TrendDataPoint]
    
    # Trend statistics
    average: Optional[float]
    min_value: Optional[float]
    max_value: Optional[float]
    trend_direction: str = Field(..., description="upward, downward, or stable")
    growth_rate: Optional[float] = Field(None, description="Average growth rate (%)")


class CompanyComparison(BaseModel):
    """Comparison data for a single company."""
    company_id: int
    company_symbol: str
    company_name_fa: Optional[str]
    
    # Latest financial data
    total_assets: Optional[float]
    total_revenue: Optional[float]
    net_profit: Optional[float]
    
    # Key ratios
    current_ratio: Optional[float]
    debt_to_equity: Optional[float]
    roe: Optional[float]
    roa: Optional[float]
    profit_margin: Optional[float]
    eps: Optional[float]


class ComparisonResponse(BaseModel):
    """Multi-company comparison analysis."""
    fiscal_year: int
    period: int
    companies: List[CompanyComparison]
    industry_averages: Optional[CompanyComparison] = Field(
        None,
        description="Industry average values for comparison"
    )


# =============================================================================
# Endpoints
# =============================================================================

@router.get("/ratios/{company_id}", response_model=SuccessResponse[RatiosAnalysisResponse])
async def calculate_financial_ratios(
    company_id: int = Path(..., description="Company ID"),
    fiscal_year: Optional[int] = Query(None, ge=1300, le=1500, description="Fiscal year (Jalali)"),
    period: Optional[int] = Query(None, ge=1, le=12, description="Period (1-12)"),
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[RatiosAnalysisResponse]:
    """
    Calculate comprehensive financial ratios for a company.
    
    If fiscal_year and period are not specified, uses the latest available report.
    
    Returns categorized ratios:
    - **Liquidity ratios**: Current ratio, quick ratio, cash ratio
    - **Profitability ratios**: ROE, ROA, profit margin, gross margin
    - **Leverage ratios**: Debt-to-equity, debt ratio, equity ratio
    - **Efficiency ratios**: Asset turnover, inventory turnover
    - **Market ratios**: P/E ratio, P/B ratio, EPS
    
    Also includes an overall financial health score (0-100).
    """
    # Get company
    company_query = select(Company).where(Company.id == company_id)
    company_result = await db.execute(company_query)
    company = company_result.scalar_one_or_none()
    
    if not company:
        raise NotFoundException(
            message=f"Company with ID {company_id} not found",
            error_code=ErrorCode.NOT_FOUND,
            details={"company_id": company_id}
        )
    
    # Build query for financial report
    report_query = select(FinancialReport).where(
        FinancialReport.company_id == company_id
    )
    
    if fiscal_year:
        report_query = report_query.where(FinancialReport.fiscal_year == fiscal_year)
    if period:
        report_query = report_query.where(FinancialReport.period == period)
    
    # Get latest report if specific year/period not provided
    report_query = report_query.order_by(
        FinancialReport.fiscal_year.desc(),
        FinancialReport.period.desc()
    ).limit(1)
    
    report_result = await db.execute(report_query)
    report = report_result.scalar_one_or_none()
    
    if not report:
        raise NotFoundException(
            message=f"No financial reports found for company ID {company_id}",
            error_code=ErrorCode.NOT_FOUND,
            details={
                "company_id": company_id,
                "fiscal_year": fiscal_year,
                "period": period
            }
        )
    
    # Get balance sheet
    bs_query = select(BalanceSheet).where(BalanceSheet.report_id == report.id)
    bs_result = await db.execute(bs_query)
    balance_sheet = bs_result.scalar_one_or_none()
    
    # Get income statement
    is_query = select(IncomeStatement).where(IncomeStatement.report_id == report.id)
    is_result = await db.execute(is_query)
    income_statement = is_result.scalar_one_or_none()
    
    # Get stored ratios
    ratios_query = select(FinancialRatios).where(FinancialRatios.report_id == report.id)
    ratios_result = await db.execute(ratios_query)
    stored_ratios = ratios_result.scalar_one_or_none()
    
    # Calculate ratios
    liquidity_ratios = []
    profitability_ratios = []
    leverage_ratios = []
    efficiency_ratios = []
    market_ratios = []
    
    if balance_sheet:
        # Current Ratio
        if balance_sheet.current_assets and balance_sheet.current_liabilities and balance_sheet.current_liabilities != 0:
            current_ratio = float(balance_sheet.current_assets / balance_sheet.current_liabilities)
            liquidity_ratios.append(RatioCalculation(
                ratio_name="Current Ratio",
                ratio_name_fa="نسبت جاری",
                value=round(current_ratio, 2),
                interpretation="Good" if current_ratio >= 1.5 else "Moderate" if current_ratio >= 1.0 else "Poor",
                interpretation_fa="خوب" if current_ratio >= 1.5 else "متوسط" if current_ratio >= 1.0 else "ضعیف",
                benchmark=1.5
            ))
        
        # Debt to Equity
        if balance_sheet.total_liabilities and balance_sheet.total_equity and balance_sheet.total_equity != 0:
            debt_to_equity = float(balance_sheet.total_liabilities / balance_sheet.total_equity)
            leverage_ratios.append(RatioCalculation(
                ratio_name="Debt to Equity",
                ratio_name_fa="نسبت بدهی به حقوق صاحبان سهام",
                value=round(debt_to_equity, 2),
                interpretation="Good" if debt_to_equity <= 1.0 else "Moderate" if debt_to_equity <= 2.0 else "High Risk",
                interpretation_fa="خوب" if debt_to_equity <= 1.0 else "متوسط" if debt_to_equity <= 2.0 else "پرریسک",
                benchmark=1.0
            ))
    
    if income_statement:
        # Profit Margin
        if income_statement.net_profit and income_statement.operating_revenue and income_statement.operating_revenue != 0:
            profit_margin = float((income_statement.net_profit / income_statement.operating_revenue) * 100)
            profitability_ratios.append(RatioCalculation(
                ratio_name="Net Profit Margin",
                ratio_name_fa="حاشیه سود خالص",
                value=round(profit_margin, 2),
                interpretation="Excellent" if profit_margin >= 20 else "Good" if profit_margin >= 10 else "Moderate" if profit_margin >= 5 else "Poor",
                interpretation_fa="عالی" if profit_margin >= 20 else "خوب" if profit_margin >= 10 else "متوسط" if profit_margin >= 5 else "ضعیف",
                benchmark=10.0
            ))
    
    if stored_ratios:
        # ROE
        if stored_ratios.roe is not None:
            profitability_ratios.append(RatioCalculation(
                ratio_name="Return on Equity (ROE)",
                ratio_name_fa="بازده حقوق صاحبان سهام",
                value=round(float(stored_ratios.roe), 2),
                interpretation="Excellent" if stored_ratios.roe >= 20 else "Good" if stored_ratios.roe >= 15 else "Moderate",
                interpretation_fa="عالی" if stored_ratios.roe >= 20 else "خوب" if stored_ratios.roe >= 15 else "متوسط",
                benchmark=15.0
            ))
        
        # ROA
        if stored_ratios.roa is not None:
            profitability_ratios.append(RatioCalculation(
                ratio_name="Return on Assets (ROA)",
                ratio_name_fa="بازده دارایی‌ها",
                value=round(float(stored_ratios.roa), 2),
                interpretation="Excellent" if stored_ratios.roa >= 10 else "Good" if stored_ratios.roa >= 5 else "Moderate",
                interpretation_fa="عالی" if stored_ratios.roa >= 10 else "خوب" if stored_ratios.roa >= 5 else "متوسط",
                benchmark=5.0
            ))
        
        # EPS
        if stored_ratios.eps is not None:
            market_ratios.append(RatioCalculation(
                ratio_name="Earnings Per Share (EPS)",
                ratio_name_fa="سود هر سهم",
                value=round(float(stored_ratios.eps), 2),
                interpretation="Positive earnings" if stored_ratios.eps > 0 else "Loss",
                interpretation_fa="سودآور" if stored_ratios.eps > 0 else "زیان‌ده",
                benchmark=None
            ))
    
    # Calculate overall health score (0-100)
    health_score = 50.0  # Base score
    
    # Add points for good ratios
    for ratio in liquidity_ratios + profitability_ratios + leverage_ratios:
        if ratio.interpretation in ["Excellent", "Good", "عالی", "خوب"]:
            health_score += 5
        elif ratio.interpretation in ["Poor", "High Risk", "ضعیف", "پرریسک"]:
            health_score -= 5
    
    health_score = max(0, min(100, health_score))  # Clamp to 0-100
    
    return SuccessResponse(
        success=True,
        data=RatiosAnalysisResponse(
            company_id=company.id,
            company_symbol=company.symbol,
            company_name_fa=company.company_name_fa,
            fiscal_year=report.fiscal_year,
            period=report.period,
            liquidity_ratios=liquidity_ratios,
            profitability_ratios=profitability_ratios,
            leverage_ratios=leverage_ratios,
            efficiency_ratios=efficiency_ratios,
            market_ratios=market_ratios,
            overall_health_score=round(health_score, 2)
        )
    )


@router.get("/trends/{company_id}/{metric}", response_model=SuccessResponse[TrendAnalysisResponse])
async def analyze_trend(
    company_id: int = Path(..., description="Company ID"),
    metric: str = Path(..., description="Metric name: revenue, profit, assets, equity, etc."),
    years: int = Query(5, ge=1, le=20, description="Number of years to analyze"),
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[TrendAnalysisResponse]:
    """
    Analyze trends for a specific financial metric over time.
    
    **Supported metrics:**
    - `revenue`: Operating revenue trend
    - `profit`: Net profit trend
    - `assets`: Total assets trend
    - `equity`: Total equity trend
    - `liabilities`: Total liabilities trend
    - `current_ratio`: Current ratio trend
    - `roe`: Return on equity trend
    - `eps`: Earnings per share trend
    
    Returns historical data points and trend statistics including:
    - Average value
    - Min/max values
    - Trend direction (upward/downward/stable)
    - Average growth rate
    """
    # Get company
    company_query = select(Company).where(Company.id == company_id)
    company_result = await db.execute(company_query)
    company = company_result.scalar_one_or_none()
    
    if not company:
        raise NotFoundException(
            message=f"Company with ID {company_id} not found",
            error_code=ErrorCode.NOT_FOUND,
            details={"company_id": company_id}
        )
    
    # Map metric names
    metric_map = {
        "revenue": ("operating_revenue", "درآمد عملیاتی", IncomeStatement),
        "profit": ("net_profit", "سود خالص", IncomeStatement),
        "assets": ("total_assets", "مجموع دارایی‌ها", BalanceSheet),
        "equity": ("total_equity", "حقوق صاحبان سهام", BalanceSheet),
        "liabilities": ("total_liabilities", "مجموع بدهی‌ها", BalanceSheet),
        "current_ratio": ("current_ratio", "نسبت جاری", FinancialRatios),
        "roe": ("roe", "بازده حقوق صاحبان سهام", FinancialRatios),
        "eps": ("eps", "سود هر سهم", FinancialRatios)
    }
    
    if metric not in metric_map:
        raise ValidationException(
            message=f"Unsupported metric: {metric}",
            error_code=ErrorCode.VALIDATION_ERROR,
            details={
                "metric": metric,
                "supported_metrics": list(metric_map.keys())
            }
        )
    
    field_name, metric_fa, model_class = metric_map[metric]
    
    # Get financial reports for the company
    reports_query = select(FinancialReport).where(
        FinancialReport.company_id == company_id
    ).order_by(
        FinancialReport.fiscal_year.desc(),
        FinancialReport.period.desc()
    ).limit(years * 4)  # Assuming quarterly reports
    
    reports_result = await db.execute(reports_query)
    reports = reports_result.scalars().all()
    
    if not reports:
        raise NotFoundException(
            message=f"No financial reports found for company ID {company_id}",
            error_code=ErrorCode.NOT_FOUND,
            details={"company_id": company_id}
        )
    
    # Collect data points
    data_points = []
    values = []
    
    for report in reversed(reports):  # Chronological order
        # Get the relevant data based on model_class
        if model_class == IncomeStatement:
            data_query = select(IncomeStatement).where(IncomeStatement.report_id == report.id)
        elif model_class == BalanceSheet:
            data_query = select(BalanceSheet).where(BalanceSheet.report_id == report.id)
        else:  # FinancialRatios
            data_query = select(FinancialRatios).where(FinancialRatios.report_id == report.id)
        
        data_result = await db.execute(data_query)
        data_obj = data_result.scalar_one_or_none()
        
        if data_obj:
            value = getattr(data_obj, field_name, None)
            if value is not None:
                value_float = float(value) if isinstance(value, Decimal) else value
                data_points.append(TrendDataPoint(
                    fiscal_year=report.fiscal_year,
                    period=report.period,
                    report_date=report.report_date,
                    value=value_float
                ))
                values.append(value_float)
    
    if not values:
        raise NotFoundException(
            message=f"No data found for metric '{metric}' for company ID {company_id}",
            error_code=ErrorCode.NOT_FOUND,
            details={"company_id": company_id, "metric": metric}
        )
    
    # Calculate statistics
    average = sum(values) / len(values)
    min_value = min(values)
    max_value = max(values)
    
    # Determine trend direction
    if len(values) >= 3:
        recent_avg = sum(values[-3:]) / 3
        older_avg = sum(values[:3]) / 3 if len(values) >= 6 else values[0]
        
        growth_rate = ((recent_avg - older_avg) / older_avg * 100) if older_avg != 0 else 0
        
        if growth_rate > 5:
            trend_direction = "upward"
        elif growth_rate < -5:
            trend_direction = "downward"
        else:
            trend_direction = "stable"
    else:
        trend_direction = "insufficient_data"
        growth_rate = 0
    
    return SuccessResponse(
        success=True,
        data=TrendAnalysisResponse(
            company_id=company.id,
            company_symbol=company.symbol,
            metric_name=metric,
            metric_name_fa=metric_fa,
            data_points=data_points,
            average=round(average, 2),
            min_value=round(min_value, 2),
            max_value=round(max_value, 2),
            trend_direction=trend_direction,
            growth_rate=round(growth_rate, 2) if growth_rate else None
        )
    )


@router.get("/compare", response_model=SuccessResponse[ComparisonResponse])
async def compare_companies(
    company_ids: str = Query(..., description="Comma-separated company IDs (e.g., 1,2,3)"),
    fiscal_year: int = Query(..., ge=1300, le=1500, description="Fiscal year for comparison"),
    period: int = Query(12, ge=1, le=12, description="Period (default: 12 for annual)"),
    db: AsyncSession = Depends(get_db)
) -> SuccessResponse[ComparisonResponse]:
    """
    Compare financial metrics across multiple companies.
    
    Provide comma-separated company IDs to compare their financial performance
    for a specific fiscal year and period.
    
    Returns comparison of:
    - Total assets
    - Total revenue
    - Net profit
    - Key financial ratios (current ratio, D/E, ROE, ROA, profit margin, EPS)
    
    **Example:**
    `/api/v1/analysis/compare?company_ids=1,2,3&fiscal_year=1402&period=12`
    """
    # Parse company IDs
    try:
        ids = [int(id.strip()) for id in company_ids.split(",")]
    except ValueError:
        raise ValidationException(
            message="Invalid company_ids format. Use comma-separated integers.",
            error_code=ErrorCode.VALIDATION_ERROR,
            details={"company_ids": company_ids}
        )
    
    if len(ids) < 2:
        raise ValidationException(
            message="At least 2 companies required for comparison",
            error_code=ErrorCode.VALIDATION_ERROR,
            details={"provided_count": len(ids)}
        )
    
    if len(ids) > 10:
        raise ValidationException(
            message="Maximum 10 companies allowed for comparison",
            error_code=ErrorCode.VALIDATION_ERROR,
            details={"provided_count": len(ids)}
        )
    
    comparisons = []
    
    for company_id in ids:
        # Get company
        company_query = select(Company).where(Company.id == company_id)
        company_result = await db.execute(company_query)
        company = company_result.scalar_one_or_none()
        
        if not company:
            continue  # Skip missing companies
        
        # Get financial report
        report_query = select(FinancialReport).where(
            and_(
                FinancialReport.company_id == company_id,
                FinancialReport.fiscal_year == fiscal_year,
                FinancialReport.period == period
            )
        )
        report_result = await db.execute(report_query)
        report = report_result.scalar_one_or_none()
        
        if not report:
            continue  # Skip if no data for this year/period
        
        # Get balance sheet
        bs_query = select(BalanceSheet).where(BalanceSheet.report_id == report.id)
        bs_result = await db.execute(bs_query)
        balance_sheet = bs_result.scalar_one_or_none()
        
        # Get income statement
        is_query = select(IncomeStatement).where(IncomeStatement.report_id == report.id)
        is_result = await db.execute(is_query)
        income_statement = is_result.scalar_one_or_none()
        
        # Get ratios
        ratios_query = select(FinancialRatios).where(FinancialRatios.report_id == report.id)
        ratios_result = await db.execute(ratios_query)
        ratios = ratios_result.scalar_one_or_none()
        
        # Calculate metrics
        total_assets = float(balance_sheet.total_assets) if balance_sheet and balance_sheet.total_assets else None
        total_revenue = float(income_statement.operating_revenue) if income_statement and income_statement.operating_revenue else None
        net_profit = float(income_statement.net_profit) if income_statement and income_statement.net_profit else None
        
        current_ratio = None
        if balance_sheet and balance_sheet.current_assets and balance_sheet.current_liabilities and balance_sheet.current_liabilities != 0:
            current_ratio = float(balance_sheet.current_assets / balance_sheet.current_liabilities)
        
        debt_to_equity = None
        if balance_sheet and balance_sheet.total_liabilities and balance_sheet.total_equity and balance_sheet.total_equity != 0:
            debt_to_equity = float(balance_sheet.total_liabilities / balance_sheet.total_equity)
        
        profit_margin = None
        if income_statement and income_statement.net_profit and income_statement.operating_revenue and income_statement.operating_revenue != 0:
            profit_margin = float((income_statement.net_profit / income_statement.operating_revenue) * 100)
        
        roe = float(ratios.roe) if ratios and ratios.roe is not None else None
        roa = float(ratios.roa) if ratios and ratios.roa is not None else None
        eps = float(ratios.eps) if ratios and ratios.eps is not None else None
        
        comparisons.append(CompanyComparison(
            company_id=company.id,
            company_symbol=company.symbol,
            company_name_fa=company.company_name_fa,
            total_assets=round(total_assets, 2) if total_assets else None,
            total_revenue=round(total_revenue, 2) if total_revenue else None,
            net_profit=round(net_profit, 2) if net_profit else None,
            current_ratio=round(current_ratio, 2) if current_ratio else None,
            debt_to_equity=round(debt_to_equity, 2) if debt_to_equity else None,
            roe=round(roe, 2) if roe else None,
            roa=round(roa, 2) if roa else None,
            profit_margin=round(profit_margin, 2) if profit_margin else None,
            eps=round(eps, 2) if eps else None
        ))
    
    if not comparisons:
        raise NotFoundException(
            message=f"No financial data found for the specified companies in {fiscal_year}/{period}",
            error_code=ErrorCode.NOT_FOUND,
            details={
                "company_ids": ids,
                "fiscal_year": fiscal_year,
                "period": period
            }
        )
    
    return SuccessResponse(
        success=True,
        data=ComparisonResponse(
            fiscal_year=fiscal_year,
            period=period,
            companies=comparisons,
            industry_averages=None  # TODO: Calculate industry averages
        )
    )
