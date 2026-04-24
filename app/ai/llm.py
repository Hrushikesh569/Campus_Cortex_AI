import os
import json
import logging
import google.generativeai as genai
from dotenv import load_dotenv
from app.database.models import UserAccount

load_dotenv()
logger = logging.getLogger(__name__)

api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

def detect_intent_llm(message_text: str) -> str:
    if not api_key:
        return _fallback_intent(message_text)
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        prompt = f"""
        Analyze the following user message and classify it into EXACTLY ONE of these categories:
        ATTENDANCE - Asking about presence, absence, late, leaves.
        RESULT - Asking about marks, grades, test scores, assignments.
        SUPPORT - Asking about fees, timings, admin contact, general help.
        PDF_REQUEST - Asking for a report card or certificate document.
        UNKNOWN - Anything else that doesn't fit the above.

        Respond with ONLY the exact label string (e.g. RESULT). Do not add any other text.
        
        Message: "{message_text}"
        """
        response = model.generate_content(prompt)
        intent = response.text.strip().upper()
        if intent in ["ATTENDANCE", "RESULT", "SUPPORT", "PDF_REQUEST", "UNKNOWN"]:
            return intent
        return "UNKNOWN"
    except Exception as e:
        logger.error(f"Error detecting intent with LLM: {e}")
        return "UNKNOWN"

def _fallback_intent(text: str) -> str:
    text = text.lower()
    if any(word in text for word in ["attend", "present", "absent", "leave"]): return "ATTENDANCE"
    if any(word in text for word in ["mark", "score", "grade", "result", "assignment"]): return "RESULT"
    if any(word in text for word in ["fee", "time", "contact", "help", "support", "admin"]): return "SUPPORT"
    if any(word in text for word in ["pdf", "report", "certificate"]): return "PDF_REQUEST"
    return "UNKNOWN"

def generate_reply_llm(intent: str, data: dict, user: UserAccount) -> str:
    if not api_key:
        return _fallback_reply(intent, data, user)
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        prompt = f"""
        You are a helpful and warm WhatsApp education assistant.
        Given the following data, write a concise human-like WhatsApp response.
        Rules:
        - Concise and warm
        - NO hallucinations. Do not invent any facts, numbers, names, or contact information.
        - Use ONLY the supplied data.
        
        User context: Name is {user.username}, Role is {user.role}.
        Intent detected: {intent}
        Data extracted: {json.dumps(data)}
        
        Write the WhatsApp reply now:
        """
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        logger.error(f"Error generating reply with LLM: {e}")
        return _fallback_reply(intent, data, user)

def _fallback_reply(intent: str, data: dict, user: UserAccount) -> str:
    if "error" in data: return f"Sorry, {data['error']}"
    if intent == "ATTENDANCE": return f"Attendance info for {user.username}: Today is {data.get('today_status', 'unknown')}. Overall attendance is {data.get('attendance_percent', 0)}%."
    elif intent == "RESULT": return f"Latest result in {data.get('subject_title', 'Unknown')}: {data.get('score', 0)}/{data.get('total', 0)}."
    elif intent == "SUPPORT": return data.get("info", "For further support, please contact the admin desk.")
    elif intent == "PDF_REQUEST": return data.get("info", "Generating PDF...")
    else: return data.get("info", "I'm not sure how to respond to that.")
