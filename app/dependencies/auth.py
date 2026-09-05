from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.core.security import decode_access_token
bearer_scheme = HTTPBearer(auto_error=True)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> dict:
    try: payload = decode_access_token(credentials.credentials)
    except ValueError as exc: raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc), headers={'WWW-Authenticate':'Bearer'}) from exc
    if not payload.get('sub') or not payload.get('role'): raise HTTPException(status_code=401, detail='Invalid authentication token')
    return {'id': payload['sub'], 'role': payload['role']}

def require_role(*roles: str):
    def dep(user=Depends(get_current_user)):
        if user['role'] not in roles: raise HTTPException(status_code=403, detail='Insufficient permissions')
        return user
    return dep
