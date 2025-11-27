"""
Organization router for organization management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Dict, Any
from app.schemas.organization import (
    CreateOrganizationRequest,
    UpdateOrganizationRequest,
    DeleteOrganizationRequest,
    OrganizationResponse,
    OrganizationCreatedResponse,
    MessageResponse
)
from app.services.organization_service import OrganizationService
from app.database import get_database, DatabaseManager
from app.utils.dependencies import get_current_admin
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/org", tags=["Organization Management"])


def get_organization_service(db: DatabaseManager = Depends(get_database)) -> OrganizationService:
    """Dependency to get OrganizationService instance."""
    return OrganizationService(db)


@router.post("/create", response_model=OrganizationCreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    request: CreateOrganizationRequest,
    org_service: OrganizationService = Depends(get_organization_service)
):
    """
    Create a new organization.
    
    Creates a new organization with an admin user and a dedicated MongoDB collection.
    
    - **organization_name**: Unique organization name (alphanumeric and underscores only)
    - **email**: Admin email address
    - **password**: Admin password (minimum 6 characters)
    
    Returns:
    - **message**: Success message
    - **organization**: Organization details including ID, name, collection name, and timestamps
    """
    try:
        result = org_service.create_organization(
            organization_name=request.organization_name,
            admin_email=request.email,
            admin_password=request.password
        )
        
        return OrganizationCreatedResponse(
            message="Organization created successfully",
            organization=OrganizationResponse(**result)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating organization: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred"
        )


@router.get("/get", response_model=OrganizationResponse, status_code=status.HTTP_200_OK)
async def get_organization(
    organization_name: str = Query(..., description="Organization name to retrieve"),
    org_service: OrganizationService = Depends(get_organization_service)
):
    """
    Get organization details by name.
    
    Retrieves organization information from the master database.
    
    - **organization_name**: Name of the organization to retrieve
    
    Returns:
    - Organization details including ID, name, collection name, admin email, and timestamps
    """
    try:
        result = org_service.get_organization(organization_name)
        return OrganizationResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error fetching organization: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred"
        )


@router.put("/update", response_model=OrganizationResponse, status_code=status.HTTP_200_OK)
async def update_organization(
    request: UpdateOrganizationRequest,
    current_admin: Dict[str, Any] = Depends(get_current_admin),
    org_service: OrganizationService = Depends(get_organization_service)
):
    """
    Update organization name.
    
    Updates the organization name and migrates data to a new collection.
    Requires authentication. Only the organization's admin can update it.
    
    - **organization_name**: Current organization name
    - **new_organization_name**: New organization name (alphanumeric and underscores only)
    
    Returns:
    - Updated organization details
    
    Requires: Bearer token in Authorization header
    """
    try:
        result = org_service.update_organization(
            current_name=request.organization_name,
            new_name=request.new_organization_name,
            admin_id=current_admin["admin_id"]
        )
        
        return OrganizationResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error updating organization: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred"
        )


@router.delete("/delete", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def delete_organization(
    request: DeleteOrganizationRequest,
    current_admin: Dict[str, Any] = Depends(get_current_admin),
    org_service: OrganizationService = Depends(get_organization_service)
):
    """
    Delete an organization.
    
    Deletes the organization, its collection, and admin user.
    Requires authentication. Only the organization's admin can delete it.
    
    - **organization_name**: Name of the organization to delete
    
    Returns:
    - Success message
    
    Requires: Bearer token in Authorization header
    """
    try:
        result = org_service.delete_organization(
            organization_name=request.organization_name,
            admin_id=current_admin["admin_id"]
        )
        
        return MessageResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error deleting organization: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred"
        )
