"""
MongoDB Persistent Memory and Data Layer for KrishiMitra AI.
Provides asynchronous connection pooling, collection indexing, user isolation,
and persistence for users, user_locations, conversations, messages, and user_memories.
"""

import logging
import asyncio
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
import motor.motor_asyncio
from pymongo import ASCENDING, DESCENDING, IndexModel
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError

from backend.app.core.config import settings

logger = logging.getLogger(__name__)


class MongoDB:
    client: Optional[motor.motor_asyncio.AsyncIOMotorClient] = None
    db: Optional[motor.motor_asyncio.AsyncIOMotorDatabase] = None
    is_connected: bool = False

    async def connect(self):
        """Initializes connection pool to MongoDB and ensures collection indexes."""
        if self.is_connected and self.client is not None:
            return

        try:
            logger.info(f"Connecting to MongoDB at {settings.MONGODB_URI} (db: {settings.MONGODB_DATABASE})...")
            self.client = motor.motor_asyncio.AsyncIOMotorClient(
                settings.MONGODB_URI,
                maxPoolSize=50,
                minPoolSize=5,
                serverSelectionTimeoutMS=4000,
                connectTimeoutMS=4000,
                socketTimeoutMS=10000,
                waitQueueTimeoutMS=5000,
            )
            self.db = self.client[settings.MONGODB_DATABASE]
            # Verify connectivity
            await self.client.admin.command("ping")
            self.is_connected = True
            logger.info("MongoDB successfully connected and verified via ping.")

            # Create required indexes
            await self._create_indexes()

        except ServerSelectionTimeoutError as e:
            self.is_connected = False
            logger.error(f"MongoDB connection timed out ({settings.MONGODB_URI}): {e}")
        except Exception as e:
            self.is_connected = False
            logger.error(f"Failed to connect to MongoDB: {e}", exc_info=True)

    async def close(self):
        """Closes the MongoDB connection pool."""
        if self.client:
            self.client.close()
            self.is_connected = False
            logger.info("MongoDB connection closed.")

    async def _create_indexes(self):
        """Creates proper indexes for performance and user data isolation."""
        if self.db is None:
            return

        try:
            # 1. users collection: unique user_id
            await self.db.users.create_indexes([
                IndexModel([("user_id", ASCENDING)], unique=True),
                IndexModel([("updated_at", DESCENDING)])
            ])

            # 2. user_locations collection: unique user_id
            await self.db.user_locations.create_indexes([
                IndexModel([("user_id", ASCENDING)], unique=True),
                IndexModel([("updated_at", DESCENDING)])
            ])

            # 3. conversations collection: unique conversation_id, indexed user_id
            await self.db.conversations.create_indexes([
                IndexModel([("conversation_id", ASCENDING)], unique=True),
                IndexModel([("user_id", ASCENDING), ("last_activity", DESCENDING)]),
                IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)])
            ])

            # 4. messages collection: unique message_id, conversation indexing
            await self.db.messages.create_indexes([
                IndexModel([("message_id", ASCENDING)], unique=True),
                IndexModel([("conversation_id", ASCENDING), ("timestamp", ASCENDING)]),
                IndexModel([("user_id", ASCENDING), ("timestamp", DESCENDING)])
            ])

            # 5. user_memories collection: unique memory_id, scoped indexing
            await self.db.user_memories.create_indexes([
                IndexModel([("memory_id", ASCENDING)], unique=True),
                IndexModel([("user_id", ASCENDING), ("category", ASCENDING)]),
                IndexModel([("user_id", ASCENDING), ("fact_key", ASCENDING)]),
                IndexModel([("user_id", ASCENDING), ("updated_at", DESCENDING)])
            ])

            # 6. farmers collection: confirmed permanent farmer profile
            await self.db.farmers.create_indexes([
                IndexModel([("user_id", ASCENDING)], unique=True),
                IndexModel([("updated_at", DESCENDING)])
            ])

            # 7. farm_scenarios collection: temporary session-scoped scenario
            await self.db.farm_scenarios.create_indexes([
                IndexModel([("conversation_id", ASCENDING), ("user_id", ASCENDING)], unique=True),
                IndexModel([("user_id", ASCENDING), ("updated_at", DESCENDING)])
            ])

            # 8. rag_retrieval_logs collection
            await self.db.rag_retrieval_logs.create_indexes([
                IndexModel([("user_id", ASCENDING), ("timestamp", DESCENDING)]),
                IndexModel([("conversation_id", ASCENDING)])
            ])

            # 9. agricultural_feedback collection
            await self.db.agricultural_feedback.create_indexes([
                IndexModel([("user_id", ASCENDING), ("timestamp", DESCENDING)])
            ])
            logger.info("MongoDB indexes verified across all collections.")
        except Exception as e:
            logger.warning(f"Error ensuring MongoDB indexes: {e}")

    # =========================================================================
    # User Profile & Session APIs
    # =========================================================================
    async def get_or_create_user(self, user_id: str, preferred_language: str = "en") -> Dict[str, Any]:
        """Retrieves an existing user or creates a new isolated user document."""
        if not self.is_connected or self.db is None:
            return {"user_id": user_id, "preferred_language": preferred_language}

        now = datetime.now(timezone.utc)
        user = await self.db.users.find_one({"user_id": user_id})
        if not user:
            user_doc = {
                "user_id": user_id,
                "preferred_language": preferred_language,
                "created_at": now,
                "updated_at": now
            }
            try:
                await self.db.users.insert_one(user_doc)
                return user_doc
            except PyMongoError:
                # Handle possible race condition
                existing = await self.db.users.find_one({"user_id": user_id})
                if existing:
                    return existing
        return user

    async def update_user_language(self, user_id: str, language: str) -> None:
        if not self.is_connected or self.db is None:
            return
        await self.db.users.update_one(
            {"user_id": user_id},
            {"$set": {"preferred_language": language, "updated_at": datetime.now(timezone.utc)}},
            upsert=True
        )

    # =========================================================================
    # User Location APIs
    # =========================================================================
    async def get_user_location(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves isolated location information for the specific user."""
        if not self.is_connected or self.db is None:
            return None
        loc = await self.db.user_locations.find_one({"user_id": user_id}, {"_id": 0})
        return loc

    async def save_user_location(
        self,
        user_id: str,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        village: Optional[str] = None,
        mandal: Optional[str] = None,
        district: Optional[str] = None,
        state: Optional[str] = None,
        country: Optional[str] = "India",
        source: str = "gps",
        permission_status: str = "granted"
    ) -> Dict[str, Any]:
        """Saves or updates location information for a user."""
        now = datetime.now(timezone.utc)
        location_doc = {
            "user_id": user_id,
            "latitude": latitude,
            "longitude": longitude,
            "village": village,
            "mandal": mandal,
            "district": district,
            "state": state,
            "country": country,
            "source": source,
            "permission_status": permission_status,
            "updated_at": now
        }
        if self.is_connected and self.db is not None:
            await self.db.user_locations.update_one(
                {"user_id": user_id},
                {"$set": location_doc},
                upsert=True
            )
        return location_doc

    async def delete_user_location(self, user_id: str) -> bool:
        """Removes stored location for a user (privacy compliance)."""
        if not self.is_connected or self.db is None:
            return False
        res = await self.db.user_locations.delete_one({"user_id": user_id})
        return res.deleted_count > 0

    # =========================================================================
    # Conversations APIs
    # =========================================================================
    async def get_conversations(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieves all conversation titles and metadata for a user, sorted by last activity."""
        if not self.is_connected or self.db is None:
            return []
        cursor = self.db.conversations.find(
            {"user_id": user_id},
            {"_id": 0}
        ).sort("last_activity", DESCENDING).limit(limit)
        convs = await cursor.to_list(length=limit)
        return convs

    async def get_conversation(self, conversation_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves a single conversation metadata ensuring user isolation."""
        if not self.is_connected or self.db is None:
            return None
        return await self.db.conversations.find_one(
            {"conversation_id": conversation_id, "user_id": user_id},
            {"_id": 0}
        )

    async def save_or_update_conversation(
        self,
        conversation_id: str,
        user_id: str,
        title: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Upserts a conversation document."""
        now = datetime.now(timezone.utc)
        update_fields: Dict[str, Any] = {
            "last_activity": now,
            "user_id": user_id
        }
        if title:
            update_fields["title"] = title
        if metadata:
            for k, v in metadata.items():
                update_fields[f"metadata.{k}"] = v

        set_on_insert: Dict[str, Any] = {"created_at": now}
        if not title:
            set_on_insert["title"] = "New Consultation"

        if self.is_connected and self.db is not None:
            await self.db.conversations.update_one(
                {"conversation_id": conversation_id, "user_id": user_id},
                {
                    "$set": update_fields,
                    "$setOnInsert": set_on_insert
                },
                upsert=True
            )
        return update_fields

    async def update_conversation_title(self, conversation_id: str, user_id: str, title: str) -> bool:
        if not self.is_connected or self.db is None:
            return False
        res = await self.db.conversations.update_one(
            {"conversation_id": conversation_id, "user_id": user_id},
            {"$set": {"title": title, "last_activity": datetime.now(timezone.utc)}}
        )
        return res.modified_count > 0

    async def delete_conversation(self, conversation_id: str, user_id: str) -> bool:
        """Deletes a conversation and all its associated messages for the user."""
        if not self.is_connected or self.db is None:
            return False
        await self.db.messages.delete_many({"conversation_id": conversation_id, "user_id": user_id})
        res = await self.db.conversations.delete_one({"conversation_id": conversation_id, "user_id": user_id})
        return res.deleted_count > 0

    # =========================================================================
    # Messages APIs
    # =========================================================================
    async def save_message(
        self,
        message_id: str,
        conversation_id: str,
        user_id: str,
        sender: str,
        content: str,
        language: str = "en",
        sources: Optional[List[Dict[str, Any]]] = None,
        image_metadata: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        generation_status: str = "completed"
    ) -> Dict[str, Any]:
        """Saves a message in MongoDB and updates conversation activity."""
        now = datetime.now(timezone.utc)
        msg_doc = {
            "message_id": message_id,
            "conversation_id": conversation_id,
            "user_id": user_id,
            "sender": sender,
            "content": content,
            "language": language,
            "timestamp": now,
            "sources": sources or [],
            "image_metadata": image_metadata,
            "generation_status": generation_status,
            "metadata": metadata or {}
        }
        if self.is_connected and self.db is not None:
            await self.db.messages.update_one(
                {"message_id": message_id},
                {"$set": msg_doc},
                upsert=True
            )
            # Update conversation timestamp
            await self.db.conversations.update_one(
                {"conversation_id": conversation_id, "user_id": user_id},
                {"$set": {"last_activity": now}},
                upsert=True
            )
        return msg_doc

    async def get_messages(self, conversation_id: str, user_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieves chronological messages for a conversation belonging to user."""
        if not self.is_connected or self.db is None:
            return []
        cursor = self.db.messages.find(
            {"conversation_id": conversation_id, "user_id": user_id},
            {"_id": 0}
        ).sort("timestamp", ASCENDING).limit(limit)
        return await cursor.to_list(length=limit)

    async def get_recent_messages(self, conversation_id: str, user_id: str, limit: int = 6) -> List[Dict[str, str]]:
        """Retrieves recent message history formatted as role/content pairs for LLM context."""
        if not self.is_connected or self.db is None:
            return []
        cursor = self.db.messages.find(
            {"conversation_id": conversation_id, "user_id": user_id},
            {"_id": 0, "sender": 1, "content": 1}
        ).sort("timestamp", DESCENDING).limit(limit)
        docs = await cursor.to_list(length=limit)
        return [{"role": d["sender"], "content": d["content"]} for d in reversed(docs)]

    # =========================================================================
    # User Memories APIs (Intelligent Long-Term Memory)
    # =========================================================================
    async def get_user_memories(self, user_id: str, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieves all long-term agricultural facts stored for a user."""
        if not self.is_connected or self.db is None:
            return []
        query: Dict[str, Any] = {"user_id": user_id}
        if category:
            query["category"] = category
        cursor = self.db.user_memories.find(query, {"_id": 0}).sort("updated_at", DESCENDING)
        return await cursor.to_list(length=200)

    async def upsert_user_memory(
        self,
        user_id: str,
        category: str,
        fact_key: str,
        fact_value: Any,
        source_type: str = "user_provided",
        confidence: float = 1.0,
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Stores or updates an extracted agricultural memory fact.
        Distinguishes user-provided facts from inferred information.
        """
        now = datetime.now(timezone.utc)
        memory_id = f"mem_{user_id}_{category}_{fact_key}"
        doc = {
            "memory_id": memory_id,
            "user_id": user_id,
            "category": category,
            "fact_key": fact_key,
            "fact_value": fact_value,
            "source_type": source_type,
            "confidence": confidence,
            "conversation_id": conversation_id,
            "updated_at": now
        }
        if self.is_connected and self.db is not None:
            await self.db.user_memories.update_one(
                {"user_id": user_id, "category": category, "fact_key": fact_key},
                {
                    "$set": doc,
                    "$setOnInsert": {"created_at": now}
                },
                upsert=True
            )
        return doc

    async def delete_user_memory(self, user_id: str, memory_id: str) -> bool:
        """Deletes a specific memory entry for privacy or conflict resolution."""
        if not self.is_connected or self.db is None:
            return False
        res = await self.db.user_memories.delete_one({"user_id": user_id, "memory_id": memory_id})
        return res.deleted_count > 0

    async def clear_user_memories(self, user_id: str, category: Optional[str] = None) -> int:
        """Clears memories for a user, optionally limited to a category."""
        if not self.is_connected or self.db is None:
            return 0
        q: Dict[str, Any] = {"user_id": user_id}
        if category:
            q["category"] = category
        res = await self.db.user_memories.delete_many(q)
        return res.deleted_count

    async def export_user_data(self, user_id: str) -> Dict[str, Any]:
        """Exports all conversation history, locations, and memories for a user."""
        if not self.is_connected or self.db is None:
            return {"user_id": user_id, "conversations": [], "memories": [], "location": None}

        conversations = await self.get_conversations(user_id, limit=500)
        location = await self.get_user_location(user_id)
        memories = await self.get_user_memories(user_id)

        all_conv_data = []
        for c in conversations:
            c_id = c.get("conversation_id")
            msgs = await self.get_messages(c_id, user_id, limit=500)
            all_conv_data.append({
                "conversation": c,
                "messages": msgs
            })

        return {
            "user_id": user_id,
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "location": location,
            "memories": memories,
            "conversations": all_conv_data
        }

    # =========================================================================
    # Layer A: Permanent Confirmed Farmer Profile APIs (farmers collection)
    # =========================================================================
    async def get_confirmed_farmer(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves explicitly confirmed permanent farmer profile."""
        if not self.is_connected or self.db is None:
            return None
        return await self.db.farmers.find_one({"user_id": user_id}, {"_id": 0})

    async def save_confirmed_farmer(self, user_id: str, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Saves or updates explicitly confirmed permanent farmer profile."""
        now = datetime.now(timezone.utc)
        doc = {
            "user_id": user_id,
            "confirmed_profile": profile_data,
            "updated_at": now
        }
        if self.is_connected and self.db is not None:
            await self.db.farmers.update_one(
                {"user_id": user_id},
                {"$set": doc, "$setOnInsert": {"created_at": now}},
                upsert=True
            )
        return doc

    async def delete_confirmed_farmer(self, user_id: str) -> bool:
        """Deletes confirmed permanent farmer profile."""
        if not self.is_connected or self.db is None:
            return False
        res = await self.db.farmers.delete_one({"user_id": user_id})
        return res.deleted_count > 0

    # =========================================================================
    # Layer B: Session-Scoped Temporary Scenario APIs (farm_scenarios collection)
    # =========================================================================
    async def get_session_scenario(self, conversation_id: str, user_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Retrieves temporary scenario context scoped strictly to current conversation."""
        if not self.is_connected or self.db is None:
            return None
        q: Dict[str, Any] = {"conversation_id": conversation_id}
        if user_id:
            q["user_id"] = user_id
        return await self.db.farm_scenarios.find_one(q, {"_id": 0})

    async def save_session_scenario(self, conversation_id: str, user_id: str, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """Saves or updates temporary scenario facts scoped strictly to this conversation."""
        now = datetime.now(timezone.utc)
        doc = {
            "conversation_id": conversation_id,
            "user_id": user_id,
            "scenario_facts": scenario_data,
            "updated_at": now
        }
        if self.is_connected and self.db is not None:
            await self.db.farm_scenarios.update_one(
                {"conversation_id": conversation_id, "user_id": user_id},
                {"$set": doc, "$setOnInsert": {"created_at": now}},
                upsert=True
            )
        return doc

    async def clear_session_scenario(self, conversation_id: str, user_id: Optional[str] = None) -> bool:
        """Clears temporary scenario facts for this conversation."""
        if not self.is_connected or self.db is None:
            return False
        q: Dict[str, Any] = {"conversation_id": conversation_id}
        if user_id:
            q["user_id"] = user_id
        res = await self.db.farm_scenarios.delete_one(q)
        return res.deleted_count > 0

    # =========================================================================
    # Diagnostic & Audit APIs (rag_retrieval_logs, agricultural_feedback)
    # =========================================================================
    async def log_rag_retrieval(
        self,
        query: str,
        retrieved_sources: Optional[List[Dict[str, Any]]] = None,
        filters: Optional[Dict[str, Any]] = None,
        conversation_id: Optional[str] = None,
        user_id: str = "default_user",
        sources: Optional[List[Dict[str, Any]]] = None
    ) -> None:
        """Logs RAG retrieval query, applied filters, and retrieved sources for debugging."""
        if not self.is_connected or self.db is None:
            return
        actual_sources = retrieved_sources if retrieved_sources is not None else (sources or [])
        doc = {
            "user_id": user_id,
            "conversation_id": conversation_id,
            "query": query,
            "filters": filters or {},
            "sources": actual_sources,
            "timestamp": datetime.now(timezone.utc)
        }
        try:
            await self.db.rag_retrieval_logs.insert_one(doc)
        except Exception:
            pass

    async def save_feedback(
        self,
        user_id: str,
        conversation_id: str,
        message_id: str,
        rating: int,
        feedback_text: Optional[str] = None
    ) -> None:
        """Stores farmer feedback on response quality."""
        if not self.is_connected or self.db is None:
            return
        doc = {
            "user_id": user_id,
            "conversation_id": conversation_id,
            "message_id": message_id,
            "rating": rating,
            "feedback_text": feedback_text,
            "timestamp": datetime.now(timezone.utc)
        }
        try:
            await self.db.agricultural_feedback.insert_one(doc)
        except Exception:
            pass


# Global singleton instance
mongodb = MongoDB()
