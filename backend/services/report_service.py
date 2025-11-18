from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from uuid import UUID
from typing import Optional, List, Dict, Any
from datetime import datetime
import asyncio
import logging

from database.models import (
    Report, ReportStatus, AnalysisCategory, AnalysisCheck,
    CheckStatus, AgentLog, AgentStatus, User
)
from agents.orchestrator import OrchestratorAgent
import schemas

logger = logging.getLogger(__name__)


class ReportService:
    
    @staticmethod
    async def create_report(
        db: AsyncSession,
        user_id: UUID,
        report_data: schemas.ReportCreate
    ) -> Report:
        """Create a new report and start analysis"""
        
        # Create report record
        report = Report(
            user_id=user_id,
            company_name=report_data.company_name,
            status=ReportStatus.PENDING,
            input_type=report_data.input_type,
            website_url=report_data.website_url,
            manual_data=report_data.manual_data
        )
        
        # Handle pitch deck file upload (if provided)
        if report_data.pitch_deck_file:
            # TODO: Save file to storage and get URL
            report.pitch_deck_url = "placeholder_pitch_deck_url"
        
        db.add(report)
        await db.commit()
        await db.refresh(report)
        
        # Start asynchronous analysis
        asyncio.create_task(
            ReportService._run_analysis(
                report_id=report.id,
                company_name=report.company_name,
                input_type=report.input_type.value,
                pitch_deck_url=report.pitch_deck_url,
                website_url=report.website_url,
                manual_data=report.manual_data
            )
        )
        
        return report
    
    @staticmethod
    async def _run_analysis(
        report_id: UUID,
        company_name: str,
        input_type: str,
        pitch_deck_url: str = None,
        website_url: str = None,
        manual_data: Dict = None
    ):
        """Run analysis asynchronously (background task)"""
        from database.connection import get_db_context
        
        async with get_db_context() as db:
            try:
                # Update status to processing
                result = await db.execute(
                    select(Report).where(Report.id == report_id)
                )
                report = result.scalar_one_or_none()
                if report:
                    report.status = ReportStatus.PROCESSING
                    await db.commit()
                
                # Run orchestrator
                orchestrator = OrchestratorAgent()
                analysis_result = await orchestrator.process_investment_analysis(
                    report_id=report_id,
                    company_name=company_name,
                    input_type=input_type,
                    pitch_deck_url=pitch_deck_url,
                    website_url=website_url,
                    manual_data=manual_data,
                    db_session=db
                )
                
                # Save results to database
                await ReportService._save_analysis_results(
                    db, report_id, analysis_result
                )
                
                logger.info(f"Analysis completed for report {report_id}")
                
            except Exception as e:
                logger.error(f"Analysis failed for report {report_id}: {str(e)}", exc_info=True)
                # Update report status to failed
                result = await db.execute(
                    select(Report).where(Report.id == report_id)
                )
                report = result.scalar_one_or_none()
                if report:
                    report.status = ReportStatus.FAILED
                    await db.commit()
    
    @staticmethod
    async def _save_analysis_results(
        db: AsyncSession,
        report_id: UUID,
        analysis_result: Dict[str, Any]
    ):
        """Save analysis results to database"""
        
        # Get report
        result = await db.execute(
            select(Report).where(Report.id == report_id)
        )
        report = result.scalar_one_or_none()
        if not report:
            raise ValueError(f"Report {report_id} not found")
        
        # Update report with overall results
        report.status = ReportStatus.COMPLETED if analysis_result['status'] == 'completed' else ReportStatus.FAILED
        report.overall_score = analysis_result.get('overall_score')
        report.recommendation = analysis_result.get('recommendation')
        report.completed_at = datetime.utcnow()
        report.processing_time_seconds = analysis_result.get('processing_time_seconds')
        
        # Save category results
        for category_result in analysis_result.get('category_results', []):
            checks = category_result.get('checks', [])
            
            # Calculate category statistics
            total_checks = len(checks)
            passed = sum(1 for c in checks if c.get('status') == 'pass')
            failed = sum(1 for c in checks if c.get('status') == 'fail')
            warnings = sum(1 for c in checks if c.get('status') == 'warning')
            
            # Calculate category score
            if total_checks > 0:
                score_sum = sum(
                    1.0 if c.get('status') == 'pass' else (0.5 if c.get('status') == 'warning' else 0.0)
                    for c in checks if c.get('status') != 'not_applicable'
                )
                applicable_checks = sum(1 for c in checks if c.get('status') != 'not_applicable')
                category_score = (score_sum / applicable_checks * 10) if applicable_checks > 0 else 0
            else:
                category_score = 0
            
            # Create category record
            category = AnalysisCategory(
                report_id=report_id,
                category_name=category_result.get('category_name'),
                category_score=category_score,
                total_checks=total_checks,
                passed_checks=passed,
                failed_checks=failed,
                warning_checks=warnings
            )
            db.add(category)
            await db.flush()  # Get category ID
            
            # Save individual checks
            for check in checks:
                check_record = AnalysisCheck(
                    category_id=category.id,
                    check_name=check.get('check_name'),
                    check_description=check.get('check_description'),
                    status=CheckStatus[check.get('status', 'not_applicable').upper()],
                    confidence_score=check.get('confidence_score'),
                    findings=check.get('findings'),
                    data_sources=check.get('data_sources', []),
                    recommendations=check.get('recommendations')
                )
                db.add(check_record)
        
        await db.commit()
        logger.info(f"Saved analysis results for report {report_id}")
    
    @staticmethod
    async def get_report(
        db: AsyncSession,
        report_id: UUID,
        user_id: UUID = None
    ) -> Optional[Report]:
        """Get report by ID (with ownership check if user_id provided)"""
        query = select(Report).where(Report.id == report_id)
        
        if user_id:
            query = query.where(Report.user_id == user_id)
        
        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def list_user_reports(
        db: AsyncSession,
        user_id: UUID,
        page: int = 1,
        limit: int = 20,
        status: Optional[str] = None
    ) -> tuple[List[Report], int]:
        """List user's reports with pagination"""
        
        query = select(Report).where(Report.user_id == user_id)
        
        if status and status != 'all':
            query = query.where(Report.status == ReportStatus[status.upper()])
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)
        
        # Get paginated results
        query = query.order_by(Report.created_at.desc())
        query = query.offset((page - 1) * limit).limit(limit)
        
        result = await db.execute(query)
        reports = result.scalars().all()
        
        return list(reports), total or 0
    
    @staticmethod
    async def delete_report(
        db: AsyncSession,
        report_id: UUID,
        user_id: UUID
    ) -> bool:
        """Delete a report (soft delete)"""
        report = await ReportService.get_report(db, report_id, user_id)
        if not report:
            return False
        
        await db.delete(report)
        await db.commit()
        return True
