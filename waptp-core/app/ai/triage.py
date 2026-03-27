import os
import json
from typing import Dict, Any, Optional
import httpx
from openai import AsyncOpenAI
import anthropic

class AITriageService:
    def __init__(self):
        self.provider = os.getenv("AI_PROVIDER", "local")
        self.openai_client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY")) if os.getenv("OPENAI_API_KEY") else None
        self.anthropic_client = anthropic.AsyncAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY")) if os.getenv("ANTHROPIC_API_KEY") else None
        self.ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama2")
    
    async def triage_finding(self, finding) -> Dict[str, Any]:
        """Run AI triage on a finding"""
        
        prompt = self._build_triage_prompt(finding)
        
        if self.provider == "openai" and self.openai_client:
            return await self._triage_openai(prompt, finding)
        elif self.provider == "anthropic" and self.anthropic_client:
            return await self._triage_anthropic(prompt, finding)
        else:
            return await self._triage_ollama(prompt, finding)
    
    def _build_triage_prompt(self, finding) -> str:
        return f"""You are a security expert triaging a vulnerability finding. Analyze this finding and determine if it's a true positive or false positive.

FINDING DETAILS:
Title: {finding.title}
Description: {finding.description}
Severity: {finding.severity}
Confidence: {finding.confidence}
URL: {finding.url}
Parameter: {finding.parameter}
Method: {finding.method}
Module: {finding.module_name}

EVIDENCE:
{json.dumps(finding.evidence, indent=2, default=str) if finding.evidence else "No evidence provided"}

Analyze:
1. Is this likely a true positive or false positive?
2. What is your confidence level (certain, high, medium, low)?
3. Provide detailed reasoning
4. Suggest the correct severity if different
5. Suggest better title if needed
6. Tag with relevant categories

Respond in JSON format:
{{
    "is_false_positive": true/false,
    "confidence": "certain|high|medium|low",
    "reasoning": "detailed explanation",
    "suggested_severity": "critical|high|medium|low|info|null",
    "suggested_title": "better title or null",
    "tags": ["tag1", "tag2"]
}}"""
    
    async def _triage_openai(self, prompt: str, finding) -> Dict[str, Any]:
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a security vulnerability triage expert. Respond only with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            content = response.choices[0].message.content
            result = json.loads(content)
            result["model_used"] = "openai-gpt4"
            from datetime import datetime
            result["triaged_at"] = datetime.utcnow().isoformat()
            return result
        except Exception as e:
            return self._fallback_triage(finding, f"OpenAI error: {str(e)}")
    
    async def _triage_anthropic(self, prompt: str, finding) -> Dict[str, Any]:
        try:
            response = await self.anthropic_client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}]
            )
            content = response.content[0].text
            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(content)
            result["model_used"] = "anthropic-claude"
            from datetime import datetime
            result["triaged_at"] = datetime.utcnow().isoformat()
            return result
        except Exception as e:
            return self._fallback_triage(finding, f"Anthropic error: {str(e)}")
    
    async def _triage_ollama(self, prompt: str, finding) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.ollama_host}/api/generate",
                    json={
                        "model": self.ollama_model,
                        "prompt": prompt,
                        "stream": False,
                        "format": "json"
                    },
                    timeout=120.0
                )
                data = response.json()
                result = json.loads(data.get("response", "{}"))
                result["model_used"] = f"ollama-{self.ollama_model}"
                from datetime import datetime
                result["triaged_at"] = datetime.utcnow().isoformat()
                return result
        except Exception as e:
            return self._fallback_triage(finding, f"Ollama error: {str(e)}")
    
    def _fallback_triage(self, finding, error_msg: str) -> Dict[str, Any]:
        from datetime import datetime
        return {
            "is_false_positive": False,
            "confidence": "unknown",
            "reasoning": f"AI triage failed: {error_msg}. Manual review required.",
            "suggested_severity": None,
            "suggested_title": None,
            "tags": ["manual-review-required"],
            "model_used": "fallback",
            "triaged_at": datetime.utcnow().isoformat()
        }
    
    async def batch_triage(self, findings: list) -> list:
        """Triage multiple findings in batch"""
        results = []
        for finding in findings:
            result = await self.triage_finding(finding)
            results.append(result)
        return results
