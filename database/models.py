from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, Float, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(String(20), unique=True, nullable=False)
    name = Column(String(50), nullable=False)
    phone = Column(String(20))
    email = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    lost_items = relationship('LostItem', back_populates='user', cascade='all, delete-orphan')
    found_items = relationship('FoundItem', back_populates='user', cascade='all, delete-orphan')
    notifications = relationship('Notification', back_populates='user', cascade='all, delete-orphan')

class LostItem(Base):
    __tablename__ = 'lost_items'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    item_name = Column(String(100), nullable=False)
    category = Column(String(50))
    description = Column(Text)
    location = Column(String(200))
    lost_time = Column(DateTime)
    status = Column(Enum('pending', 'matched', 'found'), default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship('User', back_populates='lost_items')
    matches = relationship('Match', foreign_keys='Match.lost_item_id', back_populates='lost_item')

class FoundItem(Base):
    __tablename__ = 'found_items'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    item_name = Column(String(100), nullable=False)
    category = Column(String(50))
    description = Column(Text)
    location = Column(String(200))
    found_time = Column(DateTime)
    status = Column(Enum('pending', 'matched', 'returned'), default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship('User', back_populates='found_items')
    matches = relationship('Match', foreign_keys='Match.found_item_id', back_populates='found_item')

class Match(Base):
    __tablename__ = 'matches'
    
    id = Column(Integer, primary_key=True)
    lost_item_id = Column(Integer, ForeignKey('lost_items.id'), nullable=False)
    found_item_id = Column(Integer, ForeignKey('found_items.id'), nullable=False)
    similarity_score = Column(Float, nullable=False)
    status = Column(Enum('pending', 'confirmed', 'rejected'), default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    lost_item = relationship('LostItem', back_populates='matches', foreign_keys=[lost_item_id])
    found_item = relationship('FoundItem', back_populates='matches', foreign_keys=[found_item_id])
    notifications = relationship('Notification', back_populates='match')

class Notification(Base):
    __tablename__ = 'notifications'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    match_id = Column(Integer, ForeignKey('matches.id'), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='notifications')
    match = relationship('Match', back_populates='notifications')
