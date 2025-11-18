from typing import Dict, Any, List
from .base_agent import BaseAgent, CheckResult
from .config import CHECK_DEFINITIONS
import logging

logger = logging.getLogger(__name__)


class StrategicIndustryAgent(BaseAgent):
    """Agent for strategic and industry-specific analysis (15 checks)"""
    
    def __init__(self):
        super().__init__("StrategicIndustryAgent")
        self.category_name = "Strategic & Industry-Specific"
        self.checks = CHECK_DEFINITIONS[self.category_name]
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute all strategic and industry-specific checks"""
        self.validate_context(context, ['company_name', 'groq_client', 'exa_client'])
        
        company_name = context['company_name']
        groq_client = context['groq_client']
        exa_client = context['exa_client']
        
        check_results = []
        
        logger.info(f"Analyzing strategic and industry-specific factors for {company_name}")
        
        industry_results = exa_client.search_company_info(company_name, "industry vertical specific metrics")
        strategy_results = exa_client.search_company_info(company_name, "strategy positioning moat")
        compliance_results = exa_client.search_company_info(company_name, "compliance certification standards")
        
        research_context = self._build_research_context(
            industry_results,
            strategy_results,
            compliance_results,
            context.get('manual_data', {}),
            context.get('pitch_deck_data', {})
        )
        
        for check in self.checks:
            try:
                check_result = await self._perform_check(
                    check,
                    research_context,
                    groq_client
                )
                check_results.append(check_result.to_dict())
            except Exception as e:
                logger.error(f"Check {check['name']} failed: {str(e)}")
                check_results.append({
                    'check_name': check['name'],
                    'check_description': check['description'],
                    'status': 'not_applicable',
                    'confidence_score': 0.0,
                    'findings': f"Check failed due to error: {str(e)}",
                    'data_sources': [],
                    'recommendations': "Unable to complete check due to technical error"
                })
        
        return {
            'category_name': self.category_name,
            'checks': check_results,
            'status': 'completed'
        }
    
    def _build_research_context(
        self,
        industry_results: Dict,
        strategy_results: Dict,
        compliance_results: Dict,
        manual_data: Dict,
        pitch_deck_data: Dict
    ) -> str:
        context_parts = []
        
        if manual_data:
            context_parts.append("=== Manual Data ===")
            context_parts.append(str(manual_data))
        
        if pitch_deck_data:
            context_parts.append("\n=== Pitch Deck Data ===")
            context_parts.append(str(pitch_deck_data))
        
        if industry_results.get('results'):
            context_parts.append("\n=== Industry Information ===")
            for result in industry_results['results']:
                context_parts.append(f"\nSource: {result['url']}")
                context_parts.append(f"Title: {result['title']}")
                if result.get('text'):
                    context_parts.append(f"Content: {result['text'][:1000]}")
        
        if strategy_results.get('results'):
            context_parts.append("\n=== Strategy Information ===")
            for result in strategy_results['results']:
                context_parts.append(f"\nSource: {result['url']}")
                context_parts.append(f"Title: {result['title']}")
                if result.get('text'):
                    context_parts.append(f"Content: {result['text'][:800]}")
        
        if compliance_results.get('results'):
            context_parts.append("\n=== Compliance Information ===")
            for result in compliance_results['results']:
                context_parts.append(f"\nSource: {result['url']}")
                context_parts.append(f"Title: {result['title']}")
                if result.get('text'):
                    context_parts.append(f"Content: {result['text'][:600]}")
        
        return "\n".join(context_parts)
    
    async def _perform_check(
        self,
        check: Dict[str, str],
        research_context: str,
        groq_client
    ) -> CheckResult:
        
        analysis_result = groq_client.analyze_with_sources(
            query=check['query'],
            context=research_context,
            check_name=check['name']
        )
        
        parsed = analysis_result.get('parsed_content', {})
        data_sources = self._extract_sources_from_context(research_context)
        
        return CheckResult(
            check_name=check['name'],
            check_description=check['description'],
            status=parsed.get('status', 'not_applicable'),
            confidence_score=float(parsed.get('confidence', 0.5)),
            findings=parsed.get('findings', 'No findings available'),
            data_sources=data_sources,
            recommendations=parsed.get('recommendations', 'No recommendations available')
        )
    
    def _extract_sources_from_context(self, context: str) -> List[Dict[str, str]]:
        sources = []
        lines = context.split('\n')
        
        for i, line in enumerate(lines):
            if line.startswith('Source: http'):
                url = line.replace('Source: ', '').strip()
                title = ""
                if i + 1 < len(lines) and lines[i + 1].startswith('Title: '):
                    title = lines[i + 1].replace('Title: ', '').strip()
                
                sources.append({
                    'url': url,
                    'title': title
                })
        
        return sources[:10]
