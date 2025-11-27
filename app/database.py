"""
Database connection and management for MongoDB.
Handles master database connection and provides access to collections.
"""
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.collection import Collection
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages MongoDB connections and database operations."""
    
    def __init__(self):
        self.client: MongoClient = None
        self.master_db: Database = None
        
    def connect(self):
        """Establish connection to MongoDB."""
        try:
            self.client = MongoClient(settings.MONGODB_URL)
            self.master_db = self.client[settings.MASTER_DB_NAME]
            
            # Test connection
            self.client.admin.command('ping')
            logger.info(f"Connected to MongoDB at {settings.MONGODB_URL}")
            
            # Create indexes for better performance
            self._create_indexes()
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    
    def _create_indexes(self):
        """Create database indexes for optimized queries."""
        try:
            # Unique index on organization_name
            self.master_db.organizations.create_index("organization_name", unique=True)
            
            # Unique index on admin email
            self.master_db.admins.create_index("email", unique=True)
            
            # Index on organization_id for faster lookups
            self.master_db.admins.create_index("organization_id")
            
            logger.info("Database indexes created successfully")
        except Exception as e:
            logger.warning(f"Error creating indexes: {e}")
    
    def disconnect(self):
        """Close MongoDB connection."""
        if self.client:
            self.client.close()
            logger.info("Disconnected from MongoDB")
    
    def get_organizations_collection(self) -> Collection:
        """Get the organizations collection from master database."""
        return self.master_db.organizations
    
    def get_admins_collection(self) -> Collection:
        """Get the admins collection from master database."""
        return self.master_db.admins
    
    def get_organization_collection(self, collection_name: str) -> Collection:
        """Get a specific organization's collection."""
        return self.master_db[collection_name]
    
    def collection_exists(self, collection_name: str) -> bool:
        """Check if a collection exists in the database."""
        return collection_name in self.master_db.list_collection_names()


# Global database manager instance
db_manager = DatabaseManager()


def get_database() -> DatabaseManager:
    """Dependency function to get database manager instance."""
    return db_manager
