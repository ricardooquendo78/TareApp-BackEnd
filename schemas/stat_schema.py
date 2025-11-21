from pydantic import BaseModel
from datetime import datetime

class UserStatsResponse(BaseModel):
    user_id: int
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    overdue_tasks: int
    completion_rate: float
    last_updated: datetime

    class Config:
        from_attributes = True

class HouseholdStatsResponse(BaseModel):
    household_id: int
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    overdue_tasks: int
    total_members: int
    last_updated: datetime

    class Config:
        from_attributes = True