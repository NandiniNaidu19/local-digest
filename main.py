import os
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

# Retrieve the API key
api_key = os.getenv("GEMINI_API_KEY")

# Optional check to make sure it loaded properly
if not api_key:
    print("Error: GEMINI_API_KEY not found in .env file.")
else:
    print("Key loaded successfully!")