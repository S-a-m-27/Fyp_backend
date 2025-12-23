from jose import JWTError,jwt
from datetime import datetime,timedelta
from app.config.Settings import get_settings

settings = get_settings()

def create_Acess_token(data: dict) -> str:
    to_encode =data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp" : expire })
    encoded_jwt =jwt.encode(to_encode ,settings.JWT_SECRET_KEY,algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt

def decode_token(token:str) -> str:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY,algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        raise ValueError("Invalid Token")


