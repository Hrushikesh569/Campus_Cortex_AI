import logging
from fastapi import APIRouter, Request, Response
from app.ai.agent import process_message_with_graph

router = APIRouter()
logger = logging.getLogger(__name__)

def generate_twilio_text_response(message: str) -> Response:
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{message}</Message>
</Response>"""
    return Response(content=twiml, media_type="application/xml")

@router.post("/webhook")
async def webhook_handler(request: Request):
    """Receives Twilio incoming messages and triggers the LangGraph Agent."""
    try:
        form_data = await request.form()
        phone_number = form_data.get("From", "")
        message_text = form_data.get("Body", "")
        
        logger.info(f"Received message from {phone_number}: {message_text}")
        
        if not phone_number:
            return generate_twilio_text_response("Error: Missing 'From' in payload.")
            
        # Trigger the LangGraph Agent Pipeline
        reply_text = process_message_with_graph(phone_number, message_text)
        
        # We can either let Twilio handle the reply organically via the API inside the graph,
        # or return it in the webhook. Standard practice when using the SDK inside the node
        # is to return an empty TwiML response here so Twilio knows it was received.
        return generate_twilio_text_response("")
        
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return generate_twilio_text_response("An internal server error occurred.")
