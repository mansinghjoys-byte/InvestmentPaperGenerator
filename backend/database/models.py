from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Enum as SQLEnum, Integer, DECIMAL, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from .connection import Base


# Enum types
class UserRole(str, enum.Enum):
    USER = 'user'
    ADMIN = 'admin'


class ReportStatus(str, enum.Enum):
    PENDING = 'pending'
    PROCESSING = 'processing'
    COMPLETED = 'completed'
    FAILED = 'failed'


class InputType(str, enum.Enum):
    PITCH_DECK = 'pitch_deck'
    MANUAL = 'manual'
    BOTH = 'both'


class RecommendationType(str, enum.Enum):
    STRONG_BUY = 'strong_buy'
    BUY = 'buy'
    HOLD = 'hold'
    PASS = 'pass'
    STRONG_PASS = 'strong_pass'


class CheckStatus(str, enum.Enum):
    PASS = 'pass'
    WARNING = 'warning'
    FAIL = 'fail'
    NOT_APPLICABLE = 'not_applicable'


class AgentStatus(str, enum.Enum):
    STARTED = 'started'
    COMPLETED = 'completed'
    FAILED = 'failed'


# Models
class User(Base):
    __tablename__ = 'users'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255))
    role = Column(SQLEnum(UserRole), default=UserRole.USER, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))

    # Relationships
    reports = relationship('Report', back_populates='user', cascade='all, delete-orphan')


class Report(Base):
    __tablename__ = 'reports'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    company_name = Column(String(255), nullable=False)
    status = Column(SQLEnum(ReportStatus), default=ReportStatus.PENDING, index=True)
    input_type = Column(SQLEnum(InputType), nullable=False)
    pitch_deck_url = Column(Text)
    website_url = Column(Text)
    manual_data = Column(JSONB)
    overall_score = Column(DECIMAL(4, 2))
    recommendation = Column(SQLEnum(RecommendationType))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))
    processing_time_seconds = Column(Integer)

    # Relationships
    user = relationship('User', back_populates='reports')
    categories = relationship('AnalysisCategory', back_populates='report', cascade='all, delete-orphan')
    agent_logs = relationship('AgentLog', back_populates='report', cascade='all, delete-orphan')
    api_usage = relationship('APIUsage', back_populates='report', cascade='all, delete-orphan')


class AnalysisCategory(Base):
    __tablename__ = 'analysis_categories'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id = Column(UUID(as_uuid=True), ForeignKey('reports.id', ondelete='CASCADE'), nullable=False, index=True)
    category_name = Column(String(100), nullable=False)
    category_score = Column(DECIMAL(4, 2))
    total_checks = Column(Integer)
    passed_checks = Column(Integer)
    failed_checks = Column(Integer)
    warning_checks = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    report = relationship('Report', back_populates='categories')
    checks = relationship('AnalysisCheck', back_populates='category', cascade='all, delete-orphan')


class AnalysisCheck(Base):
    __tablename__ = 'analysis_checks'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category_id = Column(UUID(as_uuid=True), ForeignKey('analysis_categories.id', ondelete='CASCADE'), nullable=False, index=True)
    check_name = Column(String(255), nullable=False)
    check_description = Column(Text)
    status = Column(SQLEnum(CheckStatus), nullable=False, index=True)
    confidence_score = Column(DECIMAL(4, 2))
    findings = Column(Text)
    data_sources = Column(JSONB)
    recommendations = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    category = relationship('AnalysisCategory', back_populates='checks')


class AgentLog(Base):
    __tablename__ = 'agent_logs'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id = Column(UUID(as_uuid=True), ForeignKey('reports.id', ondelete='CASCADE'), nullable=False, index=True)
    agent_name = Column(String(100), nullable=False, index=True)
    task_description = Column(Text)
    status = Column(SQLEnum(AgentStatus), nullable=False)
    input_data = Column(JSONB)
    output_data = Column(JSONB)
    error_message = Column(Text)
    execution_time_ms = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    report = relationship('Report', back_populates='agent_logs')


class AdminSetting(Base):
    __tablename__ = 'admin_settings'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    setting_key = Column(String(100), unique=True, nullable=False)
    setting_value = Column(JSONB, nullable=False)
    description = Column(Text)
    updated_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class CheckWeight(Base):
    __tablename__ = 'check_weights'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category_name = Column(String(100), nullable=False, index=True)
    check_name = Column(String(255), nullable=False)
    weight = Column(DECIMAL(3, 2), default=1.0)
    is_critical = Column(Boolean, default=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class APIUsage(Base):
    __tablename__ = 'api_usage'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id = Column(UUID(as_uuid=True), ForeignKey('reports.id', ondelete='CASCADE'))
    api_provider = Column(String(50), nullable=False)
    api_endpoint = Column(String(255))
    tokens_used = Column(Integer)
    cost_usd = Column(DECIMAL(10, 4))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    # Relationships
    report = relationship('Report', back_populates='api_usage')
