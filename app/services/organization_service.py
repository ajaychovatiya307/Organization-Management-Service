"""
Organization service for managing organization CRUD operations.
"""
from typing import Optional, Dict, Any
from datetime import datetime
from fastapi import HTTPException, status
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from app.database import DatabaseManager
from app.models.organization import Organization
from app.models.admin import Admin
from app.services.database_service import DatabaseService
import logging

logger = logging.getLogger(__name__)


class OrganizationService:
    """Service for organization management operations."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.db_service = DatabaseService(db_manager)
    
    def create_organization(
        self,
        organization_name: str,
        admin_email: str,
        admin_password: str
    ) -> Dict[str, Any]:
        """
        Create a new organization with admin user.
        
        Args:
            organization_name: Name of the organization
            admin_email: Admin email address
            admin_password: Admin password
            
        Returns:
            Dictionary containing organization details
            
        Raises:
            HTTPException: If organization already exists or creation fails
        """
        try:
            organizations_collection = self.db_manager.get_organizations_collection()
            admins_collection = self.db_manager.get_admins_collection()
            
            # Check if organization already exists
            existing_org = organizations_collection.find_one({"organization_name": organization_name})
            if existing_org:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Organization '{organization_name}' already exists"
                )
            
            # Check if admin email already exists
            existing_admin = admins_collection.find_one({"email": admin_email})
            if existing_admin:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Admin with email '{admin_email}' already exists"
                )
            
            # Generate collection name
            collection_name = Organization.generate_collection_name(organization_name)
            
            # Create organization document (without admin_id first)
            org = Organization(
                organization_name=organization_name,
                collection_name=collection_name,
                admin_id=ObjectId()  # Temporary, will update after admin creation
            )
            
            # Insert organization
            org_result = organizations_collection.insert_one(org.to_dict())
            org._id = org_result.inserted_id
            
            # Create admin user
            admin = Admin.create_with_password(
                email=admin_email,
                plain_password=admin_password,
                organization_id=org._id
            )
            
            # Insert admin
            admin_result = admins_collection.insert_one(admin.to_dict())
            admin._id = admin_result.inserted_id
            
            # Update organization with correct admin_id
            organizations_collection.update_one(
                {"_id": org._id},
                {"$set": {"admin_id": admin._id}}
            )
            org.admin_id = admin._id
            
            # Create dynamic collection for organization
            if not self.db_service.create_organization_collection(collection_name):
                # Rollback: delete organization and admin
                organizations_collection.delete_one({"_id": org._id})
                admins_collection.delete_one({"_id": admin._id})
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to create organization collection"
                )
            
            logger.info(f"Created organization: {organization_name}")
            
            return {
                "organization_id": str(org._id),
                "organization_name": org.organization_name,
                "collection_name": org.collection_name,
                "admin_email": admin.email,
                "created_at": org.created_at,
                "updated_at": org.updated_at
            }
            
        except HTTPException:
            raise
        except DuplicateKeyError as e:
            logger.error(f"Duplicate key error creating organization: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Organization or admin email already exists"
            )
        except Exception as e:
            logger.error(f"Error creating organization {organization_name}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while creating the organization"
            )
    
    def get_organization(self, organization_name: str) -> Dict[str, Any]:
        """
        Get organization details by name.
        
        Args:
            organization_name: Name of the organization
            
        Returns:
            Dictionary containing organization details
            
        Raises:
            HTTPException: If organization not found
        """
        try:
            organizations_collection = self.db_manager.get_organizations_collection()
            admins_collection = self.db_manager.get_admins_collection()
            
            # Find organization
            org_doc = organizations_collection.find_one({"organization_name": organization_name})
            if not org_doc:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Organization '{organization_name}' not found"
                )
            
            # Get admin details
            admin_doc = admins_collection.find_one({"_id": org_doc["admin_id"]})
            admin_email = admin_doc["email"] if admin_doc else "N/A"
            
            return {
                "organization_id": str(org_doc["_id"]),
                "organization_name": org_doc["organization_name"],
                "collection_name": org_doc["collection_name"],
                "admin_email": admin_email,
                "created_at": org_doc["created_at"],
                "updated_at": org_doc.get("updated_at")
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error fetching organization {organization_name}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while fetching the organization"
            )
    
    def update_organization(
        self,
        current_name: str,
        new_name: str,
        admin_id: str
    ) -> Dict[str, Any]:
        """
        Update organization name and migrate data.
        
        Args:
            current_name: Current organization name
            new_name: New organization name
            admin_id: ID of the admin requesting the update
            
        Returns:
            Dictionary containing updated organization details
            
        Raises:
            HTTPException: If update fails or unauthorized
        """
        try:
            organizations_collection = self.db_manager.get_organizations_collection()
            
            # Find current organization
            org_doc = organizations_collection.find_one({"organization_name": current_name})
            if not org_doc:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Organization '{current_name}' not found"
                )
            
            # Verify admin owns this organization
            if str(org_doc["admin_id"]) != admin_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to update this organization"
                )
            
            # Check if new name already exists
            existing_org = organizations_collection.find_one({"organization_name": new_name})
            if existing_org and str(existing_org["_id"]) != str(org_doc["_id"]):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Organization '{new_name}' already exists"
                )
            
            # If names are the same, no update needed
            if current_name == new_name:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="New organization name is the same as current name"
                )
            
            # Generate new collection name
            old_collection_name = org_doc["collection_name"]
            new_collection_name = Organization.generate_collection_name(new_name)
            
            # Migrate data to new collection
            if not self.db_service.migrate_collection_data(old_collection_name, new_collection_name):
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to migrate organization data"
                )
            
            # Update organization document
            update_result = organizations_collection.update_one(
                {"_id": org_doc["_id"]},
                {
                    "$set": {
                        "organization_name": new_name,
                        "collection_name": new_collection_name,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            if update_result.modified_count == 0:
                # Rollback: delete new collection
                self.db_service.delete_organization_collection(new_collection_name)
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to update organization"
                )
            
            # Delete old collection
            self.db_service.delete_organization_collection(old_collection_name)
            
            # Get admin email
            admins_collection = self.db_manager.get_admins_collection()
            admin_doc = admins_collection.find_one({"_id": org_doc["admin_id"]})
            admin_email = admin_doc["email"] if admin_doc else "N/A"
            
            logger.info(f"Updated organization from {current_name} to {new_name}")
            
            return {
                "organization_id": str(org_doc["_id"]),
                "organization_name": new_name,
                "collection_name": new_collection_name,
                "admin_email": admin_email,
                "created_at": org_doc["created_at"],
                "updated_at": datetime.utcnow()
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error updating organization {current_name}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while updating the organization"
            )
    
    def delete_organization(self, organization_name: str, admin_id: str) -> Dict[str, str]:
        """
        Delete an organization and all associated data.
        
        Args:
            organization_name: Name of the organization to delete
            admin_id: ID of the admin requesting deletion
            
        Returns:
            Success message dictionary
            
        Raises:
            HTTPException: If deletion fails or unauthorized
        """
        try:
            organizations_collection = self.db_manager.get_organizations_collection()
            admins_collection = self.db_manager.get_admins_collection()
            
            # Find organization
            org_doc = organizations_collection.find_one({"organization_name": organization_name})
            if not org_doc:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Organization '{organization_name}' not found"
                )
            
            # Verify admin owns this organization
            if str(org_doc["admin_id"]) != admin_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to delete this organization"
                )
            
            # Delete organization collection
            collection_name = org_doc["collection_name"]
            if not self.db_service.delete_organization_collection(collection_name):
                logger.warning(f"Collection {collection_name} could not be deleted or doesn't exist")
            
            # Delete admin user
            admins_collection.delete_one({"_id": org_doc["admin_id"]})
            
            # Delete organization
            organizations_collection.delete_one({"_id": org_doc["_id"]})
            
            logger.info(f"Deleted organization: {organization_name}")
            
            return {"message": f"Organization '{organization_name}' deleted successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error deleting organization {organization_name}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while deleting the organization"
            )
