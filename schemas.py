from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, Literal

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str
    is_active: bool
    class Config:
        from_attributes=True

class TaskCreate(BaseModel):
    title: str
    description: Optional[str]=None
    priority: Literal['low','medium','high']='medium'
    status: Literal['pending','in progress','completed']='pending'
    due_date:Optional[datetime]=None

class TaskUpdate(BaseModel):
    title: Optional[str]=None
    description: Optional[str]=None
    priority: Optional[Literal['low','medium','high']]=None
    status: Optional[Literal['pending','in progress','completed']]=None
    due_date:Optional[datetime]=None

class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: str
    status: str
    due_date: Optional[datetime]
    owner_id: int
    class Config:
        from_attributes=True

class Token(BaseModel):
    access_token: str
    token_type: str

class UserRoleUpdate(BaseModel):
    role: Literal['user','admin']

class UserUpdate(BaseModel):
    username: Optional[str]=None
    email: Optional[EmailStr]=None