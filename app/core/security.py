from datetime import datetime, timedelta, timezone
import base64, hashlib, hmac, json
from app.core.config import JWT_ACCESS_TOKEN_EXPIRE_SECONDS, JWT_ALGORITHM, JWT_SECRET_KEY
try:
    import bcrypt
except ImportError:
    bcrypt=None
try:
    from jose import JWTError, jwt
except ImportError:
    jwt=None

def hash_password(password:str)->str:
    raw=password.encode();
    if len(raw)>72:raise ValueError('Password cannot be longer than 72 bytes')
    if bcrypt:return bcrypt.hashpw(raw,bcrypt.gensalt()).decode()
    return 'sha256$'+hashlib.sha256(raw).hexdigest()
def verify_password(password:str,hashed:str)->bool:
    try:
        if bcrypt:return len(password.encode())<=72 and bcrypt.checkpw(password.encode(),hashed.encode())
        return hmac.compare_digest(hashed,'sha256$'+hashlib.sha256(password.encode()).hexdigest())
    except Exception:return False
def create_access_token(user_id:str,role:str)->str:
    now=datetime.now(timezone.utc); payload={'sub':user_id,'role':role,'iat':int(now.timestamp()),'exp':int((now+timedelta(seconds=JWT_ACCESS_TOKEN_EXPIRE_SECONDS)).timestamp())}
    if jwt:return jwt.encode(payload,JWT_SECRET_KEY,algorithm=JWT_ALGORITHM)
    enc=lambda x:base64.urlsafe_b64encode(json.dumps(x,separators=(',',':')).encode()).rstrip(b'=').decode()
    a,b=enc({'alg':'HS256','typ':'JWT'}),enc(payload); sig=base64.urlsafe_b64encode(hmac.new(JWT_SECRET_KEY.encode(),f'{a}.{b}'.encode(),hashlib.sha256).digest()).rstrip(b'=').decode(); return f'{a}.{b}.{sig}'
def decode_access_token(token:str)->dict:
    if jwt:
        try:return jwt.decode(token,JWT_SECRET_KEY,algorithms=[JWT_ALGORITHM])
        except Exception as e:raise ValueError('Invalid or expired token') from e
    try:
        a,b,s=token.split('.'); expected=base64.urlsafe_b64encode(hmac.new(JWT_SECRET_KEY.encode(),f'{a}.{b}'.encode(),hashlib.sha256).digest()).rstrip(b'=').decode()
        if not hmac.compare_digest(s,expected):raise ValueError
        p=json.loads(base64.urlsafe_b64decode(b+'='*((4-len(b)%4)%4))); 
        if p['exp']<datetime.now(timezone.utc).timestamp():raise ValueError
        return p
    except Exception as e:raise ValueError('Invalid or expired token') from e
