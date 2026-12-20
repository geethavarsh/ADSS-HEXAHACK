from fastapi import HTTPException
def require_admin(role):
    if role!='admin': raise HTTPException(403,'Forbidden')
