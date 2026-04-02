"""Pydantic models for Email Triage OpenEnv"""
from pydantic import BaseModel, Field
from typing import Optional

class Observation(BaseModel):
    """Email observation for triage task"""
    email_id: str
    sender: str
    subject: str
    body: str

class Action(BaseModel):
    """Agent action for email triage"""
    action_type: str = Field(..., description="One of: ignore, reply, schedule")
    response_text: Optional[str] = Field(None, description="Optional response text for reply actions")

class Reward(BaseModel):
    """Typed reward model"""
    value: float = Field(..., ge=0.0, le=1.0, description="Reward value between 0.0 and 1.0")
    task_id: str = Field(..., description="ID of the task being evaluated")
    reasoning: str = Field(..., description="Explanation of the reward")
