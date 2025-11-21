from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class UserStats(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    total_tasks: int = Field(default=0)
    completed_tasks: int = Field(default=0)
    pending_tasks: int = Field(default=0)
    overdue_tasks: int = Field(default=0)
    completion_rate: float = Field(default=0.0)
    last_updated: datetime = Field(default_factory=datetime.now)

class HouseholdStats(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    household_id: int = Field(foreign_key="household.id")
    total_tasks: int = Field(default=0)
    completed_tasks: int = Field(default=0)
    pending_tasks: int = Field(default=0)
    overdue_tasks: int = Field(default=0)
    total_members: int = Field(default=0)
    last_updated: datetime = Field(default_factory=datetime.now)