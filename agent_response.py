import os
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

def local_fallback_response(query: str, database_info: str) -> str:
    """Gracefully builds a structural plain text response without calling the LLM API."""
    if "No specific database policy" in database_info or "not found" in database_info:
        return (
            "Hello! Thank you for reaching out to Mectro Company Support. "
            "We couldn't locate a standard policy matching your request in our system. "
            "To resolve this quickly, we are transferring you directly to a live human agent. Please hold."
        )
    
    return (
        f"Hello! Thank you for contacting Mectro Company Support regarding your request.\n\n"
        f"Here is the official policy details from our records:\n\"{database_info}\"\n\n"
        f"If this does not fully address your inquiry, please let us know so we can assist you further!"
    )

def generate_final_response(customer_query: str, database_info: str) -> str:
    """Generates a response using Gemini, falling back to clean templates if tokens hit a limit."""
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash", 
            temperature=0.3, 
            google_api_key=os.getenv("GEMINI_API_KEY")
        )
        
        template = """
        You are a professional, empathetic, and polite Customer Support Agent for Mectro Company.
        Your job is to answer the customer's query using ONLY the accurate information retrieved from our official company database.
        
        Official Database Information: {db_info}
        Customer's Query: "{query}"
        
        Final Response:
        """
        prompt = PromptTemplate.from_template(template)
        formatted_prompt = prompt.format(db_info=database_info, query=customer_query)
        
        response = llm.invoke(formatted_prompt)
        return response.content.strip()
        
    except Exception as e:
        # GEMINI FAILED -> Trigger Local Formatting Rule Engine
        print(f"⚠️ Gemini API Error (Response): {e}. Triggering local fallback.")
        return local_fallback_response(customer_query, database_info)