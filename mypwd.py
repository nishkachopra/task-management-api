from datetime import datetime,timedelta,timezone
from jose import jwt
from pwdlib import PasswordHash
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session
import dbmodels
from config import get_db
import os
from dotenv import load_dotenv

load_dotenv()

password_hash=PasswordHash.recommended()

def hash_password(password: str):
    return password_hash.hash(password)

def verify_password(plain_password: str, hashed_password: str):
    return password_hash.verify(plain_password,hashed_password)

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

oauth2_scheme=OAuth2PasswordBearer(tokenUrl='/login')

def create_access_token(data):
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    encoded_jwt=jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(token: str=Depends(oauth2_scheme),db: Session=Depends(get_db)):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username=payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401,detail="invalid token")
    except JWTError:
        raise HTTPException(status_code=401,detail="invalid token")
    user=db.query(dbmodels.User).filter(dbmodels.User.username==username).first()
    if user is None:
        raise HTTPException(status_code=401,detail="user not found")
    if not user.is_active:
        raise HTTPException(status_code=403,detail="account is deactivated")
    return user

def get_admin_user(current_user: dbmodels.User=Depends(get_current_user)):
    if current_user.role!='admin':
        raise HTTPException(status_code=403,detail='admin access required')
    return current_user