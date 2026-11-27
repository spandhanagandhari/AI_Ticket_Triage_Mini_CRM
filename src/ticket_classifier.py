
import os
import json
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key not found in .env file")

# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

# Use the same model that worked in your API test
MODEL_NAME = "gemini-3.5-flash-lite"

def is_vague_ticket(issue):
    """
    Check whether the customer complaint is empty or unclear.
    """

    if not isinstance(issue, str) or not issue.strip():
        return True

    vague_messages = [
        "it is not working",
        "not working",
        "help",
        "problem",
        "issue",
        "something is wrong",
        "nothing is working",
        "it doesn't work",
        "not good"
    ]

    return issue.strip().lower() in vague_messages


def classify_ticket(issue):
    """
    Use Gemini AI to classify a customer support ticket.
    Returns category, priority and suggested reply.
    """

    # Handle empty or vague tickets without calling the API
    if is_vague_ticket(issue):
        return {
            "category": "needs clarification",
            "priority": "low",
            "suggested_reply": (
                "Could you please explain the issue in more detail? "
                "Please share the device name and what happens when you try to use it."
            ),
            "status": "needs clarification"
        }

    prompt = f"""
    You are an experienced customer support ticket classification assistant.

    Analyze the following customer complaint:

    Customer Issue: {issue}

    Classify the complaint using these rules:

    CATEGORY:
    - hardware: Physical device, battery, charging or component problems.
    - connectivity: GPS, network, signal or connection problems.
    - software: Application crashes, login errors, bugs or software problems.
    - billing: Payments, subscriptions, refunds or incorrect charges.

    
    PRIORITY:
    Follow these priority rules carefully.

    HIGH:
    - Device completely fails to power on.
    - Device overheats during normal operation.
    - GPS tracker fails to send location data.
    - GPS device displays incorrect location.
    - Device cannot connect to the GPS network.
    - Customer is charged twice for a subscription.
    - Payment is deducted but subscription is not activated.

    MEDIUM:
    - Mobile application crashes.
    - Customer cannot log in to the application.
    - Device battery drains quickly.
    - Tracker frequently disconnects from the mobile network.
    - Application freezes while viewing reports.
    - Customer requests a refund for an incorrect subscription charge.
    - Charging port is damaged.

    LOW:
    - General enquiries.
    - Minor inconvenience.
    - Non-urgent requests.
    - Vague complaints requiring clarification.

    IMPORTANT:
    - Do not classify every software issue as high priority.
    - Do not classify every billing issue as high priority.
    - Distinguish GPS tracking failure from occasional network
      disconnection.
    - Follow the above examples when similar complaints occur.
    - Return only one priority: high, medium, or low.


    SUGGESTED REPLY:
    Write a polite customer support response in exactly two sentences.
    Make the response relevant to the complaint.
    Do not claim that an issue has already been fixed.

    Return ONLY valid JSON in this exact format:

    {{
        "category": "hardware",
        "priority": "medium",
        "suggested_reply": "First sentence. Second sentence."
    }}
    """

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={
                "response_mime_type": "application/json"
            }
        )

        result = json.loads(response.text)

        category = result.get("category", "").lower()
        priority = result.get("priority", "").lower()
        suggested_reply = result.get("suggested_reply", "").strip()

        # Validate AI-generated category
        valid_categories = [
            "hardware",
            "connectivity",
            "software",
            "billing"
        ]

        valid_priorities = ["low", "medium", "high"]

        if category not in valid_categories:
            raise ValueError("Invalid category returned by AI")

        if priority not in valid_priorities:
            raise ValueError("Invalid priority returned by AI")

        if not suggested_reply:
            raise ValueError("AI did not generate a suggested reply")

        return {
            "category": category,
            "priority": priority,
            "suggested_reply": suggested_reply,
            "status": "open"
        }

    except Exception as error:
        print(f"Classification error: {error}")
        raise
