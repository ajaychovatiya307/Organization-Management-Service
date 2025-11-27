"""
Database service for managing dynamic collections and data operations.
"""
from typing import Optional, List
from pymongo.collection import Collection
from pymongo.errors import CollectionInvalid
from app.database import DatabaseManager
import logging

logger = logging.getLogger(__name__)


class DatabaseService:
    """Service for managing dynamic MongoDB collections."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def create_organization_collection(self, collection_name: str) -> bool:
        """
        Create a new collection for an organization.
        
        Args:
            collection_name: Name of the collection to create
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if collection already exists
            if self.db_manager.collection_exists(collection_name):
                logger.warning(f"Collection {collection_name} already exists")
                return False
            
            # Create the collection
            collection = self.db_manager.get_organization_collection(collection_name)
            
            # Initialize with a basic document (optional)
            collection.insert_one({
                "initialized": True,
                "description": "Organization data collection"
            })
            
            logger.info(f"Created collection: {collection_name}")
            return True
            
        except CollectionInvalid as e:
            logger.error(f"Invalid collection name {collection_name}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error creating collection {collection_name}: {e}")
            return False
    
    def delete_organization_collection(self, collection_name: str) -> bool:
        """
        Delete an organization's collection.
        
        Args:
            collection_name: Name of the collection to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.db_manager.collection_exists(collection_name):
                logger.warning(f"Collection {collection_name} does not exist")
                return False
            
            # Drop the collection
            self.db_manager.master_db.drop_collection(collection_name)
            logger.info(f"Deleted collection: {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting collection {collection_name}: {e}")
            return False
    
    def migrate_collection_data(self, old_collection_name: str, new_collection_name: str) -> bool:
        """
        Migrate data from old collection to new collection.
        
        Args:
            old_collection_name: Source collection name
            new_collection_name: Destination collection name
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if old collection exists
            if not self.db_manager.collection_exists(old_collection_name):
                logger.error(f"Source collection {old_collection_name} does not exist")
                return False
            
            # Create new collection
            if not self.create_organization_collection(new_collection_name):
                logger.error(f"Failed to create new collection {new_collection_name}")
                return False
            
            # Get collections
            old_collection = self.db_manager.get_organization_collection(old_collection_name)
            new_collection = self.db_manager.get_organization_collection(new_collection_name)
            
            # Copy all documents from old to new
            documents = list(old_collection.find())
            if documents:
                # Remove the initialization document from new collection
                new_collection.delete_many({})
                # Insert all documents from old collection
                new_collection.insert_many(documents)
                logger.info(f"Migrated {len(documents)} documents from {old_collection_name} to {new_collection_name}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error migrating data from {old_collection_name} to {new_collection_name}: {e}")
            return False
    
    def get_collection_document_count(self, collection_name: str) -> int:
        """
        Get the number of documents in a collection.
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            Number of documents in the collection
        """
        try:
            if not self.db_manager.collection_exists(collection_name):
                return 0
            
            collection = self.db_manager.get_organization_collection(collection_name)
            return collection.count_documents({})
            
        except Exception as e:
            logger.error(f"Error counting documents in {collection_name}: {e}")
            return 0
