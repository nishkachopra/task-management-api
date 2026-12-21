from sqlalchemy import Column,Integer,String,Boolean,ForeignKey,DateTime
from config import Base
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True,index=True)
    username=Column(String,unique=True,index=True)
    email=Column(String,unique=True,index=True)
    hashed_password=Column(String)
    role=Column(String,default='user')
    is_active=Column(Boolean,default=True)
    tasks=relationship('Task',back_populates='owner')

class Task(Base):
    __tablename__="tasks"
    id=Column(Integer,primary_key=True,index=True)
    title=Column(String,nullable=False)
    description=Column(String)
    priority=Column(String,default='medium')
    status=Column(String,default='pending')
    due_date=Column(DateTime,nullable=True)
    owner_id=Column(Integer,ForeignKey('users.id'))
    owner=relationship('User',back_populates='tasks')