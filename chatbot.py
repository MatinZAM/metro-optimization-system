"""
Smart Analytical Chatbot Module.
Integrates with Google Gemini API to explain OR results.
"""
from google import genai
from google.genai import types
from typing import Dict, Any

class MetroChatbot:
    """
    AI Chatbot acting as an Operations Research consultant for Metro Management.
    """
    def __init__(self, api_key: str):
        """
        Initializes the official Google GenAI client.
        
        Args:
            api_key (str): API Key from Google AI Studio.
        """
        self.client = genai.Client(api_key=api_key)

    def generate_insights(self, lp_results: Dict[str, Any], ga_results: Dict[str, Any], user_query: str, model_name: str) -> str:
        """
        Generates managerial insights based on LP and GA outputs using Gemini.
        """
        system_prompt = f"""
        You are a Senior Operations Research Analyst and AI Expert managing a Metro Network.
        Here are the latest optimization results:
        
        1. Linear Programming (Dispatch Frequency):
        {lp_results}
        * Note: 'shadow_prices' represent the marginal cost (electricity/wear) of adding one more passenger capacity.
        
        2. Genetic Algorithm (Maintenance Scheduling):
        Feasible (No capacity overflow): {ga_results.get('is_feasible')}
        Daily Distribution of Maintenance: {ga_results.get('daily_distribution')}
        
        Please provide a professional, concise, and analytical response in Persian (Farsi).
        Explain the mathematical intuition behind the shadow prices if asked, and give actionable managerial advice.
        """
        
        try:
            response = self.client.models.generate_content(
                model=model_name,
                contents=user_query,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                )
            )
            return response.text
        except Exception as e:
            return f"خطا در ارتباط با سرورهای گوگل: {str(e)}"