"""
Pydantic schemas for organization requests and responses.
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
import re


class CreateOrganizationRequest(BaseModel):
    """Schema for creating a new organization."""
    organization_name: str = Field(..., min_length=3, max_length=50, description="Organization name")
    email: EmailStr = Field(..., description="Admin email address")
    password: str = Field(..., min_length=6, description="Admin password")
    
    @validator('organization_name')
    def validate_organization_name(cls, v):
        """Validate organization name format (alphanumeric and underscores only)."""
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError('Organization name must contain only alphanumeric characters and underscores')
        return v.lower()  # Convert to lowercase for consistency
    
    class Config:
        json_schema_extra = {
            "example": {
                "organization_name": "acme_corp",
                "email": "admin@acme.com",
                "password": "securepassword123"
            }
        }


class UpdateOrganizationRequest(BaseModel):
    """Schema for updating an organization."""
    organization_name: str = Field(..., description="Current organization name")
    new_organization_name: str = Field(..., min_length=3, max_length=50, description="New organization name")
    
    @validator('new_organization_name')
    def validate_new_organization_name(cls, v):
        """Validate new organization name format."""
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError('Organization name must contain only alphanumeric characters and underscores')
        return v.lower()
    
    class Config:
        json_schema_extra = {
            "example": {
                "organization_name": "acme_corp",
                "new_organization_name": "acme_corporation"
            }
        }


class DeleteOrganizationRequest(BaseModel):
    """Schema for deleting an organization."""
    organization_name: str = Field(..., description="Organization name to delete")
    
    class Config:
        json_schema_extra = {
            "example": {
                "organization_name": "acme_corp"
            }
        }


class OrganizationResponse(BaseModel):
    """Schema for organization response."""
    organization_id: str = Field(..., description="Organization ID")
    organization_name: str = Field(..., description="Organization name")
    collection_name: str = Field(..., description="MongoDB collection name")
    admin_email: str = Field(..., description="Admin email")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "organization_id": "507f1f77bcf86cd799439011",
                "organization_name": "acme_corp",
                "collection_name": "org_acme_corp",
                "admin_email": "admin@acme.com",
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        }


class OrganizationCreatedResponse(BaseModel):
    """Schema for successful organization creation."""
    message: str = Field(..., description="Success message")
    organization: OrganizationResponse
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Organization created successfully",
                "organization": {
                    "organization_id": "507f1f77bcf86cd799439011",
                    "organization_name": "acme_corp",
                    "collection_name": "org_acme_corp",
                    "admin_email": "admin@acme.com",
                    "created_at": "2024-01-01T00:00:00",
                    "updated_at": None
                }
            }
        }


class MessageResponse(BaseModel):
    """Generic message response schema."""
    message: str = Field(..., description="Response message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Operation completed successfully"
            }
        }
