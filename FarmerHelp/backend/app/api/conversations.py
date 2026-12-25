"""
Conversations & Memory Management API for KrishiMitra AI.
Provides MongoDB-backed conversation CRUD, message history, and user memories.
"""

import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel

from backend.app.core.mongodb import mongodb
from backend.app.services.memory_service import memory_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="", tags=["Conversations & Memories"])


class ConversationCreate(BaseModel):
    conversation_id: Optional[str] = None
    title: Optional[str] = "New Consultation"
    metadata: Optional[Dict[str, Any]] = None


class ConversationTitleUpdate(BaseModel):
    title: str


class MemoryCreate(BaseModel):
    category: str
    fact_key: str
    fact_value: Any
    source_type: Optional[str] = "user_provided"
    confidence: Optional[float] = 1.0


# =============================================================================
# Conversations Endpoints
# =============================================================================

@router.get("/conversations")
async def list_conversations(
    x_user_id: Optional[str] = Header(None, alias="X-User-ID"),
    limit: int = Query(50, ge=1, le=200)
):
    """Lists all conversations for the user sorted by last activity."""
    user_id = x_user_id or "default_user"
    convs = await mongodb.get_conversations(user_id=user_id, limit=limit)
    return {"success": True, "conversations": convs}


@router.post("/conversations")
async def create_conversation(
    payload: ConversationCreate,
    x_user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """Creates a new conversation in MongoDB."""
    user_id = x_user_id or "default_user"
    c_id = payload.conversation_id or f"session_{int(datetime.now().timestamp() * 1000)}"
    res = await mongodb.save_or_update_conversation(
        conversation_id=c_id,
        user_id=user_id,
        title=payload.title,
        metadata=payload.metadata
    )
    return {"success": True, "conversation_id": c_id, "conversation": res}


@router.get("/conversations/export")
async def export_conversations(x_user_id: Optional[str] = Header(None, alias="X-User-ID")):
    """Exports all conversation history and memories for the user."""
    user_id = x_user_id or "default_user"
    data = await mongodb.export_user_data(user_id=user_id)
    return {"success": True, "data": data}


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: str,
    x_user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """Gets conversation details and all its messages."""
    user_id = x_user_id or "default_user"
    conv = await mongodb.get_conversation(conversation_id, user_id)
    if not conv:
        # Create empty placeholder if new
        conv = await mongodb.save_or_update_conversation(conversation_id, user_id)
    messages = await mongodb.get_messages(conversation_id, user_id)
    return {"success": True, "conversation": conv, "messages": messages}


@router.patch("/conversations/{conversation_id}")
async def update_conversation(
    conversation_id: str,
    payload: ConversationTitleUpdate,
    x_user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """Renames conversation title."""
    user_id = x_user_id or "default_user"
    updated = await mongodb.update_conversation_title(conversation_id, user_id, payload.title)
    return {"success": updated}


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    x_user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """Deletes conversation and associated messages."""
    user_id = x_user_id or "default_user"
    deleted = await mongodb.delete_conversation(conversation_id, user_id)
    return {"success": deleted}


@router.get("/conversations/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: str,
    x_user_id: Optional[str] = Header(None, alias="X-User-ID"),
    limit: int = Query(100, ge=1, le=500)
):
    """Retrieves chronological messages for a conversation."""
    user_id = x_user_id or "default_user"
    msgs = await mongodb.get_messages(conversation_id, user_id, limit=limit)
    return {"success": True, "conversation_id": conversation_id, "messages": msgs}


# =============================================================================
# Memories Endpoints
# =============================================================================

@router.get("/memories")
async def get_memories(
    x_user_id: Optional[str] = Header(None, alias="X-User-ID"),
    category: Optional[str] = Query(None)
):
    """Lists persistent agricultural memories for the user."""
    user_id = x_user_id or "default_user"
    mems = await mongodb.get_user_memories(user_id, category=category)
    return {"success": True, "memories": mems}


@router.post("/memories")
async def add_memory(
    payload: MemoryCreate,
    x_user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """Explicitly adds or updates a user memory fact."""
    user_id = x_user_id or "default_user"
    doc = await mongodb.upsert_user_memory(
        user_id=user_id,
        category=payload.category,
        fact_key=payload.fact_key,
        fact_value=payload.fact_value,
        source_type=payload.source_type or "user_provided",
        confidence=payload.confidence or 1.0
    )
    return {"success": True, "memory": doc}


@router.delete("/memories/{memory_id}")
async def delete_memory(
    memory_id: str,
    x_user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """Deletes a specific user memory entry."""
    user_id = x_user_id or "default_user"
    deleted = await mongodb.delete_user_memory(user_id, memory_id)
    return {"success": deleted}


@router.delete("/memories")
async def clear_all_memories(
    x_user_id: Optional[str] = Header(None, alias="X-User-ID"),
    category: Optional[str] = Query(None)
):
    """Clears all or category-specific user memories."""
    user_id = x_user_id or "default_user"
    cnt = await mongodb.clear_user_memories(user_id, category=category)
    return {"success": True, "cleared_count": cnt}
