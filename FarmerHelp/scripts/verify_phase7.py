"""
Verification test suite for KrishiMitra Phase 7 Upgrade.
Verifies MongoDB persistence, memory extraction/retrieval gating,
user data isolation, and dynamic RAG pipeline.
"""

import sys
import os
import asyncio
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.core.config import settings
from backend.app.core.mongodb import mongodb
from backend.app.services.memory_service import memory_service
from backend.app.services.dynamic_rag_service import dynamic_rag
from backend.app.services.agricultural_domains import AgriDomain


async def run_tests():
    print("=" * 60)
    print("KrishiMitra Phase 7 Verification Suite")
    print("=" * 60)

    # 1. MongoDB Connection
    print("\n[Test 1] Testing MongoDB connection...")
    await mongodb.connect()
    assert mongodb.is_connected, "MongoDB should be connected"
    print(f" PASS: Connected to MongoDB at {settings.MONGODB_URI} (db: {settings.MONGODB_DATABASE})")

    # 2. Collections and Indexes
    print("\n[Test 2] Verifying MongoDB collections & indexes...")
    cols = await mongodb.db.list_collection_names()
    print(f" Existing collections: {cols}")
    # Verify index creation
    for col_name in ["users", "user_locations", "conversations", "messages", "user_memories"]:
        idx_info = await mongodb.db[col_name].index_information()
        print(f" - Collection '{col_name}' indexes: {list(idx_info.keys())}")
        assert len(idx_info) >= 2, f"Indexes for {col_name} should exist"
    print(" PASS: Indexes verified across all 5 Phase 7 collections.")

    # 3. User Isolation & Conversations Persistence
    print("\n[Test 3] Testing user isolation & conversation persistence...")
    user_a = f"test_user_a_{int(time.time())}"
    user_b = f"test_user_b_{int(time.time())}"
    conv_a = f"conv_a_{int(time.time())}"
    conv_b = f"conv_b_{int(time.time())}"

    await mongodb.save_or_update_conversation(conv_a, user_a, title="User A Paddy Consultation")
    await mongodb.save_or_update_conversation(conv_b, user_b, title="User B Cotton Consultation")

    convs_a = await mongodb.get_conversations(user_a)
    convs_b = await mongodb.get_conversations(user_b)
    assert any(c["conversation_id"] == conv_a for c in convs_a), "User A should see conv_a"
    assert not any(c["conversation_id"] == conv_b for c in convs_a), "User A must NEVER see User B's conv_b"
    assert any(c["conversation_id"] == conv_b for c in convs_b), "User B should see conv_b"
    print(" PASS: Conversation persistence and strict user isolation confirmed.")

    # 4. Memory Extraction & Upsertion
    print("\n[Test 4] Testing conversational agricultural memory extraction...")
    test_msg_1 = "I cultivate paddy in Karimnagar."
    test_msg_2 = "My soil is black cotton soil."
    test_msg_3 = "I use drip irrigation."

    saved_1 = await memory_service.save_turn_memories(user_a, conv_a, test_msg_1, {"district": "Karimnagar", "state": "Telangana"})
    saved_2 = await memory_service.save_turn_memories(user_a, conv_a, test_msg_2, {})
    saved_3 = await memory_service.save_turn_memories(user_a, conv_a, test_msg_3, {})

    all_mems_a = await mongodb.get_user_memories(user_a)
    mem_dict_a = {m["fact_key"]: m["fact_value"] for m in all_mems_a}
    print(f" Stored memories for User A: {mem_dict_a}")

    assert "cultivated_crop" in mem_dict_a and mem_dict_a["cultivated_crop"] == "Paddy", "Crop must be Paddy"
    assert "soil_type" in mem_dict_a and mem_dict_a["soil_type"] == "Black Cotton Soil", "Soil must be Black Cotton Soil"
    assert "irrigation_method" in mem_dict_a and mem_dict_a["irrigation_method"] == "Drip Irrigation", "Irrigation must be Drip Irrigation"
    print(" PASS: Memory extraction & MongoDB upsert verified.")

    # 5. Intelligent Memory Gating
    print("\n[Test 5] Testing intelligent memory retrieval gating...")
    # Query A: General inquiry (MUST NOT inject personal memories)
    gen_query = "What is the ideal soil pH for cotton?"
    retrieved_gen = await memory_service.retrieve_relevant_memories(user_a, gen_query)
    assert len(retrieved_gen) == 0, f"General query must receive 0 personal memories, got {len(retrieved_gen)}"
    print(f" PASS: General inquiry '{gen_query}' correctly gated: 0 memories injected.")

    # Query B: Personal advice inquiry (MUST retrieve relevant Paddy/Soil/Irrigation memories)
    advice_query = "Which fertilizer should I apply?"
    retrieved_advice = await memory_service.retrieve_relevant_memories(user_a, advice_query)
    assert len(retrieved_advice) > 0, "Advice query should retrieve relevant memories"
    retrieved_keys = [m["fact_key"] for m in retrieved_advice]
    print(f" Retrieved keys for '{advice_query}': {retrieved_keys}")
    assert "cultivated_crop" in retrieved_keys or "soil_type" in retrieved_keys, "Should retrieve crop/soil for fertilizer advice"
    formatted_prompt = memory_service.format_memories_for_prompt(retrieved_advice)
    print(" Formatted Context Injection:")
    for line in formatted_prompt.splitlines()[:5]:
        print(f"   {line}")
    print(" PASS: Contextual memory retrieval and prompt injection verified.")

    # 6. Automatic Location Persistence
    print("\n[Test 6] Testing user location persistence & privacy...")
    loc_doc = await mongodb.save_user_location(
        user_id=user_a,
        latitude=18.4386,
        longitude=79.1288,
        village="Kothapalli",
        mandal="Karimnagar",
        district="Karimnagar",
        state="Telangana",
        source="gps",
        permission_status="granted"
    )
    fetched_loc = await mongodb.get_user_location(user_a)
    assert fetched_loc["district"] == "Karimnagar" and fetched_loc["source"] == "gps"
    print(f" PASS: Location saved and fetched: {fetched_loc['district']}, {fetched_loc['state']} (source: {fetched_loc['source']})")

    # Test Location Deletion (privacy compliance)
    deleted_loc = await mongodb.delete_user_location(user_a)
    assert deleted_loc is True
    post_delete_loc = await mongodb.get_user_location(user_a)
    assert post_delete_loc is None
    print(" PASS: Location deletion verified (privacy compliance).")

    # 7. Dynamic RAG Retrieval across 32 Domains
    print("\n[Test 7] Testing Dynamic RAG domain retrieval...")
    rag_test = dynamic_rag.retrieve_dynamic("paddy yellow leaf blast prevention", top_k=3)
    sources = rag_test.get("sources", [])
    print(f" Retrieved {len(sources)} sources from Dynamic RAG.")
    assert len(sources) > 0, "Dynamic RAG must retrieve authoritative sources"
    for s in sources:
        assert "Crop Expert Dataset" not in s.get("name", ""), "Legacy dataset names must NOT exist"
        print(f"   - {s.get('name')} | {s.get('title', '')[:50]}...")
    print(" PASS: Dynamic RAG verified without static dataset dependencies.")

    # Cleanup test users
    await mongodb.delete_conversation(conv_a, user_a)
    await mongodb.delete_conversation(conv_b, user_b)
    await mongodb.clear_user_memories(user_a)
    await mongodb.clear_user_memories(user_b)
    await mongodb.close()

    print("\n" + "=" * 60)
    print("ALL PHASE 7 VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_tests())
