"""
Configuration settings for the RBAC backend application.
Load from environment variables with sensible defaults.
"""
import os
from typing import Optional, List


class Settings:
    """Application settings loaded from environment variables"""
    
    # Database
    # Default to Docker MySQL exposed on port 3307
    DATABASE_URL: str = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3307/rbac_db")
    
    # JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "supersecretkey")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Super Admin JWT (shorter expiration)
    SUPER_ADMIN_TOKEN_EXPIRE_MINUTES: int = 15
    
    # SMTP Email
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM_EMAIL: str = os.getenv("SMTP_FROM_EMAIL", "noreply@example.com")
    SMTP_FROM_NAME: str = "RBAC CMS Admin"
    SMTP_TLS: bool = True
    EMAIL_ENABLED: bool = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
    
    # reCAPTCHA
    RECAPTCHA_SITE_KEY: str = os.getenv("RECAPTCHA_SITE_KEY", "")
    RECAPTCHA_SECRET_KEY: str = os.getenv("RECAPTCHA_SECRET_KEY", "")
    CAPTCHA_SCORE_THRESHOLD: float = 0.5
    CAPTCHA_REQUIRED_AFTER_FAILURES: int = 2
    
    # WordPress Integration
    WORDPRESS_URL: str = os.getenv("WORDPRESS_URL", "http://localhost/wordpress")
    WORDPRESS_APP_PASSWORD: str = os.getenv("WORDPRESS_APP_PASSWORD", "")
    WORDPRESS_API_USER: str = os.getenv("WORDPRESS_API_USER", "admin")
    
    # Frontend URL (for email links)
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    
    # Security
    LOCKOUT_THRESHOLD: int = 5
    LOCKOUT_DURATION_MINUTES: int = 30
    PASSWORD_MIN_LENGTH: int = 12
    
    # Password Reset
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Account Activation
    ACTIVATION_TOKEN_EXPIRE_HOURS: int = 24

    @property
    def DB_CONNECTION_DETAILS(self):
        """Parse DATABASE_URL to get raw connection details for pymysql"""
        try:
            from sqlalchemy.engine.url import make_url
            url = make_url(self.DATABASE_URL)
            if not url.host or "sqlite" in str(url):
                 raise ValueError("Not MySQL")
            return {
                "host": url.host,
                "port": url.port or 3306,
                "user": url.username,
                "password": url.password,
                "database": url.database
            }
        except Exception:
            # Fallback for when DATABASE_URL is sqlite or invalid
            return {
                "host": "localhost",
                "port": 3306,
                "user": "root",
                "password": "",
                "database": "rbac_db"
            }


# Global settings instance
settings = Settings()

