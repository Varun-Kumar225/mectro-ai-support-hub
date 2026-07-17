from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agent_intent import detect_intent
from agent_database import fetch_faq_answer
from agent_response import generate_final_response

# Initialize FastAPI app
app = FastAPI(title="Mectro AI Multi-Agent Customer Support System")

# Define the structure for incoming customer requests
class CustomerRequest(BaseModel):
    query: str

# Define the structure for the API's response
class SupportResponse(BaseModel):
    query: str
    detected_intent: str
    final_response: str

@app.get("/")
def home():
    return {"message": "Mectro AI Customer Support API is running successfully."}

@app.post("/support/ask", response_model=SupportResponse)
def handle_customer_support(request: CustomerRequest):
    """
    Chained multi-agent agentic workflow endpoint.
    Customer Query -> Intent Detection -> DB Lookup -> Response Generation
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query text cannot be empty.")
    
    try:
        # Step 1: Run Agent 1 (Intent Detection)
        intent = detect_intent(request.query)
        
        # Step 2: Run Agent 2 (Database Lookup)
        db_info = fetch_faq_answer(intent)
        
        # Step 3: Run Agent 3 (Friendly Response Generation)
        final_answer = generate_final_response(request.query, db_info)
        
        # Return the final structured object back to the user
        return SupportResponse(
            query=request.query,
            detected_intent=intent,
            final_response=final_answer
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")