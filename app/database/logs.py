import logging
from sqlalchemy.orm import Session
from app.database.models import MessageLog

logger = logging.getLogger(__name__)

def log_interaction(db: Session, user_id: int | None, phone_number: str, 
                    incoming_message: str, detected_intent: str, 
                    outgoing_reply: str, status: str) -> None:
    try:
        log_entry = MessageLog(
            user_id=user_id,
            phone_number=phone_number,
            incoming_message=incoming_message,
            detected_intent=detected_intent,
            outgoing_reply=outgoing_reply,
            delivery_status=status
        )
        db.add(log_entry)
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to log interaction: {e}")
