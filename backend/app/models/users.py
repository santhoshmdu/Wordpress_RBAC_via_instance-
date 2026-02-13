from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Table, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

# Association Tables
user_roles = Table(
    'user_roles', Base.metadata,
    Column('user_id', String(50), ForeignKey('users.id')),
    Column('role_id', String(50), ForeignKey('roles.id'))
)

role_privileges = Table(
    'role_privileges', Base.metadata,
    Column('role_id', String(50), ForeignKey('roles.id')),
    Column('privilege_code', String(100), ForeignKey('privileges.code'))
)

class User(Base):
    __tablename__ = "users"

    id = Column(String(50), primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)
    display_name = Column(String(100))
    hashed_password = Column(String(255))
    mfa_secret = Column(String(255), nullable=True)
    status = Column(String(20), default="ACTIVE") 
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login_at = Column(DateTime(timezone=True), nullable=True)

    roles = relationship("Role", secondary=user_roles, back_populates="users")

    @property
    def privileges(self):
        """Computed property for Pydantic serialization"""
        privs = set()
        for role in self.roles:
            for p in role.privileges:
                privs.add(p.code)
        return list(privs)

class Role(Base):
    __tablename__ = "roles"

    id = Column(String(50), primary_key=True, index=True) 
    name = Column(String(100))
    description = Column(String(255))
    is_system_role = Column(Boolean, default=False)

    users = relationship("User", secondary=user_roles, back_populates="roles")
    privileges = relationship("Privilege", secondary=role_privileges, back_populates="roles")

class Privilege(Base):
    __tablename__ = "privileges"

    code = Column(String(100), primary_key=True, index=True) 
    resource = Column(String(50)) 
    action = Column(String(50)) 
    description = Column(String(255))

    roles = relationship("Role", secondary=role_privileges, back_populates="privileges")

class SecurityPolicy(Base):
    __tablename__ = "security_policies"
    id = Column(Integer, primary_key=True, index=True)
    password_min_length = Column(Integer, default=12)
    password_complexity_regex = Column(String(255), default="^(?=.*[a-z])(?=.*[A-Z])(?=.*\\d)(?=.*[@$!%*?&])[A-Za-z\\d@$!%*?&]{8,}$")
    password_history_size = Column(Integer, default=3)
    password_expiry_days = Column(Integer, default=90)
    lockout_threshold = Column(Integer, default=5)
    lockout_duration_minutes = Column(Integer, default=30)
    mfa_required_for_admin = Column(Boolean, default=False)
    session_timeout_minutes = Column(Integer, default=60)

class IPPolicy(Base):
    __tablename__ = "ip_policies"
    id = Column(Integer, primary_key=True, index=True)
    mode = Column(String(20)) 
    cidr = Column(String(50))
    description = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)

class APIRateLimit(Base):
    __tablename__ = "api_rate_limits"
    id = Column(Integer, primary_key=True, index=True)
    scope = Column(String(50)) 
    limit = Column(Integer)
    window_seconds = Column(Integer)

class SuperAdmin(Base):
    __tablename__ = "super_admins"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(50), ForeignKey('users.id'), unique=True, nullable=False)
    granted_at = Column(DateTime(timezone=True), server_default=func.now())
    granted_by = Column(String(50), ForeignKey('users.id'), nullable=True)
    mfa_enforced = Column(Boolean, default=True)
    ip_restricted = Column(Boolean, default=True)
    allowed_ips = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    last_accessed_at = Column(DateTime(timezone=True), nullable=True)
    user = relationship("User", foreign_keys=[user_id])

class ActivationToken(Base):
    __tablename__ = "activation_tokens"
    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(255), unique=True, nullable=False, index=True)
    user_id = Column(String(50), ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_used = Column(Boolean, default=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    user = relationship("User")

class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"
    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(255), unique=True, nullable=False, index=True)
    user_id = Column(String(50), ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_used = Column(Boolean, default=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    user = relationship("User")

class FailedLoginAttempt(Base):
    __tablename__ = "failed_login_attempts"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), nullable=False, index=True)
    ip_address = Column(String(50), nullable=False, index=True)
    attempted_at = Column(DateTime(timezone=True), server_default=func.now())
    captcha_required = Column(Boolean, default=False)

class EmailLog(Base):
    __tablename__ = "email_logs"
    id = Column(Integer, primary_key=True, index=True)
    email_type = Column(String(50), nullable=False)
    recipient_email = Column(String(255), nullable=False, index=True)
    subject = Column(String(255), nullable=True)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(20), nullable=False)
    error_message = Column(String(1000), nullable=True)
