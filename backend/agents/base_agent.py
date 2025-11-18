from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
import time
import logging

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all analysis agents following SOLID principles"""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.execution_start_time = None
        self.execution_end_time = None
    
    @abstractmethod
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's analysis
        
        Args:
            context: Dictionary containing all necessary data:
                - company_name: str
                - website_url: Optional[str]
                - pitch_deck_data: Optional[Dict]
                - manual_data: Optional[Dict]
                - groq_client: GroqClient instance
                - exa_client: ExaClient instance
        
        Returns:
            Dictionary with analysis results:
                - agent_name: str
                - status: 'completed' | 'failed'
                - checks: List[CheckResult]
                - error_message: Optional[str]
                - execution_time_ms: int
        """
        pass
    
    def start_execution(self):
        """Mark start of execution"""
        self.execution_start_time = time.time()
        logger.info(f"Agent {self.agent_name} started execution")
    
    def end_execution(self):
        """Mark end of execution"""
        self.execution_end_time = time.time()
        execution_time = self.get_execution_time_ms()
        logger.info(f"Agent {self.agent_name} completed in {execution_time}ms")
    
    def get_execution_time_ms(self) -> int:
        """Get execution time in milliseconds"""
        if self.execution_start_time and self.execution_end_time:
            return int((self.execution_end_time - self.execution_start_time) * 1000)
        return 0
    
    async def safe_execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Safely execute the agent with error handling
        
        Returns:
            Result dictionary with status and data
        """
        self.start_execution()
        
        try:
            result = await self.execute(context)
            self.end_execution()
            
            # Add execution metadata
            result['execution_time_ms'] = self.get_execution_time_ms()
            result['agent_name'] = self.agent_name
            
            if 'status' not in result:
                result['status'] = 'completed'
            
            return result
            
        except Exception as e:
            self.end_execution()
            logger.error(f"Agent {self.agent_name} failed: {str(e)}", exc_info=True)
            
            return {
                'agent_name': self.agent_name,
                'status': 'failed',
                'error_message': str(e),
                'execution_time_ms': self.get_execution_time_ms(),
                'checks': []
            }
    
    def validate_context(self, context: Dict[str, Any], required_keys: List[str]) -> bool:
        """
        Validate that context has required keys
        
        Args:
            context: Context dictionary
            required_keys: List of required keys
        
        Returns:
            True if valid, raises ValueError otherwise
        """
        missing_keys = [key for key in required_keys if key not in context]
        if missing_keys:
            raise ValueError(f"Missing required context keys: {missing_keys}")
        return True


class CheckResult:
    """Structured result for an individual check"""
    
    def __init__(
        self,
        check_name: str,
        check_description: str,
        status: str,  # 'pass', 'warning', 'fail', 'not_applicable'
        confidence_score: float,
        findings: str,
        data_sources: List[Dict[str, str]],
        recommendations: str
    ):
        self.check_name = check_name
        self.check_description = check_description
        self.status = status
        self.confidence_score = confidence_score
        self.findings = findings
        self.data_sources = data_sources
        self.recommendations = recommendations
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'check_name': self.check_name,
            'check_description': self.check_description,
            'status': self.status,
            'confidence_score': self.confidence_score,
            'findings': self.findings,
            'data_sources': self.data_sources,
            'recommendations': self.recommendations
        }
