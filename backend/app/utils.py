from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status
import pyotp
import re
from .core.config import settings

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def validate_password_policy(password: str, policy):
    """
    Validates password against the provided SecurityPolicy.
    Raises HTTPException if validation fails.
    """
    if len(password) < policy.password_min_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Password must be at least {policy.password_min_length} characters long"
        )
    
    if policy.password_complexity_regex:
        if not re.match(policy.password_complexity_regex, password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must meet complexity requirements (uppercase, lowercase, number, special char)"
            )
    return True

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

# MFA Helpers
def generate_mfa_secret():
    return pyotp.random_base32()

def get_mfa_uri(secret, email):
    return pyotp.totp.TOTP(secret).provisioning_uri(name=email, issuer_name="RBAC Admin Console")

def verify_mfa_token(secret, token):
    totp = pyotp.TOTP(secret)
    return totp.verify(token)
