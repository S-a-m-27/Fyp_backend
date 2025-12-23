import logging
import uuid
from sqlalchemy.orm import Session
from app.database.models import Memory, Patient, Caretaker
from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.auth.jwt_handler import decode_token

logger = logging.getLogger(__name__)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def get_current_caretaker(token: str, db: Session):
    """Verify JWT token and return caretaker user"""
    try:
        payload = decode_token(token)
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        caretaker = db.query(Caretaker).filter(Caretaker.email == email).first()
        if not caretaker:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Caretaker not found"
            )
        return caretaker
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

def verify_patient_access(db: Session, patient_id: uuid.UUID, caretaker_id: uuid.UUID):
    """Verify that the patient belongs to the caretaker"""
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.caretaker_id == caretaker_id
    ).first()
    
    if not patient:
        logger.warning(f"Patient {patient_id} not found or access denied for caretaker {caretaker_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found or you don't have access to this patient"
        )
    return patient

def validate_images_relations_names_match(images: list[str], relations: list[str], names: list[str]):
    """Validate that number of images, relations, and names match"""
    if len(images) != len(relations) or len(images) != len(names):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Number of images ({len(images)}), relations ({len(relations)}), and names ({len(names)}) must all match"
        )

def create_memory(db: Session, patient_id: uuid.UUID, images: list[str], relations: list[str], names: list[str]):
    """Create a new memory record
    
    Note: images[i] corresponds to relations[i] and names[i] - index correspondence is maintained
    """
    try:
        logger.info(f"Creating memory for patient {patient_id} with {len(images)} images, {len(relations)} relations, and {len(names)} names")
        
        # Ensure arrays match in length (should already be validated, but double-check)
        if len(images) != len(relations) or len(images) != len(names):
            raise ValueError(f"Images array length ({len(images)}) must match relations array length ({len(relations)}) and names array length ({len(names)})")
        
        db_memory = Memory(
            patient_id=patient_id,
            images=images,  # images[0] -> relations[0] -> names[0], etc.
            relations=relations,
            names=names,
            generic_memories=None  # Will be populated by another API later
        )
        
        db.add(db_memory)
        db.commit()
        db.refresh(db_memory)
        logger.info(f"Memory created successfully with id {db_memory.id}")
        return db_memory
    except Exception as e:
        logger.error(f"Error creating memory: {str(e)}", exc_info=True)
        db.rollback()
        raise

def get_patient_memories(db: Session, patient_id: uuid.UUID):
    """Get all memories for a patient"""
    memories = db.query(Memory).filter(Memory.patient_id == patient_id).all()
    return memories

