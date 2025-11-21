from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

class Household(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None
    invitation_code: str = Field(unique=True, index=True)
    created_by: int = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.now)

class HouseholdInvitation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    household_id: int = Field(foreign_key="household.id")
    email: str
    token: str
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.now)