from sqlalchemy import Column, Integer, String, ForeignKey, Date, Float, DateTime, Boolean, Text
from app.database.connection import Base
import datetime

class UserAccount(Base):
    __tablename__ = "user_account"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=True)
    full_name = Column(String, nullable=True)
    role = Column(String, nullable=False)
    school_id = Column(Integer, nullable=False)
    phone_number = Column(String, unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class ParentStudentLink(Base):
    __tablename__ = "parent_student_link"
    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, ForeignKey("user_account.id", ondelete="CASCADE"), nullable=False)
    student_id = Column(Integer, ForeignKey("user_account.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Classroom(Base):
    __tablename__ = "classroom"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    school_id = Column(Integer, nullable=False)
    grade_level = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class ClassroomMembership(Base):
    __tablename__ = "classroom_membership"
    id = Column(Integer, primary_key=True, index=True)
    classroom_id = Column(Integer, ForeignKey("classroom.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("user_account.id", ondelete="CASCADE"), nullable=False)
    role = Column(String, default="student")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class ClassSession(Base):
    __tablename__ = "class_session"
    id = Column(Integer, primary_key=True, index=True)
    classroom_id = Column(Integer, ForeignKey("classroom.id", ondelete="CASCADE"), nullable=False)
    session_date = Column(Date, nullable=False)
    topic = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("user_account.id", ondelete="CASCADE"), nullable=False)
    session_id = Column(Integer, ForeignKey("class_session.id", ondelete="CASCADE"), nullable=False)
    status = Column(String, nullable=False)
    marked_at = Column(DateTime, default=datetime.datetime.utcnow)

class Assignment(Base):
    __tablename__ = "assignment"
    id = Column(Integer, primary_key=True, index=True)
    classroom_id = Column(Integer, ForeignKey("classroom.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    max_score = Column(Float, nullable=True)
    due_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class AssignmentSubmission(Base):
    __tablename__ = "assignment_submission"
    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("assignment.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("user_account.id", ondelete="CASCADE"), nullable=False)
    score = Column(Float, nullable=True)
    total = Column(Float, nullable=True)
    percentage = Column(Float, nullable=True)
    feedback = Column(Text, nullable=True)
    submitted_at = Column(DateTime, default=datetime.datetime.utcnow)

class MessageLog(Base):
    __tablename__ = "message_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user_account.id", ondelete="CASCADE"), nullable=True)
    phone_number = Column(String, nullable=True)
    incoming_message = Column(Text, nullable=True)
    detected_intent = Column(String, nullable=True)
    outgoing_reply = Column(Text, nullable=True)
    delivery_status = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
