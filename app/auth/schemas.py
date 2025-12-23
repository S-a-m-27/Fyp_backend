from pydantic import BaseModel,EmailStr
from typing import Optional , List
from datetime import datetime
import uuid

class UserCreate(BaseModel):
    fname: str
    lname: str
    age: int
    email: EmailStr
    password: str

class SignupResponse(BaseModel):
    message: str
    email: EmailStr


class UserResponse(BaseModel):
    id: uuid.UUID
    fname: str
    lname: str
    age: Optional[int]
    email: EmailStr

    class Config:
        from_attributes = True

class Authresponse(BaseModel):
    access_token: str
    token_type: str
    user : UserResponse


class UserLogin(BaseModel):
    email: EmailStr
    password: str

class PatientSignup(BaseModel):
    email: EmailStr
    name: str
    pin: str
    age: int
    interest: List[str]

class PatientLogin(BaseModel):
    patient_id: uuid.UUID
    pin: str

class PatientResponse(BaseModel):
    id: uuid.UUID
    patient_name: str
    age: int
    interest: Optional[List[str]]
    caretaker_mail: EmailStr

    class Config:
        from_attributes = True

class PatientAuthResponse(BaseModel):
    access_token: str
    token_type: str
    patient: PatientResponse