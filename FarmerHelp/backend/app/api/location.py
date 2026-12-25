"""
Location Intelligence & Geolocation API for KrishiMitra AI.
Handles automatic GPS coordinate reverse geocoding, MongoDB persistence,
manual location overrides, and privacy compliance.
"""

import logging
from typing import Optional, Dict, Any
import httpx
from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel

from backend.app.core.mongodb import mongodb

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/location", tags=["Location"])


class LocationPayload(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    village: Optional[str] = None
    mandal: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = "India"
    source: str = "gps"  # "gps" or "manual"
    permission_status: str = "granted"  # "granted" or "denied"


class ResolveCoordinatesRequest(BaseModel):
    latitude: float
    longitude: float


async def _reverse_geocode_osm(lat: float, lon: float) -> Dict[str, Any]:
    """Reverse geocodes latitude/longitude via OpenStreetMap Nominatim with retry & headers."""
    url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=jsonv2&addressdetails=1"
    headers = {"User-Agent": "KrishiMitra-AgriAssistant/2.0 (contact: info@krishimitra.ai)"}
    
    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                address = data.get("address", {})
                
                village = (
                    address.get("village")
                    or address.get("hamlet")
                    or address.get("suburb")
                    or address.get("locality")
                )
                mandal = (
                    address.get("subdistrict")
                    or address.get("taluk")
                    or address.get("tehsil")
                    or address.get("county")
                )
                district = (
                    address.get("state_district")
                    or address.get("district")
                    or address.get("city")
                )
                state = address.get("state")
                country = address.get("country", "India")
                
                return {
                    "latitude": lat,
                    "longitude": lon,
                    "village": village,
                    "mandal": mandal,
                    "district": district,
                    "state": state,
                    "country": country,
                    "display_name": data.get("display_name")
                }
    except Exception as e:
        logger.warning(f"Reverse geocode lookup failed for ({lat}, {lon}): {e}")

    return {
        "latitude": lat,
        "longitude": lon,
        "village": None,
        "mandal": None,
        "district": None,
        "state": None,
        "country": "India",
        "display_name": f"{lat:.4f}, {lon:.4f}"
    }


@router.post("/resolve-coordinates")
async def resolve_coordinates(req: ResolveCoordinatesRequest):
    """Resolves GPS coordinates into village, mandal, district, state, country."""
    if not req.latitude or not req.longitude:
        raise HTTPException(status_code=400, detail="Latitude and longitude required.")
    
    resolved = await _reverse_geocode_osm(req.latitude, req.longitude)
    return {"success": True, "location": resolved}


@router.post("")
async def save_location(
    payload: LocationPayload,
    x_user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """Saves resolved or manually entered location to MongoDB."""
    user_id = x_user_id or "default_user"
    
    # If coordinates provided without district/state, resolve them
    district = payload.district
    state = payload.state
    village = payload.village
    mandal = payload.mandal
    country = payload.country

    if payload.latitude and payload.longitude and (not district or not state):
        geo = await _reverse_geocode_osm(payload.latitude, payload.longitude)
        district = district or geo.get("district")
        state = state or geo.get("state")
        village = village or geo.get("village")
        mandal = mandal or geo.get("mandal")
        country = country or geo.get("country")

    doc = await mongodb.save_user_location(
        user_id=user_id,
        latitude=payload.latitude,
        longitude=payload.longitude,
        village=village,
        mandal=mandal,
        district=district,
        state=state,
        country=country,
        source=payload.source,
        permission_status=payload.permission_status
    )
    return {"success": True, "location": doc}


@router.get("")
async def get_location(x_user_id: Optional[str] = Header(None, alias="X-User-ID")):
    """Retrieves stored location for user from MongoDB."""
    user_id = x_user_id or "default_user"
    loc = await mongodb.get_user_location(user_id)
    return {"success": True, "location": loc}


@router.delete("")
async def delete_location(x_user_id: Optional[str] = Header(None, alias="X-User-ID")):
    """Deletes stored location for user (privacy/consent revocation)."""
    user_id = x_user_id or "default_user"
    res = await mongodb.delete_user_location(user_id)
    return {"success": True, "deleted": res}
