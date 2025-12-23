from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

class MemoryCreate(BaseModel):
    patient_id: uuid.UUID
    images: List[str] = Field(..., min_items=1, description="List of image URLs/paths - each index corresponds to the relation and name at the same index")
    relations: List[str] = Field(..., min_items=1, description="List of relations (e.g., 'family', 'friend') - each index corresponds to the image and name at the same index")
    names: List[str] = Field(..., min_items=1, description="List of person names (e.g., 'John', 'Mary') - each index corresponds to the image and relation at the same index")

class MemoryResponse(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    images: List[str]  # images[i] corresponds to relations[i] and names[i]
    relations: List[str]  # relations[i] corresponds to images[i] and names[i]
    names: List[str]  # names[i] corresponds to images[i] and relations[i]
    generic_memories: Optional[List[str]] = None
    created_at: datetime

    class Config:
        from_attributes = True

