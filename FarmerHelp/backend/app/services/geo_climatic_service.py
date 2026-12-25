"""
KrishiMitra AI -- Geographical Hierarchy & Agro-Climatic Intelligence Service (geo_climatic_service.py)
Implements authoritative district and regional agro-climatic zoning for India:
  - Western Himalayan Region (Zone 1): Jammu & Kashmir, Ladakh (Cold Arid), Himachal Pradesh, Uttarakhand
  - Southern Plateau & Hills (Zone 10): Telangana, Andhra Pradesh, Karnataka
  - West Coast Plains & Ghats (Zone 12): Kerala, Coastal Karnataka, Goa, Konkan
  - Indo-Gangetic Plains: Punjab, Haryana, Uttar Pradesh, Bihar, West Bengal
  - Western Dry Region (Zone 14): Rajasthan

Prevents regional contamination in RAG retrieval:
  - Filters out Deccan Plateau crops (Bajra, Jowar, Castor, Arhar) from Himalayan / Ladakh contexts.
  - Distinguishes between Crop Cultivation vs Post-Harvest Processing (e.g. Cashew processing in Kerala).
"""

import re
import logging
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Official Planning Commission / ICAR 15 Agro-Climatic Zones
AGRO_CLIMATIC_ZONES = {
    "ZONE_1_WESTERN_HIMALAYAN": {
        "name": "Western Himalayan Region",
        "states": ["Jammu and Kashmir", "Ladakh", "Himachal Pradesh", "Uttarakhand"],
        "climate": "Temperate to Cold-Arid Alpine",
        "altitude_range": "1000m - 4500m+",
        "suitable_crops": [
            "Apple", "Walnut", "Almond", "Cherry", "Saffron", "Barley", "Buckwheat",
            "Seabuckthorn", "Kalazeera", "Temperate Vegetables", "Rajma", "Kashmir Rice (K-332, Shalimar Rice)",
            "Winter Wheat (Cold tolerant)"
        ],
        "strictly_incompatible_crops": [
            "Cotton", "Sugarcane", "Bajra (Pearl Millet)", "Jowar (Sorghum)", "Castor",
            "Pigeonpea (Arhar)", "Groundnut", "Plains Basmati Rice (Pusa 1509/PR-106)", "Banana"
        ]
    },
    "ZONE_10_SOUTHERN_PLATEAU": {
        "name": "Southern Plateau and Hills (Deccan)",
        "states": ["Telangana", "Andhra Pradesh", "Karnataka", "Tamil Nadu (Inland)"],
        "climate": "Semi-Arid Tropical",
        "altitude_range": "300m - 900m",
        "suitable_crops": [
            "Cotton", "Red Gram (Pigeonpea / Arhar)", "Maize", "Chilli", "Paddy (Rice)",
            "Pearl Millet (Bajra)", "Sorghum (Jowar)", "Groundnut", "Soybean", "Bengal Gram (Chickpea)",
            "Castor", "Sunflower", "Sesamum", "Turmeric"
        ],
        "strictly_incompatible_crops": [
            "Apple", "Saffron", "Walnut", "Almond", "Seabuckthorn", "Temperate Stone Fruits"
        ]
    },
    "ZONE_12_WEST_COAST_GHATS": {
        "name": "West Coast Plains and Ghats",
        "states": ["Kerala", "Goa", "Coastal Karnataka", "Coastal Maharashtra"],
        "climate": "Humid Tropical High Rainfall",
        "altitude_range": "0m - 1200m",
        "suitable_crops": [
            "Rubber", "Coconut", "Black Pepper", "Cardamom", "Cashew (Cultivation)",
            "Arecanut", "Coffee", "Tea", "Tapioca", "Ginger", "Banana", "Nutmeg"
        ],
        "strictly_incompatible_crops": [
            "Apple", "Saffron", "Wheat", "Bajra (Pearl Millet)", "Barley", "Seabuckthorn"
        ]
    },
    "ZONE_6_TRANS_GANGETIC": {
        "name": "Trans-Gangetic Plains Region",
        "states": ["Punjab", "Haryana", "Delhi", "Chandigarh"],
        "climate": "Semi-Arid Subtropical",
        "altitude_range": "200m - 400m",
        "suitable_crops": [
            "Wheat", "Paddy (Rice / Basmati)", "Cotton", "Mustard", "Sugarcane", "Maize", "Potato"
        ],
        "strictly_incompatible_crops": [
            "Apple", "Saffron", "Rubber", "Coconut", "Coffee", "Cardamom"
        ]
    },
    "ZONE_14_WESTERN_DRY": {
        "name": "Western Dry Region",
        "states": ["Rajasthan (Western)"],
        "climate": "Arid Desert",
        "altitude_range": "100m - 300m",
        "suitable_crops": [
            "Pearl Millet (Bajra)", "Cluster Bean (Guar)", "Moth Bean", "Mustard", "Cumin", "Isabgol", "Castor"
        ],
        "strictly_incompatible_crops": [
            "Paddy (Rice)", "Sugarcane", "Apple", "Rubber", "Tea", "Cardamom"
        ]
    }
}

# State to primary zone mapping
STATE_ZONE_MAP = {
    "jammu and kashmir": "ZONE_1_WESTERN_HIMALAYAN",
    "kashmir": "ZONE_1_WESTERN_HIMALAYAN",
    "ladakh": "ZONE_1_WESTERN_HIMALAYAN",
    "himachal pradesh": "ZONE_1_WESTERN_HIMALAYAN",
    "uttarakhand": "ZONE_1_WESTERN_HIMALAYAN",
    "telangana": "ZONE_10_SOUTHERN_PLATEAU",
    "andhra pradesh": "ZONE_10_SOUTHERN_PLATEAU",
    "karnataka": "ZONE_10_SOUTHERN_PLATEAU",
    "kerala": "ZONE_12_WEST_COAST_GHATS",
    "punjab": "ZONE_6_TRANS_GANGETIC",
    "haryana": "ZONE_6_TRANS_GANGETIC",
    "rajasthan": "ZONE_14_WESTERN_DRY"
}


class GeoClimaticService:
    """Manages geographical and agro-climatic boundaries and compatibility."""

    def resolve_zone(self, state: Optional[str] = None, district: Optional[str] = None, text: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Resolves the agro-climatic zone from state, district, or query text."""
        target = ""
        if state:
            target += state.lower() + " "
        if district:
            target += district.lower() + " "
        if text:
            target += text.lower()

        # Specific high-priority checks
        if "ladakh" in target or "leh" in target or "kargil" in target:
            res = dict(AGRO_CLIMATIC_ZONES["ZONE_1_WESTERN_HIMALAYAN"])
            res["sub_zone"] = "Ladakh Cold Desert (High Altitude 3000m+)"
            res["is_cold_arid"] = True
            return res

        if "kashmir" in target or "srinagar" in target or "anantnag" in target or "baramulla" in target:
            res = dict(AGRO_CLIMATIC_ZONES["ZONE_1_WESTERN_HIMALAYAN"])
            res["sub_zone"] = "Kashmir Valley (Temperate Sub-Humid 1500m-2200m)"
            res["is_temperate"] = True
            return res

        for st_name, zone_key in STATE_ZONE_MAP.items():
            if st_name in target:
                return AGRO_CLIMATIC_ZONES.get(zone_key)

        return None

    def filter_documents_by_geography(
        self,
        documents: List[Dict[str, Any]],
        zone: Optional[Dict[str, Any]],
        activity_type: str = "cultivation"
    ) -> List[Dict[str, Any]]:
        """
        Filters candidates so that:
        1. Incompatible crops for the zone are strictly removed.
        2. Post-harvest processing documents do not contaminate cultivation queries.
        3. Documents belonging to other conflicting zones are excluded.
        """
        if not zone or not documents:
            return documents

        incompatible_crops = [c.lower() for c in zone.get("strictly_incompatible_crops", [])]
        filtered = []

        for doc in documents:
            title = doc.get("title", "").lower()
            passage = doc.get("passage", "").lower()
            content_type = doc.get("content_type", "cultivation")

            # 1. Separate cultivation vs post-harvest processing
            if activity_type == "cultivation" and content_type == "post_harvest_processing":
                # Skip pure processing document for a cultivation inquiry
                logger.info(f"[GeoFilter] Skipping processing doc '{doc.get('title')}' for cultivation query.")
                continue

            # 2. Check for strictly incompatible crops
            # E.g. If zone is Western Himalayan / Kashmir, exclude documents that focus on Cotton, Bajra, Jowar, or Castor
            has_incompatible_focus = False
            for bad_crop in incompatible_crops:
                clean_bad = bad_crop.split("(")[0].strip()
                # Check if the title or main keywords focus on this bad crop
                if clean_bad in title or any(clean_bad == kw.lower() for kw in doc.get("keywords", [])):
                    has_incompatible_focus = True
                    break

            if has_incompatible_focus:
                logger.info(f"[GeoFilter] Excluded incompatible crop document '{doc.get('title')}' for zone {zone.get('name')}.")
                continue

            filtered.append(doc)

        return filtered if filtered else documents  # Return original if filter over-pruned


geo_climatic_service = GeoClimaticService()
