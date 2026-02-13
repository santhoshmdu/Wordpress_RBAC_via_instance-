"""
Token Service - handles activation tokens and password reset tokens
"""
import secrets
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from ..models import ActivationToken, PasswordResetToken, User
from ..core.config import settings


class TokenService:
    """Service for managing activation and password reset tokens"""
    
    @staticmethod
    def generate_activation_token(db: Session, user_id: str) -> str:
        """Generate a time-limited activation token for user invitation"""
        token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(hours=settings.ACTIVATION_TOKEN_EXPIRE_HOURS)
        
        activation_token = ActivationToken(
            token=token,
            user_id=user_id,
            expires_at=expires_at
        )
        db.add(activation_token)
        db.commit()
        
        return token
    
    @staticmethod
    def verify_activation_token(db: Session, token: str) -> Optional[str]:
        """Verify activation token and return user_id if valid"""
        activation = db.query(ActivationToken).filter(
            ActivationToken.token == token,
            ActivationToken.is_used == False,
            ActivationToken.expires_at > datetime.utcnow()
        ).first()
        
        if activation:
            # Mark token as used
            activation.is_used = True
            activation.used_at = datetime.utcnow()
            db.commit()
            return activation.user_id
        
        return None
    
    @staticmethod
    def generate_password_reset_token(db: Session, user_id: str) -> str:
        """Generate a time-limited password reset token"""
        # Invalidate any existing tokens for this user
        db.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == user_id,
            PasswordResetToken.is_used == False
        ).update({"is_used": True, "used_at": datetime.utcnow()})
        
        token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES)
        
        reset_token = PasswordResetToken(
            token=token,
            user_id=user_id,
            expires_at=expires_at
        )
        db.add(reset_token)
        db.commit()
        
        return token
    
    @staticmethod
    def verify_password_reset_token(db: Session, token: str) -> Optional[str]:
        """Verify password reset token and return user_id if valid"""
        reset = db.query(PasswordResetToken).filter(
            PasswordResetToken.token == token,
            PasswordResetToken.is_used == False,
            PasswordResetToken.expires_at > datetime.utcnow()
        ).first()
        
        if reset:
            # Mark token as used
            reset.is_used = True
            reset.used_at = datetime.utcnow()
            db.commit()
            return reset.user_id
        
        return None


token_service = TokenService()
