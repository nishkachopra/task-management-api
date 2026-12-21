from fastapi import FastAPI,Depends,HTTPException,status
from sqlalchemy.orm import Session
from sqlalchemy import text
from config import get_db
from dbmodels import User,Task
from schemas import UserCreate,UserResponse,TaskCreate,TaskResponse, TaskUpdate, UserRoleUpdate, UserUpdate
from mypwd import hash_password
from fastapi.security import OAuth2PasswordRequestForm
from schemas import Token
from mypwd import verify_password, create_access_token, get_current_user, get_admin_user

app=FastAPI()
@app.get('/',tags=["home"])
def home():
    return {"message":"Task Management API is running"}

@app.post('/register',tags=["home"],response_model=UserResponse)
def register_user(user: UserCreate, db: Session=Depends(get_db)):
    existing_user=db.query(User).filter(User.username==user.username).first()
    if existing_user:
        raise HTTPException(status_code=400,detail='username already exists')
    existing_mail=db.query(User).filter(User.email==user.email).first()
    if existing_mail:
        raise HTTPException(status_code=400,detail='email already exists')
    hashed=hash_password(user.password)
    new_user=User(username=user.username,email=user.email,hashed_password=hashed,role='user')
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post('/login',tags=["User Management"],response_model=Token)
def login(user: OAuth2PasswordRequestForm=Depends(), db: Session=Depends(get_db)):
    existing_user=db.query(User).filter(User.username==user.username).first()
    if not existing_user.is_active:
        raise HTTPException(status_code=403,detail="account deactivated")
    if not existing_user:
        raise HTTPException(status_code=401,detail="invalid username or password")
    if not verify_password(user.password,existing_user.hashed_password):
        raise HTTPException(status_code=401,detail="invalid username or password")
    access_token=create_access_token(data={'sub':existing_user.username})

    return {"access_token": access_token, "token_type": "bearer"}

@app.get('/profile',tags=["User Management"],response_model=UserResponse)
def get_profile(current_user: User=Depends(get_current_user)):
    return current_user

@app.post('/tasks',tags=["Task Management"],response_model=TaskResponse)
def create_task(task: TaskCreate, db: Session=Depends(get_db),current_user: User= Depends(get_current_user)):
    new_task=Task(title=task.title,description=task.description,priority=task.priority,status=task.status,due_date=task.due_date,owner_id=current_user.id)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@app.get('/tasks',tags=["Task Management"], response_model=list[TaskResponse])
def get_my_tasks(sort_order: str=None,priority: str = None,status: str = None,db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    query = db.query(Task).filter(Task.owner_id == current_user.id)
    if status is not None:
        query = query.filter(Task.status == status)
    if priority is not None:
        query = query.filter(Task.priority == priority)
    if sort_order=='asc':
        query=query.order_by(Task.due_date.asc())
    elif sort_order=='desc':
        query=query.order_by(Task.due_date.desc())
    return query.all()

@app.get('/tasks/{task_id}',tags=["Task Management"],response_model=TaskResponse)
def get_task(task_id: int, db: Session=Depends(get_db),current_user: User=Depends(get_current_user)):
    task=db.query(Task).filter(Task.id==task_id,Task.owner_id==current_user.id).first()
    if task is None:
        raise HTTPException(status_code=404,detail="task not found")
    return task

@app.patch('/tasks/{task_id}',tags=["Task Management"],response_model=TaskResponse)
def update_task(task_id: int, task: TaskUpdate, db: Session=Depends(get_db), current_user: User=Depends(get_current_user)):
    existing_task=db.query(Task).filter(Task.id==task_id, Task.owner_id==current_user.id).first()
    if existing_task is None:
        raise HTTPException(status_code=404, detail="task not found")
    updated_data=task.model_dump(exclude_unset=True)
    for key,value in updated_data.items():
        setattr(existing_task,key,value)
    db.commit()
    db.refresh(existing_task)
    return existing_task

@app.delete('/tasks/{task_id}',tags=["Task Management"])
def delete_task(task_id: int, db: Session=Depends(get_db),current_user: User=Depends(get_current_user)):
    existing_task=db.query(Task).filter(Task.id==task_id,Task.owner_id==current_user.id).first()
    if existing_task is None:
        raise HTTPException(status_code=404,detail="task not found")
    db.delete(existing_task)
    db.commit()
    return {"message":"task deleted successfully"}

@app.get('/admin/users',tags=["Admin"],response_model=list[UserResponse])
def get_all_users(db: Session=Depends(get_db),current_user: User=Depends(get_admin_user)):
    users=db.query(User).all()
    return users

@app.get('/admin/tasks',tags=["Admin"],response_model=list[TaskResponse])
def get_all_tasks(db:Session=Depends(get_db),current_user:User=Depends(get_admin_user)):
    tasks=db.query(Task).all()
    return tasks

@app.patch('/admin/users/{user_id}/role',tags=["Admin"],response_model=UserRoleUpdate)
def update_user_role(user_id: int, role_data: UserRoleUpdate, db: Session=Depends(get_db),current_user: User=Depends(get_admin_user)):
    user=db.query(User).filter(User.id==user_id).first()
    if user is None:
        raise HTTPException(status_code=404,detail='User not found')
    user.role=role_data.role
    db.commit()
    db.refresh(user)
    return user

@app.patch('/admin/users/{user_id}/deactivate',tags=["Admin"],response_model=UserResponse)
def deactivate_user(user_id: int, db: Session=Depends(get_db), current_user: User=Depends(get_admin_user)):
    user=db.query(User).filter(User.id==user_id).first()
    if user is None:
        raise HTTPException(status_code=404,detail='User not found')
    user.is_active=False
    db.commit()
    db.refresh(user)
    return user

@app.patch('/profile',tags=["User Management"],response_model=UserResponse)
def update_profile(user_data: UserUpdate, db: Session=Depends(get_db), current_user: User=Depends(get_current_user)):
    updated_data=user_data.model_dump(exclude_unset=True)
    if "username" in updated_data:
        existing_user=db.query(User).filter(User.username==updated_data['username'],User.id!=current_user.id).first()
        if existing_user:
            raise HTTPException(status_code=400,detail='username already exists')
    if "email" in updated_data:
        existing_email=db.query(User).filter(User.email==updated_data['email'],User.id!=current_user.id).first()
        if existing_email:
            raise HTTPException(status_code=400,detail="email already exists")
    for key, value in updated_data.items():
        setattr(current_user,key,value)
    db.commit()
    db.refresh(current_user)
    return current_user