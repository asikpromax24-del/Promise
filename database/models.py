import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from database.db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    username = Column(String, nullable=True)
    full_name = Column(String, nullable=True)
    language = Column(String, default="bn")
    timezone = Column(String, default="Asia/Dhaka")
    quiet_start = Column(String, default="22:00")
    quiet_end = Column(String, default="07:00")
    reminder_intensity = Column(String, default="normal") # normal, gentle, strict
    vacation_mode = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    promises = relationship("Promise", back_populates="user", cascade="all, delete-orphan")

class Promise(Base):
    __tablename__ = "promises"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    promise_type = Column(String, nullable=False) # outbound, inbound, self
    person = Column(String, nullable=True) # Who is involved if outbound/inbound
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    deadline = Column(DateTime, nullable=False)
    status = Column(DateTime, nullable=True) # active, kept, extended, failed, cancelled
    status_str = Column(String, default="active")
    snooze_count = Column(Integer, default=0)
    extend_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User", back_populates="promises")
    history = relationship("PromiseHistory", back_populates="promise", cascade="all, delete-orphan")

class PromiseHistory(Base):
    __tablename__ = "promise_history"

    id = Column(Integer, primary_key=True, index=True)
    promise_id = Column(Integer, ForeignKey("promises.id"), nullable=False)
    action = Column(String, nullable=False) # created, updated, kept, extended, failed, snoozed, cancelled
    note = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    promise = relationship("Promise", back_populates="history")