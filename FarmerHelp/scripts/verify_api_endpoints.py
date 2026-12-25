"""
End-to-End API endpoint test for KrishiMitra Phase 7.
Tests FastAPI HTTP endpoints with TestClient.
"""

import sys
import os
import asyncio

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from backend.main import app
from backend.app.core.mongodb import mongodb

client = TestClient(app)


def test_api():
    print("=" * 60)
    print("Testing KrishiMitra Phase 7 API Endpoints")
    print("=" * 60)

    with TestClient(app) as client:
        # 1. Location endpoints
        print("\n[API 1] Testing /api/location endpoints...")
        test_uid = "test_api_farmer_101"
        headers = {"X-User-ID": test_uid}

        # Save Location
        save_loc_resp = client.post(
            "/api/location",
            headers=headers,
            json={
                "district": "Karimnagar",
                "state": "Telangana",
                "source": "gps",
                "permission_status": "granted"
            }
        )
        assert save_loc_resp.status_code == 200, f"Expected 200, got {save_loc_resp.status_code}"
        print(" POST /api/location -> 200 OK")

        # Get Location
        get_loc_resp = client.get("/api/location", headers=headers)
        assert get_loc_resp.status_code == 200
        loc_data = get_loc_resp.json().get("location")
        assert loc_data and loc_data.get("district") == "Karimnagar"
        print(f" GET /api/location -> 200 OK (District: {loc_data.get('district')})")

        # 2. Conversation Endpoints
        print("\n[API 2] Testing /api/conversations endpoints...")
        conv_resp = client.post(
            "/api/conversations",
            headers=headers,
            json={"title": "Paddy Cultivation Advice"}
        )
        assert conv_resp.status_code == 200
        c_id = conv_resp.json().get("conversation_id")
        print(f" POST /api/conversations -> 200 OK (Created: {c_id})")

        list_resp = client.get("/api/conversations", headers=headers)
        assert list_resp.status_code == 200
        conv_list = list_resp.json().get("conversations", [])
        assert any(c.get("conversation_id") == c_id for c in conv_list)
        print(f" GET /api/conversations -> 200 OK (Count: {len(conv_list)})")

        # 3. Memories Endpoints
        print("\n[API 3] Testing /api/memories endpoints...")
        mem_resp = client.post(
            "/api/memories",
            headers=headers,
            json={
                "category": "crop",
                "fact_key": "cultivated_crop",
                "fact_value": "Paddy"
            }
        )
        assert mem_resp.status_code == 200
        print(" POST /api/memories -> 200 OK")

        get_mem_resp = client.get("/api/memories", headers=headers)
        assert get_mem_resp.status_code == 200
        mems = get_mem_resp.json().get("memories", [])
        assert len(mems) > 0 and mems[0].get("fact_key") == "cultivated_crop"
        print(f" GET /api/memories -> 200 OK (Retrieved: {mems[0]['fact_key']} = {mems[0]['fact_value']})")

        # 4. Chat History Persistence Endpoint
        print("\n[API 4] Testing /api/chat/history/{session_id}...")
        hist_resp = client.get(f"/api/chat/history/{c_id}", headers=headers)
        assert hist_resp.status_code == 200
        print(" GET /api/chat/history -> 200 OK")

        # 5. Clean up
        client.delete("/api/location", headers=headers)
        client.delete("/api/memories", headers=headers)
        client.delete(f"/api/conversations/{c_id}", headers=headers)
        print(" Cleanup completed.")

        print("\n" + "=" * 60)
        print("ALL API ENDPOINT TESTS PASSED SUCCESSFULLY!")
        print("=" * 60)


if __name__ == "__main__":
    test_api()
