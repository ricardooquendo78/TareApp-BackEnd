from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class HouseholdBase(BaseModel):
    name: str
    description: Optional[str] = None

class HouseholdCreate(HouseholdBase):
    pass

class HouseholdResponse(HouseholdBase):
    id: int
    invitation_code: str
    created_by: int
    created_at: datetime
    member_count: int

    class Config:
        from_attributes = True

class HouseholdUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class InvitationResponse(BaseModel):
    invitation_code: str
    invitation_url: str