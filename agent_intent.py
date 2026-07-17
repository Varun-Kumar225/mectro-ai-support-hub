import os
import json
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

# Dictionary map for local fallback matching if Gemini fails
LOCAL_INTENT_KEYWORDS = {
    "Refund Policy": ["refund", "money back", "return cash", "chargeback"],
    "Cancel Order": ["cancel", "stop order", "cancellation", "abort"],
    "Payment Issue": ["payment", "failed", "deducted", "transaction", "card error"],
    "Shipping Information": ["shipping", "track", "delivery", "courier", "days"],
    "Return Policy": ["return", "exchange", "send back", "damaged item"]
}

def local_fallback_intent(query: str) -> str:
    """Fallback function that checks simple keywords if the AI API fails."""
    query_lower = query.lower()
    for category, keywords in LOCAL_INTENT_KEYWORDS.items():
        if any(keyword in query_lower for keyword in keywords):
            return category
    return "Unknown"

def detect_intent(customer_query: str) -> str:
    """Analyzes customer query using Gemini, with a local keyword fallback."""
    categories = ["Refund Policy", "Cancel Order", "Payment Issue", "Shipping Information", "Return Policy"]
    
    # Try using the Gemini Model
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash", 
            temperature=0, 
            google_api_key=os.getenv("GEMINI_API_KEY")
        )
        
        template = """
        You are an Intent Detection Agent for Mectro Company's customer support.
        Your sole task is to analyze the user's input and classify it into EXACTLY ONE of the following categories:
        {categories_list}
        
        If the input does not match or relate to any of the categories above, classify it as "Unknown".
        Return ONLY a raw JSON object with a single key "intent". Do not include markdown formatting or backticks.
        
        User Input: "{query}"
        """
        prompt = PromptTemplate.from_template(template)
        formatted_prompt = prompt.format(
            categories_list=", ".join([f'"{c}"' for c in categories]),
            query=customer_query
        )
        
        response = llm.invoke(formatted_prompt)
        raw_content = response.content.strip()
        
        if raw_content.startswith("```json"):
            raw_content = raw_content.replace("```json", "", 1)
        if raw_content.endswith("```"):
            raw_content = raw_content[:-3].strip()
            
        data = json.loads(raw_content)
        return data.get("intent", "Unknown")
        
    except Exception as e:
        # GEMINI FAILED (Quota exceeded or net error) -> Trigger Local Engine
        print(f"⚠️ Gemini API Error (Intent): {e}. Triggering local fallback.")
        return local_fallback_intent(customer_query)