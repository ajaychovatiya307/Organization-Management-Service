"""
Pydantic schemas for authentication requests and responses.
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class LoginRequest(BaseModel):
    """Schema for admin login request."""
    email: EmailStr = Field(..., description="Admin email address")
    password: str = Field(..., min_length=6, description="Admin password")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "admin@example.com",
                "password": "securepassword123"
            }
        }


class TokenResponse(BaseModel):
    """Schema for authentication token response."""
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    organization_name: str = Field(..., description="Organization name")
    admin_email: str = Field(..., description="Admin email")
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "organization_name": "acme_corp",
                "admin_email": "admin@acme.com"
            }
        }


class TokenData(BaseModel):
    """Schema for decoded token data."""
    admin_id: str
    organization_id: str
    email: str
    exp: Optional[int] = None
