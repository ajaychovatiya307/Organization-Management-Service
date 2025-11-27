"""
Organization document model for MongoDB.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from bson import ObjectId


class Organization:
    """Organization document model for master database."""
    
    def __init__(
        self,
        organization_name: str,
        collection_name: str,
        admin_id: ObjectId,
        _id: Optional[ObjectId] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self._id = _id or ObjectId()
        self.organization_name = organization_name
        self.collection_name = collection_name
        self.admin_id = admin_id
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert organization to dictionary for MongoDB insertion."""
        return {
            "_id": self._id,
            "organization_name": self.organization_name,
            "collection_name": self.collection_name,
            "admin_id": self.admin_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Organization':
        """Create Organization instance from MongoDB document."""
        return cls(
            _id=data.get("_id"),
            organization_name=data["organization_name"],
            collection_name=data["collection_name"],
            admin_id=data["admin_id"],
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )
    
    @staticmethod
    def generate_collection_name(organization_name: str) -> str:
        """Generate collection name from organization name."""
        return f"org_{organization_name}"
    
    def update_timestamp(self):
        """Update the updated_at timestamp."""
        self.updated_at = datetime.utcnow()
