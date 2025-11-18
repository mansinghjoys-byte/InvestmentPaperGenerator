from typing import Dict, Any, List
from .base_agent import BaseAgent, CheckResult
from .config import CHECK_DEFINITIONS
import logging

logger = logging.getLogger(__name__)


class CompanyFundamentalsAgent(BaseAgent):
    """Agent for analyzing company fundamentals (15 checks)"""
    
    def __init__(self):
        super().__init__("CompanyFundamentalsAgent")
        self.category_name = "Company Fundamentals"
        self.checks = CHECK_DEFINITIONS[self.category_name]
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute all company fundamentals checks"""
        self.validate_context(context, ['company_name', 'groq_client', 'exa_client'])
        
        company_name = context['company_name']
        groq_client = context['groq_client']
        exa_client = context['exa_client']
        
        check_results = []
        
        # Gather company information from Exa
        logger.info(f"Researching {company_name} for company fundamentals")
        
        # Search for company overview
        overview_results = exa_client.search_company_info(company_name, "overview")
        news_results = exa_client.search_company_info(company_name, "news")
        team_results = exa_client.search_company_info(company_name, "team")
        
        # Combine all research
        research_context = self._build_research_context(
            overview_results,
            news_results,
            team_results,
            context.get('manual_data', {}),
            context.get('pitch_deck_data', {})
        )
        
        # Perform each check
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
                # Create a failed check result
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
        overview_results: Dict,
        news_results: Dict,
        team_results: Dict,
        manual_data: Dict,
        pitch_deck_data: Dict
    ) -> str:
        """Build comprehensive research context from all sources"""
        context_parts = []
        
        # Add manual data
        if manual_data:
            context_parts.append("=== Manual Data ===")
            context_parts.append(str(manual_data))
        
        # Add pitch deck data
        if pitch_deck_data:
            context_parts.append("\n=== Pitch Deck Data ===")
            context_parts.append(str(pitch_deck_data))
        
        # Add overview research
        if overview_results.get('results'):
            context_parts.append("\n=== Company Overview Research ===")
            for result in overview_results['results']:
                context_parts.append(f"\nSource: {result['url']}")
                context_parts.append(f"Title: {result['title']}")
                if result.get('text'):
                    context_parts.append(f"Content: {result['text'][:1000]}")
        
        # Add news
        if news_results.get('results'):
            context_parts.append("\n=== Recent News ===")
            for result in news_results['results']:
                context_parts.append(f"\nSource: {result['url']}")
                context_parts.append(f"Title: {result['title']}")
                if result.get('text'):
                    context_parts.append(f"Content: {result['text'][:500]}")
        
        # Add team info
        if team_results.get('results'):
            context_parts.append("\n=== Team Information ===")
            for result in team_results['results']:
                context_parts.append(f"\nSource: {result['url']}")
                context_parts.append(f"Title: {result['title']}")
                if result.get('text'):
                    context_parts.append(f"Content: {result['text'][:800]}")
        
        return "\n".join(context_parts)
    
    async def _perform_check(
        self,
        check: Dict[str, str],
        research_context: str,
        groq_client
    ) -> CheckResult:
        """Perform individual check using Groq analysis"""
        
        # Use Groq to analyze the research context
        analysis_result = groq_client.analyze_with_sources(
            query=check['query'],
            context=research_context,
            check_name=check['name']
        )
        
        parsed = analysis_result.get('parsed_content', {})
        
        # Extract data sources from the research context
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
        """Extract source URLs from research context"""
        sources = []
        lines = context.split('\n')
        
        for i, line in enumerate(lines):
            if line.startswith('Source: http'):
                url = line.replace('Source: ', '').strip()
                title = ""
                # Try to find the title on the next line
                if i + 1 < len(lines) and lines[i + 1].startswith('Title: '):
                    title = lines[i + 1].replace('Title: ', '').strip()
                
                sources.append({
                    'url': url,
                    'title': title
                })
        
        return sources[:10]  # Limit to 10 sources
