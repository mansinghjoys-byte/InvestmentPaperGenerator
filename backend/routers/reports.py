from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from uuid import UUID

from database.connection import get_db
from services.report_service import ReportService
from auth.middleware import get_current_user, security
import schemas

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/create", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_report(
    report_data: schemas.ReportCreate,
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Create a new investment analysis report"""
    try:
        report = await ReportService.create_report(
            db=db,
            user_id=current_user['user_id'],
            report_data=report_data
        )
        
        return {
            "report_id": str(report.id),
            "status": report.status.value,
            "message": "Report created successfully. Analysis has started.",
            "estimated_completion_time": 300  # 5 minutes estimate
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create report: {str(e)}"
        )


@router.get("/{report_id}", response_model=schemas.ReportSummary)
async def get_report(
    report_id: UUID,
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Get report summary"""
    report = await ReportService.get_report(
        db=db,
        report_id=report_id,
        user_id=current_user['user_id']
    )
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    return report


@router.get("/list", response_model=schemas.ReportListResponse)
async def list_reports(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """List user's reports"""
    reports, total = await ReportService.list_user_reports(
        db=db,
        user_id=current_user['user_id'],
        page=page,
        limit=limit,
        status=status
    )
    
    return {
        "reports": reports,
        "total": total,
        "page": page,
        "limit": limit
    }


@router.delete("/{report_id}")
async def delete_report(
    report_id: UUID,
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Delete a report"""
    success = await ReportService.delete_report(
        db=db,
        report_id=report_id,
        user_id=current_user['user_id']
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    return {"message": "Report deleted successfully"}
