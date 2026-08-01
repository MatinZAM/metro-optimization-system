"""
Smart Analytical Chatbot Module.
Integrates with Infron API (OpenAI-Compatible) to explain OR results.
"""
from openai import OpenAI
from typing import Dict, Any

class MetroChatbot:
    """
    AI Chatbot acting as an Operations Research consultant for Metro Management.
    """
    def __init__(self, api_key: str):
        """
        Initializes the Infron (OpenAI-compatible) AI client.
        
        Args:
            api_key (str): API Key from Infron.
        """
        self.client = OpenAI(
            api_key=api_key,
            # هدایت درخواست‌ها به سرور Infron به جای سرورهای اصلی OpenAI
            base_url="https://llm.onerouter.pro/v1"
        )
        
        # استفاده از مدل Qwen بر اساس درخواست شما
        self.model_name = 'qwen/qwen3.8-max-preview:free'

    def generate_insights(self, lp_results: Dict[str, Any], ga_results: Dict[str, Any], user_query: str) -> str:
        """
        Generates managerial insights based on LP and GA outputs.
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
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_query}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"خطا در ارتباط با Infron API: {str(e)}"