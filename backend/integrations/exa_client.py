import os
from exa_py import Exa
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

EXA_API_KEY = os.getenv('EXA_API_KEY')

class ExaClient:
    """Client for Exa.ai research API"""
    
    def __init__(self):
        if not EXA_API_KEY:
            raise ValueError("EXA_API_KEY not found in environment")
        self.client = Exa(api_key=EXA_API_KEY)
    
    def search(
        self,
        query: str,
        num_results: int = 10,
        use_autoprompt: bool = True,
        text: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Search for content using Exa
        
        Args:
            query: Search query
            num_results: Number of results to return
            use_autoprompt: Use Exa's autoprompt for better results
            text: Optional text extraction settings
        
        Returns:
            Dict with search results
        """
        try:
            kwargs = {
                "query": query,
                "num_results": num_results,
                "use_autoprompt": use_autoprompt
            }
            
            if text:
                kwargs["text"] = text
            
            results = self.client.search(**kwargs)
            
            return {
                "results": [
                    {
                        "title": r.title,
                        "url": r.url,
                        "published_date": r.published_date,
                        "author": r.author,
                        "score": r.score,
                        "text": getattr(r, 'text', None)
                    }
                    for r in results.results
                ],
                "autoprompt_string": getattr(results, 'autoprompt_string', None)
            }
        except Exception as e:
            logger.error(f"Exa search error: {str(e)}")
            return {"results": [], "error": str(e)}
    
    def search_company_info(
        self,
        company_name: str,
        query_type: str = "overview"
    ) -> Dict[str, Any]:
        """Search for company information
        
        Args:
            company_name: Name of the company
            query_type: Type of info to search (overview, funding, news, team, etc.)
        """
        query_templates = {
            "overview": f"{company_name} company overview business model",
            "funding": f"{company_name} funding rounds investment valuation",
            "news": f"{company_name} latest news press releases",
            "team": f"{company_name} founders team leadership",
            "competitors": f"{company_name} competitors alternatives",
            "market": f"{company_name} market size industry analysis",
            "traction": f"{company_name} revenue growth users customers",
            "reviews": f"{company_name} customer reviews ratings testimonials"
        }
        
        query = query_templates.get(query_type, f"{company_name} {query_type}")
        
        return self.search(
            query=query,
            num_results=5,
            text={"include_html_tags": False, "max_characters": 2000}
        )
    
    def find_similar_companies(
        self,
        company_url: str,
        num_results: int = 10
    ) -> Dict[str, Any]:
        """Find similar companies using Exa's neural search
        
        Args:
            company_url: URL of the company website
            num_results: Number of similar companies to find
        """
        try:
            results = self.client.find_similar(
                url=company_url,
                num_results=num_results
            )
            
            return {
                "similar_companies": [
                    {
                        "title": r.title,
                        "url": r.url,
                        "score": r.score
                    }
                    for r in results.results
                ]
            }
        except Exception as e:
            logger.error(f"Exa find_similar error: {str(e)}")
            return {"similar_companies": [], "error": str(e)}
    
    def research_topic(
        self,
        topic: str,
        num_results: int = 5
    ) -> List[Dict[str, Any]]:
        """Research a specific topic and return relevant articles with full text
        
        Args:
            topic: Topic to research
            num_results: Number of articles to return
        
        Returns:
            List of articles with title, url, text, and metadata
        """
        result = self.search(
            query=topic,
            num_results=num_results,
            text={"include_html_tags": False, "max_characters": 3000}
        )
        
        return result.get("results", [])
