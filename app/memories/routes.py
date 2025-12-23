from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from typing import List
import logging
import uuid
from app.database.connections import get_db
from app.database.models import Caretaker
from app.memories.schemas import MemoryCreate, MemoryResponse
from app.memories.utils import (
    verify_patient_access,
    validate_images_relations_names_match,
    create_memory,
    get_patient_memories
)

logger = logging.getLogger(__name__)
router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def get_current_caretaker_dep(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Dependency to get current caretaker"""
    from app.memories.utils import get_current_caretaker
    return get_current_caretaker(token, db)

@router.post("/upload", response_model=MemoryResponse, status_code=status.HTTP_201_CREATED)
async def upload_memory(
    memory_data: MemoryCreate,
    caretaker: Caretaker = Depends(get_current_caretaker_dep),
    db: Session = Depends(get_db)
):
    try:
        logger.info(f"Memory upload attempt for patient {memory_data.patient_id} by caretaker {caretaker.email}")
        
        # Verify patient access
        verify_patient_access(db, memory_data.patient_id, caretaker.id)
        
        if not memory_data.images:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one image URL is required"
            )
        
        if not memory_data.relations:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one relation is required"
            )
        
        if not memory_data.names:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one name is required"
            )
        
        # Validate that images, relations, and names arrays match in length
        # This ensures images[i] corresponds to relations[i] and names[i]
        validate_images_relations_names_match(memory_data.images, memory_data.relations, memory_data.names)
        
        # Create memory - index correspondence is maintained:
        # memory_data.images[0] -> memory_data.relations[0] -> memory_data.names[0]
        # memory_data.images[1] -> memory_data.relations[1] -> memory_data.names[1]
        # etc.
        memory = create_memory(
            db, 
            memory_data.patient_id, 
            memory_data.images, 
            memory_data.relations,
            memory_data.names
        )
        
        logger.info(f"Memory uploaded successfully for patient {memory_data.patient_id} with {len(memory_data.images)} images")
        return memory
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during memory upload: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during memory upload"
        )

@router.get("/patient/{patient_id}", response_model=List[MemoryResponse])
async def get_memories(
    patient_id: uuid.UUID,
    caretaker: Caretaker = Depends(get_current_caretaker_dep),
    db: Session = Depends(get_db)
):
    try:
        logger.info(f"Fetching memories for patient {patient_id}")
        
        # Verify patient access
        verify_patient_access(db, patient_id, caretaker.id)
        
        # Get memories
        memories = get_patient_memories(db, patient_id)
        
        return memories
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error fetching memories: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while fetching memories"
        )

