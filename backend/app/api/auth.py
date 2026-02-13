from fastapi import APIRouter, Depends, HTTPException, status, Header, Request
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional, List
from jose import JWTError, jwt
from .. import database, schemas, models, utils, crud
from ..services.token_service import token_service
from ..services.audit_service import audit_service
from ..core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")


def get_user_privileges(user: models.User) -> List[str]:
    """Get all privilege codes for a user from their roles"""
    privileges = set()
    for role in user.roles:
        for privilege in role.privileges:
            privileges.add(privilege.code)
    return list(privileges)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(database.get_db)):
    """Get current authenticated user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = crud.get_user_by_email(db, email=email)
    if user is None:
        raise credentials_exception
    if user.status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account is {user.status.lower()}"
        )
    return user


@router.post("/token", response_model=schemas.Token)
def login_for_access_token(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(), 
    mfa_code: Optional[str] = Header(None, alias="X-MFA-Code"),
    db: Session = Depends(database.get_db)
):
    """Login with email and password, returns JWT token"""
    ip_address = request.client.host if request.client else None
    
    user = crud.get_user_by_email(db, form_data.username)
    if not user or not utils.verify_password(form_data.password, user.hashed_password):
        audit_service.log_login_failed(db, form_data.username, ip_address, "Invalid credentials")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check user status
    if user.status == "LOCKED":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is locked")
    if user.status == "DISABLED":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled")
    if user.status == "INVITED":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Please activate your account first")
    
    # MFA Check
    if user.mfa_secret:
        if not mfa_code:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="MFA code required",
                headers={"WWW-Authenticate": "Bearer", "X-MFA-Required": "true"},
            )
        if not utils.verify_mfa_token(user.mfa_secret, mfa_code):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid MFA code",
                headers={"WWW-Authenticate": "Bearer"},
            )

    # Get user privileges
    privileges = get_user_privileges(user)
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = utils.create_access_token(
        data={"sub": user.email, "user_id": user.id, "privileges": privileges}, 
        expires_delta=access_token_expires
    )
    
    # Update last login
    user.last_login_at = datetime.utcnow()
    db.commit()
    
    # Log successful login
    audit_service.log_login_success(db, user.id, ip_address)
    
    # Create user response with privileges
    user_response = schemas.User(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
        status=user.status,
        created_at=user.created_at,
        updated_at=user.updated_at,
        last_login_at=user.last_login_at,
        mfa_enabled=bool(user.mfa_secret),
        roles=user.roles,
        privileges=privileges
    )
    
    return {"access_token": access_token, "token_type": "bearer", "user": user_response}


@router.post("/register", response_model=schemas.User)
def register(user: schemas.UserRegister, db: Session = Depends(database.get_db)):
    """Register a new user (self-registration with PENDING status)"""
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = utils.get_password_hash(user.password)
    new_user = models.User(
        id=f"u-{utils.generate_mfa_secret()[:8]}",
        email=user.email,
        display_name=user.display_name,
        hashed_password=hashed_password,
        status="PENDING"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/forgot-password", response_model=schemas.ForgotPasswordResponse)
def forgot_password(
    request: schemas.ForgotPasswordRequest,
    db: Session = Depends(database.get_db)
):
    """Request password reset - sends email with reset link"""
    user = crud.get_user_by_email(db, request.email)
    
    # Always return success to prevent email enumeration
    if not user:
        return {"message": "If an account exists, a reset link has been sent", "email_sent": True}
    
    # Generate reset token
    token = token_service.generate_password_reset_token(db, user.id)
    
    # LOCAL TESTING: Print token to console (remove in production)
    print(f"\n{'='*50}")
    print(f"PASSWORD RESET TOKEN for {user.email}")
    print(f"Token: {token}")
    print(f"URL: http://localhost:5173/reset-password?token={token}")
    print(f"{'='*50}\n")
    
    # TODO: Send email with reset link in production
    # email_service.send_password_reset(user.email, user.display_name, token)
    
    audit_service.log_password_reset_requested(db, user.id)
    
    return {"message": "If an account exists, a reset link has been sent", "email_sent": True}


@router.post("/reset-password", response_model=schemas.ResetPasswordResponse)
def reset_password(
    request: schemas.ResetPasswordRequest,
    db: Session = Depends(database.get_db)
):
    """Reset password using token from email"""
    user_id = token_service.verify_password_reset_token(db, request.token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update password
    user.hashed_password = utils.get_password_hash(request.new_password)
    db.commit()
    
    audit_service.log_password_changed(db, user.id)
    
    return {"message": "Password has been reset successfully", "success": True}


@router.post("/activate", response_model=schemas.ActivationResponse)
def activate_account(
    request: schemas.ActivationRequest,
    db: Session = Depends(database.get_db)
):
    """Activate account using invitation token"""
    user_id = token_service.verify_activation_token(db, request.token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired activation token"
        )
    
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Set password and activate
    user.hashed_password = utils.get_password_hash(request.password)
    user.status = "ACTIVE"
    db.commit()
    
    return {"message": "Account activated successfully", "success": True, "user_id": user_id}


# WordPress Integration Endpoints
@router.post("/wp-validate", response_model=schemas.WPValidationResponse)
def wp_validate_credentials(
    request: schemas.WPValidationRequest,
    api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: Session = Depends(database.get_db)
):
    """Validate credentials for WordPress plugin"""
    user = crud.get_user_by_email(db, request.email)
    
    if not user or not utils.verify_password(request.password, user.hashed_password):
        return {"valid": False, "message": "Invalid credentials"}
    
    if user.status != "ACTIVE":
        return {"valid": False, "message": f"Account is {user.status.lower()}"}
    
    privileges = get_user_privileges(user)
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = utils.create_access_token(
        data={"sub": user.email, "user_id": user.id, "privileges": privileges}, 
        expires_delta=access_token_expires
    )
    
    return {
        "valid": True,
        "token": access_token,
        "user_data": {
            "email": user.email,
            "display_name": user.display_name,
            "user_id": user.id,
            "privileges": privileges
        }
    }


@router.post("/check-privilege", response_model=schemas.WPPrivilegeCheckResponse)
def check_privilege(
    request: schemas.WPPrivilegeCheckRequest,
    current_user: models.User = Depends(get_current_user)
):
    """Check if current user has a specific privilege"""
    privileges = get_user_privileges(current_user)
    has_privilege = request.privilege in privileges
    
    return {"has_privilege": has_privilege, "privilege": request.privilege}


@router.post("/validate-token")
def validate_token(
    current_user: models.User = Depends(get_current_user)
):
    """Validate JWT token and return user info"""
    privileges = get_user_privileges(current_user)
    
    return {
        "valid": True,
        "user_id": current_user.id,
        "email": current_user.email,
        "privileges": privileges
    }


@router.get("/wp-session-token")
def get_wp_session_token(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(database.get_db)
):
    """
    Generate a short-lived session token for WordPress SSO.
    This token is used to authenticate the user in WordPress
    and map their RBAC privileges to WP capabilities.
    """
    privileges = get_user_privileges(current_user)
    
    # Create a short-lived token (60 seconds) for WordPress SSO
    wp_token_data = {
        "sub": current_user.email,
        "user_id": current_user.id,
        "display_name": current_user.display_name,
        "privileges": privileges,
        "purpose": "wp_sso",
        "exp": datetime.utcnow() + timedelta(seconds=60)
    }
    
    wp_session_token = jwt.encode(wp_token_data, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    # Log SSO request
    audit_service.log_event(
        db=db,
        event_type="WP_SSO_REQUESTED",
        actor_user_id=current_user.id,
        resource_type="WORDPRESS",
        metadata={"privileges_count": len(privileges)}
    )
    
    return {
        "token": wp_session_token,
        "expires_in": 60,
        "redirect_url": f"/wp-admin/?rbac_sso={wp_session_token}"
    }


@router.post("/wp-sso-validate")
def validate_wp_sso_token(
    request: dict,
    db: Session = Depends(database.get_db)
):
    """
    Validate WP SSO token and return user info for WordPress.
    Called by WordPress plugin to validate the SSO token.
    Accepts both regular auth tokens and special WP SSO tokens.
    """
    token = request.get("token", "")
    
    if not token:
        raise HTTPException(status_code=400, detail="Token is required")
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        
        # Get user from database to ensure they still exist and are active
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=400, detail="Invalid token: no email")
        
        user = crud.get_user_by_email(db, email)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        if user.status != "ACTIVE":
            raise HTTPException(status_code=403, detail=f"Account is {user.status.lower()}")
        
        # Get current privileges (may have changed since token was issued)
        privileges = get_user_privileges(user)
        
        return {
            "valid": True,
            "user": {
                "id": user.id,
                "email": user.email,
                "display_name": user.display_name,
                "privileges": privileges
            }
        }
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired SSO token")


# MFA Endpoints
@router.post("/mfa/setup", response_model=schemas.MFASetupResponse)
def setup_mfa(
    current_user: models.User = Depends(get_current_user), 
    db: Session = Depends(database.get_db)
):
    """Set up MFA for current user"""
    secret = utils.generate_mfa_secret()
    current_user.mfa_secret = secret
    db.commit()
    uri = utils.get_mfa_uri(secret, current_user.email)
    return {"secret": secret, "otpauth_url": uri}


@router.post("/mfa/verify", response_model=schemas.MFAVerifyResponse)
def verify_mfa(
    request: schemas.MFAVerifyRequest,
    current_user: models.User = Depends(get_current_user), 
    db: Session = Depends(database.get_db)
):
    """Verify MFA code"""
    if not current_user.mfa_secret:
        raise HTTPException(status_code=400, detail="MFA not set up")
    if utils.verify_mfa_token(current_user.mfa_secret, request.code):
        return {"verified": True, "message": "MFA verified successfully"}
    raise HTTPException(status_code=400, detail="Invalid MFA code")


@router.post("/mfa/disable")
def disable_mfa(
    request: schemas.MFAVerifyRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(database.get_db)
):
    """Disable MFA (requires current MFA code)"""
    if not current_user.mfa_secret:
        raise HTTPException(status_code=400, detail="MFA not enabled")
    if not utils.verify_mfa_token(current_user.mfa_secret, request.code):
        raise HTTPException(status_code=400, detail="Invalid MFA code")
    
    current_user.mfa_secret = None
    db.commit()
    return {"message": "MFA disabled successfully"}


@router.get("/me", response_model=schemas.User)
def get_current_user_info(current_user: models.User = Depends(get_current_user)):
    """Get current user information with privileges"""
    privileges = get_user_privileges(current_user)
    
    return schemas.User(
        id=current_user.id,
        email=current_user.email,
        display_name=current_user.display_name,
        status=current_user.status,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
        last_login_at=current_user.last_login_at,
        mfa_enabled=bool(current_user.mfa_secret),
        roles=current_user.roles,
        privileges=privileges
    )


get_current_active_user = get_current_user
