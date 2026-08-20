from app.config import settings
from typing import Any
import logging

logger = logging.getLogger(__name__)

def get_llm_response(prompt: str, system_message: str, response_format) -> Any:
    raw_text = None
    try:
        if settings.LLM_PROVIDER == "openai":
            logger.info(f"Using LLM Provider: openai, Model: gpt-4o")
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            raw_text = response.choices[0].message.content
            
        elif settings.LLM_PROVIDER == "gemini":
            logger.info(f"Using LLM Provider: gemini, Model: {settings.GEMINI_MODEL}")
            from google import genai
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            combined_prompt = f"{system_message}\n\nUser Input:\n{prompt}"
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=combined_prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": response_format
                }
            )
            raw_text = response.text
        else:
            raise ValueError(f"Unknown LLM provider: {settings.LLM_PROVIDER}")
            
        logger.debug(f"Raw LLM Response: {raw_text}")
        
    except Exception as e:
        logger.error(f"LLM API Call Failed (Provider: {settings.LLM_PROVIDER}): {str(e)}")
        raise RuntimeError(f"LLM service error using {settings.LLM_PROVIDER}: {str(e)}") from e

    try:
        return response_format.model_validate_json(raw_text)
    except Exception as valid_e:
        schema_name = getattr(response_format, '__name__', 'UnknownSchema')
        logger.error(f"Validation failed for schema {schema_name}")
        logger.error(f"Returned JSON: {raw_text}")
        logger.error(f"Validation Error: {valid_e}")
        raise RuntimeError(f"LLM output validation error for {schema_name}: {valid_e}")
