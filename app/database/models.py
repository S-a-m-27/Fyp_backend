from sqlalchemy import Column,String,Boolean,Integer,DateTime,ForeignKey,Float,Text,UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID,ARRAY
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.database.connections import Base

class Caretaker(Base):
    __tablename__ = "caretaker"

    id=Column (UUID(as_uuid=True),primary_key=True,default=uuid.uuid4(),index=True)
    fname = Column(String,nullable=False)
    lname = Column(String,nullable=False)
    age = Column(Integer , nullable=True )
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

    ###################################################
    patient = relationship("Patient",back_populates='caretaker')

class Patient(Base):
    __tablename__ = "patients"

    caretaker_id = Column(ForeignKey("caretaker.id",ondelete='CASCADE'),nullable=False)
    
    id=Column (UUID(as_uuid=True),primary_key=True,default=uuid.uuid4(),index=True)
    patient_name = Column(String,nullable=False)
    patient_pin = Column(String,nullable = False)
    caretaker_mail = Column(String,nullable=False)
    age = Column(Integer,nullable = False)
    interest = Column(ARRAY(String),nullable=True)
    #####################################################

    caretaker = relationship("Caretaker",back_populates='patient')
    memories = relationship("Memory",back_populates='patient', cascade="all, delete-orphan")

class Memory(Base):
    __tablename__ = "memories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4(), index=True)
    patient_id = Column(ForeignKey("patients.id", ondelete='CASCADE'), nullable=False, index=True)
    images = Column(ARRAY(String), nullable=False)  # Array of image URLs/paths
    relations = Column(ARRAY(String), nullable=False)  # Array of relation names (e.g., "family", "friend")
    names = Column(ARRAY(String), nullable=False)  # Array of person names (e.g., "John", "Mary")
    generic_memories = Column(ARRAY(String), nullable=True)  # Generic memories - will be populated by another API
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    #####################################################
    patient = relationship("Patient", back_populates='memories')

