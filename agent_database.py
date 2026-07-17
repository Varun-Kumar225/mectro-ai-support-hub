import os
from db_utils import get_db_connection

def fetch_faq_answer(detected_intent: str) -> str:
    """Connects to the database using shared utils and extracts policy text."""
    if detected_intent == "Unknown":
        return "No specific database policy found for this request."
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = "SELECT answer FROM faq WHERE category = %s;"
        cursor.execute(query, (detected_intent,))
        result = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if result:
            return result[0]
        return "Category not found in the database."
            
    except Exception as e:
        return f"Database error encountered: {str(e)}"