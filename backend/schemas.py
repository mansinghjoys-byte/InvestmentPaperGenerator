from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from database.models import (
    UserRole, ReportStatus, InputType, RecommendationType,
    CheckStatus, AgentStatus
)


# ============ Auth Schemas ============
class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=1)

    @validator('password')
    def validate_password(cls, v):
        from auth.password_utils import validate_password_strength
        is_valid, message = validate_password_strength(v)
        if not is_valid:
            raise ValueError(message)
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: Dict[str, Any]


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8)


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8)


# ============ User Schemas ============
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    role: UserRole = UserRole.USER


class UserResponse(UserBase):
    id: UUID
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None


class UserSummary(BaseModel):
    total_reports: int
    completed_reports: int
    average_score: Optional[float] = None
    last_report_date: Optional[datetime] = None


# ============ Report Schemas ============
class ReportCreate(BaseModel):
    company_name: str = Field(..., min_length=1)
    input_type: InputType
    pitch_deck_file: Optional[str] = None  # Base64 encoded PDF
    website_url: Optional[str] = None
    manual_data: Optional[Dict[str, Any]] = None

    @validator('pitch_deck_file')
    def validate_pitch_deck(cls, v, values):
        input_type = values.get('input_type')
        if input_type in [InputType.PITCH_DECK, InputType.BOTH] and not v:
            raise ValueError("Pitch deck is required for this input type")
        return v

    @validator('manual_data')
    def validate_manual_data(cls, v, values):
        input_type = values.get('input_type')
        if input_type in [InputType.MANUAL, InputType.BOTH] and not v:
            raise ValueError("Manual data is required for this input type")
        return v


class CategorySummary(BaseModel):
    name: str
    score: Optional[float] = None
    total_checks: int
    passed: int
    warnings: int
    failed: int


class ReportSummary(BaseModel):
    id: UUID
    company_name: str
    status: ReportStatus
    overall_score: Optional[float] = None
    recommendation: Optional[RecommendationType] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    processing_time_seconds: Optional[int] = None
    categories: Optional[List[CategorySummary]] = None

    class Config:
        from_attributes = True


class CheckDetail(BaseModel):
    id: UUID
    check_name: str
    check_description: Optional[str] = None
    status: CheckStatus
    confidence_score: Optional[float] = None
    findings: Optional[str] = None
    data_sources: Optional[List[Dict[str, str]]] = None
    recommendations: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class CategoryDetail(BaseModel):
    id: UUID
    category_name: str
    category_score: Optional[float] = None
    total_checks: int
    passed_checks: int
    failed_checks: int
    warning_checks: int
    checks: List[CheckDetail]

    class Config:
        from_attributes = True


class ReportDetail(ReportSummary):
    input_type: InputType
    website_url: Optional[str] = None
    manual_data: Optional[Dict[str, Any]] = None
    categories_detail: List[CategoryDetail]

    class Config:
        from_attributes = True


class ReportListResponse(BaseModel):
    reports: List[ReportSummary]
    total: int
    page: int
    limit: int


# ============ Admin Schemas ============
class UserListItem(UserResponse):
    reports_count: int


class UserListResponse(BaseModel):
    users: List[UserListItem]
    total: int
    page: int
    limit: int


class AdminUserUpdate(BaseModel):
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class AdminSettingUpdate(BaseModel):
    setting_value: Dict[str, Any]


class CheckWeightUpdate(BaseModel):
    weight: float = Field(..., ge=0.1, le=2.0)
    is_critical: bool


class CheckWeightResponse(BaseModel):
    id: UUID
    category_name: str
    check_name: str
    weight: float
    is_critical: bool
    updated_at: datetime

    class Config:
        from_attributes = True


class AnalyticsResponse(BaseModel):
    total_users: int
    total_reports: int
    completed_reports: int
    processing_reports: int
    failed_reports: int
    total_api_cost: float
    average_processing_time: Optional[float] = None


class APIUsageResponse(BaseModel):
    api_provider: str
    total_tokens: int
    total_cost: float
    request_count: int


class APIUsageListResponse(BaseModel):
    usage: List[APIUsageResponse]
    total_cost: float
    start_date: datetime
    end_date: datetime


# ============ Agent Schemas ============
class AgentLogResponse(BaseModel):
    id: UUID
    agent_name: str
    task_description: Optional[str] = None
    status: AgentStatus
    execution_time_ms: Optional[int] = None
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AgentExecution(BaseModel):
    agent_name: str
    task: str
    input_data: Dict[str, Any]


class AgentResult(BaseModel):
    agent_name: str
    status: AgentStatus
    output_data: Dict[str, Any]
    error_message: Optional[str] = None
    execution_time_ms: int
