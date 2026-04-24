from datetime import date
from sqlalchemy.orm import Session
from app.database.models import UserAccount, ParentStudentLink, Attendance, AssignmentSubmission, ClassSession, Assignment
import logging

logger = logging.getLogger(__name__)

def get_student_id_for_user(db: Session, user: UserAccount) -> int | None:
    if user.role.lower() == "student":
        return user.id
    elif user.role.lower() == "parent":
        link = db.query(ParentStudentLink).filter(ParentStudentLink.parent_id == user.id).first()
        if link:
            return link.student_id
    return None

def get_attendance_data(db: Session, user: UserAccount) -> dict:
    student_id = get_student_id_for_user(db, user)
    if not student_id:
        return {"error": "Could not identify linked student record."}

    records = db.query(Attendance).filter(Attendance.student_id == student_id).all()
    total = len(records)
    if total == 0:
        return {"today_status": "NO_DATA", "attendance_percent": 0.0}

    present_late_count = sum(1 for r in records if r.status in ["PRESENT", "LATE"])
    percent = (present_late_count / total) * 100

    today = date.today()
    today_record = db.query(Attendance).join(ClassSession).filter(
        Attendance.student_id == student_id, 
        ClassSession.session_date == today
    ).first()
    today_status = today_record.status if today_record else "NO_DATA"

    return {"today_status": today_status, "attendance_percent": round(percent, 2)}

def get_result_data(db: Session, user: UserAccount, message_text: str = "") -> dict:
    student_id = get_student_id_for_user(db, user)
    if not student_id:
        return {"error": "Could not identify linked student record."}

    latest_sub = db.query(AssignmentSubmission).filter(AssignmentSubmission.user_id == student_id).order_by(AssignmentSubmission.id.desc()).first()
    if not latest_sub:
        return {"error": "No results found."}
        
    assignment = db.query(Assignment).filter(Assignment.id == latest_sub.assignment_id).first()
    subject_title = assignment.title if assignment else "Unknown Subject"

    return {
        "subject_title": subject_title, 
        "score": latest_sub.score, 
        "total": latest_sub.total, 
        "percentage": round(latest_sub.percentage, 2) if latest_sub.percentage else 0
    }

def get_support_response(message_text: str) -> dict:
    text = message_text.lower()
    if "fee" in text:
        return {"info": "The deadline for the next fee installment is the 15th of next month."}
    elif "time" in text or "timings" in text:
        return {"info": "School timings are from 8:00 AM to 3:00 PM, Monday to Friday."}
    elif "admin" in text or "contact" in text:
        return {"info": "You can contact the admin desk at admin@school.edu or call +1234567890."}
    return {"info": "For general support, please visit our helpdesk on campus."}

def route_intent(intent: str, user: UserAccount, message_text: str, db: Session) -> dict:
    if intent == "ATTENDANCE":
        return get_attendance_data(db, user)
    elif intent == "RESULT":
        return get_result_data(db, user, message_text)
    elif intent == "SUPPORT":
        return get_support_response(message_text)
    elif intent == "PDF_REQUEST":
        return {"info": "Generating PDF. We will send it to you shortly."}
    else:
        return {"info": "I didn't quite understand that. You can ask about attendance, results, fees, or timings."}
