import os, time, bcrypt, jwt
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer
from pydantic import BaseModel, Field
from roles import require_admin
app=FastAPI(); bearer=HTTPBearer(auto_error=False)
class Login(BaseModel):
    username: str=Field(min_length=1,max_length=32)
    password: str=Field(min_length=1,max_length=72)
def secret(): return os.environ['JWT_SECRET']
@app.post('/login')
def login(body:Login):
    role=body.username
    if role not in ('admin','operator') or len(body.password.encode())>72: raise HTTPException(401,'Invalid credentials')
    hashed=os.environ.get(role.upper()+'_HASH','')
    if not hashed or not bcrypt.checkpw(body.password.encode(),hashed.encode()): raise HTTPException(401,'Invalid credentials')
    return {'token':jwt.encode({'sub':role,'role':role,'exp':int(time.time())+900},secret(),algorithm='HS256')}
def identity(credentials=Depends(bearer)):
    if not credentials: raise HTTPException(401,'Authentication required')
    try: return jwt.decode(credentials.credentials,secret(),algorithms=['HS256'],options={'require':['exp','sub','role']})
    except jwt.InvalidTokenError: raise HTTPException(401,'Invalid token')
@app.get('/admin')
def admin(user=Depends(identity)):
    require_admin(user['role']); return {'status':'authorized'}
@app.get('/session')
def session(user=Depends(identity)):
    return {'role':user['role']}
