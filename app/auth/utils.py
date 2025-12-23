import secrets
import requests
import logging
import hashlib
from sqlalchemy.orm import Session
from app.database.models import Caretaker,Patient
from app.core import verify_password, hash_password
from app.config.Settings import get_settings
from datetime import datetime, timedelta
import uuid

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

settings = get_settings()

def check_user_exsists(db : Session ,email : str ) -> bool:
    user = db.query(Caretaker).filter(Caretaker.email == email).first()
    return user is not None

def check_patient_exsists(db : Session , email : str , name : str):
        logger.info(f"Checking Exsistance of Patient {name} for caretaker email {email}")
        patient = db.query(Patient).filter(email == Patient.caretaker_mail).first()
        if patient :
            return True
        else :
            return False


def create_user(db : Session , email : str, password : str, fname : str , lname : str , age : int ):
    try:
        logger.info(f"Creating user with email {email}")
        hashed_password = hash_password(password)

        db_Caretaker = Caretaker(
                fname = fname,
                lname = lname,
                age = age,
                email = email,
                hashed_password = hashed_password,
        )
        db.add(db_Caretaker)
        db.commit()
        db.refresh(db_Caretaker)
        logger.info(f"user Created Succefully with id {db_Caretaker.id}")
        return db_Caretaker
    except Exception as e:
            logger.error(f"Error Creating User : {str(e)}", exc_info=True)
            db.rollback()
            raise

def authenticate_user(db : Session , email : str , password : str):

    try:
        logger.info(f"Authenticating user with email {email}")
        user = db.query(Caretaker).filter(email == Caretaker.email).first()
        if not user:
            logger.warning(f"User not found for email: {email}")
            return False
        if not verify_password(password, user.hashed_password):
            logger.warning(f"Invalid password for email: {email}")
            return False
        logger.info(f"User authenticated successfully: {email}")
        return user
    except Exception as e:
        logger.error(f"Error authenticating user: {str(e)}", exc_info=True)
        return False

def authenticate_patient(db : Session , patient_id : uuid.UUID , pin : str):

    try:
        logger.info(f"Authenticating patient with id {patient_id}")
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            logger.warning(f"Patient not found for id: {patient_id}")
            return False
        if not verify_password(pin, patient.patient_pin):
            logger.warning(f"Invalid pin for patient id: {patient_id}")
            return False
        logger.info(f"Patient authenticated successfully: {patient.patient_name} (id: {patient_id})")
        return patient
    except Exception as e:
        logger.error(f"Error authenticating patient: {str(e)}", exc_info=True)
        return False

def get_current_patient(token: str, db: Session):
    """Verify JWT token and return patient user"""
    try:
        from app.auth.jwt_handler import decode_token
        from fastapi import HTTPException, status
        
        payload = decode_token(token)
        patient_id_str: str = payload.get("sub")
        if patient_id_str is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        try:
            patient_id = uuid.UUID(patient_id_str)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid patient ID in token"
            )
        
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Patient not found"
            )
        return patient
    except HTTPException:
        raise
    except ValueError:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    except Exception as e:
        from fastapi import HTTPException, status
        logger.error(f"Error getting current patient: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )

def create_patient(db : Session , name : str , email : str , pin : str , age : int ,interest):

    try :
        logger.info(f"Signup request for patient {name} under caretaker email {email}")
        caretaker_id = db.query(Caretaker.id).filter(Caretaker.email == email).first()
        hashed_pin = hash_password(pin)

        caretaker_id = caretaker_id[0]
        db_patient = Patient(
            caretaker_id =caretaker_id,
            patient_name = name,
            caretaker_mail = email,
            age = age,
            interest = interest,
            patient_pin = hashed_pin,
        )

        db.add(db_patient)
        db.commit()
        db.refresh(db_patient)
        logger.info(f"Patient added succesfully with name {db_patient.patient_name}")
        return db_patient

    except Exception as e:
        logger.error(f"Error Creating User : {str(e)}", exc_info=True)
        db.rollback()
        raise








