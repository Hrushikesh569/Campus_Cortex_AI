import logging
from sqlalchemy.orm import Session
from app.database.models import UserAccount

logger = logging.getLogger(__name__)

def identify_user_by_phone(db: Session, phone_number: str) -> UserAccount | None:
    try:
        # Twilio sends 'whatsapp:+916300875092'. Clean it.
        clean_phone = phone_number.replace('whatsapp:', '').replace('+91', '').strip()
        
        user = db.query(UserAccount).filter(UserAccount.phone_number == clean_phone).first()
        if user:
            logger.info(f"User identified: {user.username} ({user.role})")
        else:
            logger.warning(f"No user found for phone: {clean_phone} (Original: {phone_number})")
        return user
    except Exception as e:
        logger.error(f"Error identifying user by phone: {e}")
        return None

def authorize_user_role(user: UserAccount) -> bool:
    if not user or not user.role:
        return False
    valid_roles = ["student", "parent"]
    if user.role.lower() in valid_roles:
        return True
    logger.warning(f"Unauthorized role '{user.role}' for user {user.username}")
    return False
