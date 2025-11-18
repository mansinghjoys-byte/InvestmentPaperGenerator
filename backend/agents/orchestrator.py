import asyncio
from typing import Dict, Any, List
import logging
from datetime import datetime
from uuid import UUID

from .base_agent import BaseAgent
from .company_fundamentals_agent import CompanyFundamentalsAgent
from .market_analysis_agent import MarketAnalysisAgent
from .competitive_landscape_agent import CompetitiveLandscapeAgent
from .product_validation_agent import ProductValidationAgent
from .traction_metrics_agent import TractionMetricsAgent
from .financial_health_agent import FinancialHealthAgent
from .team_execution_agent import TeamExecutionAgent
from .risks_red_flags_agent import RisksRedFlagsAgent
from .go_to_market_agent import GoToMarketAgent
from .strategic_industry_agent import StrategicIndustryAgent
from .exit_potential_agent import ExitPotentialAgent
from integrations.groq_client import GroqClient
from integrations.exa_client import ExaClient

logger = logging.getLogger(__name__)


class OrchestratorAgent:
    """
    Orchestrator Agent - Coordinates all analysis agents
    
    Responsibilities:
    1. Receive analysis request
    2. Prepare shared context for all agents
    3. Execute agents (parallel or sequential based on config)
    4. Aggregate results
    5. Calculate overall score
    6. Generate recommendation
    """
    
    def __init__(self):
        self.groq_client = GroqClient()
        self.exa_client = ExaClient()
        
        # Initialize all category agents
        self.category_agents = {
            'company_fundamentals': CompanyFundamentalsAgent(),
            'market_analysis': MarketAnalysisAgent(),
            'competitive_landscape': CompetitiveLandscapeAgent(),
            'product_validation': ProductValidationAgent(),
            'traction_metrics': TractionMetricsAgent(),
            'financial_health': FinancialHealthAgent(),
            'team_execution': TeamExecutionAgent(),
            'risks_red_flags': RisksRedFlagsAgent(),
            'go_to_market': GoToMarketAgent(),
            'strategic_industry': StrategicIndustryAgent(),
            'exit_potential': ExitPotentialAgent()
        }
        
        self.parallel_execution = True  # Can be configured
        self.max_concurrent = 5
    
    async def process_investment_analysis(
        self,
        report_id: UUID,
        company_name: str,
        input_type: str,
        pitch_deck_url: str = None,
        website_url: str = None,
        manual_data: Dict = None,
        db_session = None
    ) -> Dict[str, Any]:
        """
        Main orchestration method
        
        Args:
            report_id: UUID of the report
            company_name: Name of company to analyze
            input_type: 'pitch_deck', 'manual', or 'both'
            pitch_deck_url: URL to pitch deck (if uploaded)
            website_url: Company website URL
            manual_data: Manually entered data
            db_session: Database session for logging
        
        Returns:
            Complete analysis results
        """
        logger.info(f"Starting investment analysis for {company_name} (Report: {report_id})")
        
        start_time = datetime.utcnow()
        
        try:
            # Step 1: Prepare context
            context = await self._prepare_context(
                company_name=company_name,
                pitch_deck_url=pitch_deck_url,
                website_url=website_url,
                manual_data=manual_data
            )
            
            # Step 2: Execute all category agents
            category_results = await self._execute_agents(context, report_id, db_session)
            
            # Step 3: Calculate scores
            overall_score, recommendation = self._calculate_scores(category_results)
            
            # Step 4: Prepare final result
            end_time = datetime.utcnow()
            processing_time = int((end_time - start_time).total_seconds())
            
            result = {
                'report_id': str(report_id),
                'status': 'completed',
                'overall_score': overall_score,
                'recommendation': recommendation,
                'category_results': category_results,
                'processing_time_seconds': processing_time,
                'completed_at': end_time.isoformat()
            }
            
            logger.info(f"Analysis completed for {company_name}. Score: {overall_score}/10")
            return result
            
        except Exception as e:
            logger.error(f"Analysis failed for {company_name}: {str(e)}", exc_info=True)
            return {
                'report_id': str(report_id),
                'status': 'failed',
                'error_message': str(e),
                'processing_time_seconds': int((datetime.utcnow() - start_time).total_seconds())
            }
    
    async def _prepare_context(
        self,
        company_name: str,
        pitch_deck_url: str = None,
        website_url: str = None,
        manual_data: Dict = None
    ) -> Dict[str, Any]:
        """Prepare shared context for all agents"""
        logger.info(f"Preparing context for {company_name}")
        
        context = {
            'company_name': company_name,
            'website_url': website_url,
            'manual_data': manual_data or {},
            'groq_client': self.groq_client,
            'exa_client': self.exa_client
        }
        
        # Extract pitch deck data if provided
        if pitch_deck_url:
            try:
                pitch_deck_data = await self._extract_pitch_deck_data(pitch_deck_url)
                context['pitch_deck_data'] = pitch_deck_data
            except Exception as e:
                logger.error(f"Failed to extract pitch deck: {str(e)}")
                context['pitch_deck_data'] = {}
        
        # Scrape website if provided
        if website_url:
            try:
                website_data = await self._scrape_website(website_url)
                context['website_data'] = website_data
            except Exception as e:
                logger.error(f"Failed to scrape website: {str(e)}")
                context['website_data'] = {}
        
        return context
    
    async def _extract_pitch_deck_data(self, pitch_deck_url: str) -> Dict[str, Any]:
        """Extract data from pitch deck PDF"""
        # TODO: Implement PDF extraction
        # For now, return placeholder
        logger.warning("Pitch deck extraction not yet implemented")
        return {
            'extraction_note': 'Pitch deck extraction to be implemented with PyPDF2/pdfplumber'
        }
    
    async def _scrape_website(self, website_url: str) -> Dict[str, Any]:
        """Scrape company website"""
        # TODO: Implement website scraping
        # For now, return placeholder
        logger.warning("Website scraping not yet fully implemented")
        return {
            'url': website_url,
            'scraping_note': 'Website scraping to be implemented with BeautifulSoup/Playwright'
        }
    
    async def _execute_agents(
        self,
        context: Dict[str, Any],
        report_id: UUID,
        db_session
    ) -> List[Dict[str, Any]]:
        """Execute all category agents"""
        logger.info(f"Executing {len(self.category_agents)} category agents")
        
        if self.parallel_execution:
            # Execute agents in parallel
            tasks = []
            for agent_name, agent in self.category_agents.items():
                task = agent.safe_execute(context)
                tasks.append(task)
            
            # Execute with concurrency limit
            results = []
            for i in range(0, len(tasks), self.max_concurrent):
                batch = tasks[i:i + self.max_concurrent]
                batch_results = await asyncio.gather(*batch, return_exceptions=True)
                results.extend(batch_results)
        else:
            # Execute agents sequentially
            results = []
            for agent_name, agent in self.category_agents.items():
                result = await agent.safe_execute(context)
                results.append(result)
        
        # Filter out any exceptions
        valid_results = [r for r in results if isinstance(r, dict)]
        
        logger.info(f"Executed {len(valid_results)} agents successfully")
        return valid_results
    
    def _calculate_scores(
        self,
        category_results: List[Dict[str, Any]]
    ) -> tuple[float, str]:
        """
        Calculate overall score and recommendation
        
        Scoring logic:
        - Each check has a status: pass (1.0), warning (0.5), fail (0.0), not_applicable (exclude)
        - Each check has a weight (from database or default)
        - Category score = weighted average of check scores
        - Overall score = weighted average of category scores
        
        Returns:
            (overall_score, recommendation)
        """
        category_scores = []
        
        for category_result in category_results:
            if category_result['status'] != 'completed':
                continue
            
            checks = category_result.get('checks', [])
            if not checks:
                continue
            
            # Calculate category score
            total_score = 0
            total_weight = 0
            
            for check in checks:
                status = check.get('status', 'not_applicable')
                confidence = check.get('confidence_score', 0.5)
                
                # Skip not_applicable checks
                if status == 'not_applicable':
                    continue
                
                # Convert status to score
                status_score = {
                    'pass': 1.0,
                    'warning': 0.5,
                    'fail': 0.0
                }.get(status, 0.0)
                
                # Weight by confidence
                weighted_score = status_score * confidence
                
                # TODO: Apply check-specific weights from database
                check_weight = 1.0  # Default weight
                
                total_score += weighted_score * check_weight
                total_weight += check_weight
            
            if total_weight > 0:
                category_score = total_score / total_weight
                category_scores.append(category_score)
        
        # Calculate overall score (0-10 scale)
        if not category_scores:
            return 0.0, 'not_available'
        
        avg_score = sum(category_scores) / len(category_scores)
        overall_score = round(avg_score * 10, 2)
        
        # Determine recommendation
        if overall_score >= 8.0:
            recommendation = 'strong_buy'
        elif overall_score >= 6.5:
            recommendation = 'buy'
        elif overall_score >= 5.0:
            recommendation = 'hold'
        elif overall_score >= 3.0:
            recommendation = 'pass'
        else:
            recommendation = 'strong_pass'
        
        return overall_score, recommendation
