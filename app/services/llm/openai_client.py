import json
import httpx
from app.services.llm.base import LLMClient
from app.schemas import IntakeSummary
from app.config import settings
from fastapi import HTTPException


class OpenAIClient(LLMClient):
    def __init__(self):
        self.api_key = settings.openai_api_key
        self.api_url = "https://api.openai.com/v1/chat/completions"
    
    def summarize(self, answers: dict) -> IntakeSummary:
        """Summarize intake answers using OpenAI or deterministic fallback."""
        if not self.api_key:
            return self._deterministic_summary(answers)
        
        try:
            return self._openai_summary(answers)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"LLM summarization failed: {str(e)}"
            )
    
    def _deterministic_summary(self, answers: dict) -> IntakeSummary:
        """Create deterministic summary from answers dict."""
        summary_data = {
            "chief_complaint": answers.get("chief_complaint") or answers.get("complaint"),
            "symptoms": answers.get("symptoms", []) if isinstance(answers.get("symptoms"), list) else [],
            "duration": answers.get("duration"),
            "medications": answers.get("medications", []) if isinstance(answers.get("medications"), list) else [],
            "allergies": answers.get("allergies", []) if isinstance(answers.get("allergies"), list) else [],
            "red_flags": answers.get("red_flags", []) if isinstance(answers.get("red_flags"), list) else [],
            "suggested_triage": answers.get("suggested_triage") or answers.get("triage")
        }
        
        return IntakeSummary.model_validate(summary_data)
    
    def _openai_summary(self, answers: dict) -> IntakeSummary:
        """Call OpenAI API to summarize."""
        prompt = f"""Extract medical information from this intake form and return ONLY valid JSON matching this structure:
{{
  "chief_complaint": string or null,
  "symptoms": array of strings,
  "duration": string or null,
  "medications": array of strings,
  "allergies": array of strings,
  "red_flags": array of strings,
  "suggested_triage": string or null
}}

Intake form answers:
{json.dumps(answers, indent=2)}

Return ONLY JSON, no other text."""

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1
        }
        
        with httpx.Client(timeout=30.0) as client:
            response = client.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            
            content = data["choices"][0]["message"]["content"].strip()
            # Remove markdown code blocks if present
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            
            summary_dict = json.loads(content)
            return IntakeSummary.model_validate(summary_dict)


def get_llm_client() -> LLMClient:
    """Get configured LLM client."""
    return OpenAIClient()
