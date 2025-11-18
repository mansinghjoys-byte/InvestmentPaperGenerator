import os
from groq import Groq
from typing import Optional, Dict, Any, List
import json

GROQ_API_KEY = os.getenv('GROQ_API_KEY')

class GroqClient:
    """Client for Groq LLM API"""
    
    def __init__(self):
        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY not found in environment")
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = "llama-3.3-70b-versatile"  # Latest Groq model
    
    def generate_completion(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 2000,
        response_format: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Generate completion from Groq
        
        Args:
            prompt: User prompt
            system_prompt: System prompt for context
            temperature: Sampling temperature (0-2, lower = more deterministic)
            max_tokens: Maximum tokens to generate
            response_format: Optional JSON schema for structured output
        
        Returns:
            Dict with 'content', 'tokens_used', 'finish_reason'
        """
        messages = []
        
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        messages.append({
            "role": "user",
            "content": prompt
        })
        
        try:
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            
            # Add response_format if specified (for JSON mode)
            if response_format:
                kwargs["response_format"] = response_format
            
            response = self.client.chat.completions.create(**kwargs)
            
            return {
                "content": response.choices[0].message.content,
                "tokens_used": response.usage.total_tokens,
                "finish_reason": response.choices[0].finish_reason,
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens
            }
        except Exception as e:
            raise Exception(f"Groq API error: {str(e)}")
    
    def generate_json_completion(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.1
    ) -> Dict[str, Any]:
        """Generate JSON-formatted completion"""
        result = self.generate_completion(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            response_format={"type": "json_object"}
        )
        
        try:
            result['parsed_content'] = json.loads(result['content'])
        except json.JSONDecodeError:
            # If JSON parsing fails, return raw content
            result['parsed_content'] = {"raw": result['content']}
        
        return result
    
    def analyze_with_sources(
        self,
        query: str,
        context: str,
        check_name: str
    ) -> Dict[str, Any]:
        """Analyze data and return structured findings with confidence score
        
        Returns structured analysis with:
        - status: 'pass', 'warning', 'fail', 'not_applicable'
        - confidence: 0.0-1.0
        - findings: detailed analysis
        - recommendations: actionable recommendations
        """
        system_prompt = f"""
You are an expert investment analyst performing due diligence.

IMPORTANT RULES:
1. Base your analysis ONLY on the provided context
2. If data is insufficient, set status to 'not_applicable' and explain what's missing
3. Never make up data or assume information not in the context
4. Provide a confidence score (0.0-1.0) based on data quality and completeness
5. Cite specific data points from the context in your findings

Respond in valid JSON format with this structure:
{{
    "status": "pass/warning/fail/not_applicable",
    "confidence": 0.85,
    "findings": "Detailed analysis based on context...",
    "recommendations": "Actionable recommendations...",
    "data_references": ["Specific data point 1", "Specific data point 2"]
}}
"""
        
        prompt = f"""
Check: {check_name}

Query: {query}

Context Data:
{context}

Analyze the above context and provide your assessment.
"""
        
        return self.generate_json_completion(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.1
        )
