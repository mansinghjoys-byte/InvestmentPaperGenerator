from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update, delete as sql_delete
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timedelta

from database.connection import get_db
from database.models import User, Report, AnalysisCategory, AnalysisCheck, AdminSettings, CheckWeights, APIUsage, UserRole
from auth.middleware import get_current_user, security, require_admin
from services.user_service import UserService
import schemas

router = APIRouter(prefix="/admin", tags=["Admin"])


# ============================================================================
# USER MANAGEMENT
# ============================================================================

@router.get("/users", response_model=dict)
async def list_all_users(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    search: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """List all users (Admin only)"""
    # Check admin permissions
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Build query
    query = select(User)
    
    if search:
        query = query.where(
            (User.email.ilike(f"%{search}%")) | 
            (User.full_name.ilike(f"%{search}%"))
        )
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar()
    
    # Paginate
    query = query.offset((page - 1) * limit).limit(limit).order_by(User.created_at.desc())
    result = await db.execute(query)
    users = result.scalars().all()
    
    return {
        "users": [
            {
                "id": str(user.id),
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role.value,
                "is_active": user.is_active,
                "created_at": user.created_at.isoformat(),
                "last_login": user.last_login.isoformat() if user.last_login else None
            }
            for user in users
        ],
        "total": total,
        "page": page,
        "limit": limit
    }


@router.get("/users/{user_id}", response_model=dict)
async def get_user_details(
    user_id: UUID,
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Get user details with reports (Admin only)"""
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Get user
    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get user's reports
    reports_query = select(Report).where(Report.user_id == user_id).order_by(Report.created_at.desc())
    reports_result = await db.execute(reports_query)
    reports = reports_result.scalars().all()
    
    return {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.value,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat(),
        "updated_at": user.updated_at.isoformat(),
        "last_login": user.last_login.isoformat() if user.last_login else None,
        "reports": [
            {
                "id": str(report.id),
                "company_name": report.company_name,
                "status": report.status.value,
                "overall_score": float(report.overall_score) if report.overall_score else None,
                "recommendation": report.recommendation.value if report.recommendation else None,
                "created_at": report.created_at.isoformat()
            }
            for report in reports
        ]
    }


@router.put("/users/{user_id}", response_model=dict)
async def update_user(
    user_id: UUID,
    user_data: schemas.AdminUserUpdate,
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Update user (role, is_active) - Admin only"""
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Build update dict
    update_data = {}
    if user_data.role is not None:
        update_data['role'] = user_data.role
    if user_data.is_active is not None:
        update_data['is_active'] = user_data.is_active
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No update data provided"
        )
    
    # Update user
    query = update(User).where(User.id == user_id).values(**update_data).returning(User)
    result = await db.execute(query)
    await db.commit()
    
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "message": "User updated successfully",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "role": user.role.value,
            "is_active": user.is_active
        }
    }


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: UUID,
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Soft delete user (set is_active=False) - Admin only"""
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Prevent self-deletion
    if str(user_id) == str(current_user['user_id']):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    # Soft delete
    query = update(User).where(User.id == user_id).values(is_active=False)
    result = await db.execute(query)
    await db.commit()
    
    if result.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {"message": "User deactivated successfully"}


# ============================================================================
# REPORT MANAGEMENT
# ============================================================================

@router.get("/reports", response_model=dict)
async def list_all_reports(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    user_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """List all reports across all users (Admin only)"""
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Build query
    query = select(Report)
    
    if user_id:
        query = query.where(Report.user_id == user_id)
    
    if status:
        from database.models import ReportStatus
        query = query.where(Report.status == ReportStatus[status.upper()])
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar()
    
    # Paginate
    query = query.offset((page - 1) * limit).limit(limit).order_by(Report.created_at.desc())
    result = await db.execute(query)
    reports = result.scalars().all()
    
    return {
        "reports": [
            {
                "id": str(report.id),
                "user_id": str(report.user_id),
                "company_name": report.company_name,
                "status": report.status.value,
                "overall_score": float(report.overall_score) if report.overall_score else None,
                "recommendation": report.recommendation.value if report.recommendation else None,
                "created_at": report.created_at.isoformat(),
                "completed_at": report.completed_at.isoformat() if report.completed_at else None
            }
            for report in reports
        ],
        "total": total,
        "page": page,
        "limit": limit
    }


# ============================================================================
# SETTINGS MANAGEMENT
# ============================================================================

@router.get("/settings", response_model=dict)
async def get_all_settings(
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Get all admin settings (Admin only)"""
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    query = select(AdminSettings)
    result = await db.execute(query)
    settings = result.scalars().all()
    
    return {
        "settings": [
            {
                "id": str(setting.id),
                "setting_key": setting.setting_key,
                "setting_value": setting.setting_value,
                "description": setting.description,
                "updated_at": setting.updated_at.isoformat()
            }
            for setting in settings
        ]
    }


@router.put("/settings/{setting_key}", response_model=dict)
async def update_setting(
    setting_key: str,
    setting_data: schemas.AdminSettingUpdate,
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Update admin setting (Admin only)"""
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    query = (
        update(AdminSettings)
        .where(AdminSettings.setting_key == setting_key)
        .values(
            setting_value=setting_data.setting_value,
            updated_by=current_user['user_id'],
            updated_at=datetime.utcnow()
        )
        .returning(AdminSettings)
    )
    result = await db.execute(query)
    await db.commit()
    
    setting = result.scalar_one_or_none()
    
    if not setting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Setting not found"
        )
    
    return {
        "message": "Setting updated successfully",
        "setting": {
            "setting_key": setting.setting_key,
            "setting_value": setting.setting_value
        }
    }


# ============================================================================
# CHECK WEIGHTS MANAGEMENT
# ============================================================================

@router.get("/check-weights", response_model=dict)
async def get_check_weights(
    category: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Get all check weights (Admin only)"""
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    query = select(CheckWeights)
    
    if category:
        query = query.where(CheckWeights.category_name == category)
    
    result = await db.execute(query)
    weights = result.scalars().all()
    
    return {
        "check_weights": [
            {
                "id": str(weight.id),
                "category_name": weight.category_name,
                "check_name": weight.check_name,
                "weight": float(weight.weight),
                "is_critical": weight.is_critical,
                "updated_at": weight.updated_at.isoformat() if weight.updated_at else None
            }
            for weight in weights
        ]
    }


@router.put("/check-weights/{weight_id}", response_model=dict)
async def update_check_weight(
    weight_id: UUID,
    weight_data: schemas.CheckWeightUpdate,
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Update check weight (Admin only)"""
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    update_dict = {}
    if weight_data.weight is not None:
        update_dict['weight'] = weight_data.weight
    if weight_data.is_critical is not None:
        update_dict['is_critical'] = weight_data.is_critical
    
    update_dict['updated_by'] = current_user['user_id']
    update_dict['updated_at'] = datetime.utcnow()
    
    query = (
        update(CheckWeights)
        .where(CheckWeights.id == weight_id)
        .values(**update_dict)
        .returning(CheckWeights)
    )
    result = await db.execute(query)
    await db.commit()
    
    weight = result.scalar_one_or_none()
    
    if not weight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Check weight not found"
        )
    
    return {
        "message": "Check weight updated successfully",
        "weight": {
            "id": str(weight.id),
            "category_name": weight.category_name,
            "check_name": weight.check_name,
            "weight": float(weight.weight),
            "is_critical": weight.is_critical
        }
    }


# ============================================================================
# ANALYTICS & METRICS
# ============================================================================

@router.get("/analytics", response_model=dict)
async def get_analytics(
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Get platform analytics (Admin only)"""
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Total users
    users_count = await db.execute(select(func.count()).select_from(User))
    total_users = users_count.scalar()
    
    # Active users (logged in last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    active_users_query = select(func.count()).select_from(User).where(User.last_login >= thirty_days_ago)
    active_users_result = await db.execute(active_users_query)
    active_users = active_users_result.scalar()
    
    # Total reports
    reports_count = await db.execute(select(func.count()).select_from(Report))
    total_reports = reports_count.scalar()
    
    # Reports by status
    from database.models import ReportStatus
    reports_by_status = {}
    for status_enum in ReportStatus:
        status_query = select(func.count()).select_from(Report).where(Report.status == status_enum)
        status_result = await db.execute(status_query)
        reports_by_status[status_enum.value] = status_result.scalar()
    
    # Average report processing time
    avg_time_query = select(func.avg(Report.processing_time_seconds)).where(Report.status == ReportStatus.COMPLETED)
    avg_time_result = await db.execute(avg_time_query)
    avg_processing_time = avg_time_result.scalar() or 0
    
    # API usage
    api_usage_query = select(func.sum(APIUsage.tokens_used), func.sum(APIUsage.cost_usd))
    api_usage_result = await db.execute(api_usage_query)
    api_usage = api_usage_result.one()
    total_tokens = api_usage[0] or 0
    total_cost = float(api_usage[1] or 0)
    
    return {
        "users": {
            "total": total_users,
            "active_last_30_days": active_users
        },
        "reports": {
            "total": total_reports,
            "by_status": reports_by_status,
            "avg_processing_time_seconds": int(avg_processing_time)
        },
        "api_usage": {
            "total_tokens": int(total_tokens),
            "total_cost_usd": total_cost
        }
    }


@router.get("/api-usage", response_model=dict)
async def get_api_usage(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Get API usage and costs breakdown (Admin only)"""
    if current_user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    query = select(
        APIUsage.api_provider,
        func.sum(APIUsage.tokens_used).label('total_tokens'),
        func.sum(APIUsage.cost_usd).label('total_cost'),
        func.count().label('total_calls')
    ).group_by(APIUsage.api_provider)
    
    if start_date:
        query = query.where(APIUsage.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        query = query.where(APIUsage.created_at <= datetime.fromisoformat(end_date))
    
    result = await db.execute(query)
    usage_data = result.all()
    
    return {
        "usage_by_provider": [
            {
                "provider": row.api_provider,
                "total_tokens": int(row.total_tokens),
                "total_cost_usd": float(row.total_cost),
                "total_calls": row.total_calls
            }
            for row in usage_data
        ]
    }
