
import os
from dotenv import load_dotenv
from google import genai

# Load the API key from the .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# Check whether API key exists
if not api_key:
    print("ERROR: Gemini API key not found!")
    print("Please check your .env file.")
    raise SystemExit(1)

# Connect to Gemini
client = genai.Client(api_key=api_key)

try:
    print("Connecting to Gemini API...")

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=(
            "Explain AI-based customer support "
            "ticket classification in two sentences."
        )
    )

    print("\nGemini API Connected Successfully!")
    print("\nAI Generated Response:")
    print(response.text)

except Exception as error:
    print("\nGemini API Connection Failed!")
    print("Error:", error)
