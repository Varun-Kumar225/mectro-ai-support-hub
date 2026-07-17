import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

def get_db_connection():
    """Parses DATABASE_URL and returns an active MySQL connection object."""
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL variable is missing from your configuration.")
    
    # Clean up prefix and break down string components securely
    clean_url = db_url.replace("mysql+mysqlconnector://", "")
    credentials, rest = clean_url.split("@")
    user, password = credentials.split(":")
    host_port, database = rest.split("/")
    host, port = host_port.split(":")

    return mysql.connector.connect(
        host=host,
        port=int(port),
        user=user,
        password=password,
        database=database
    )