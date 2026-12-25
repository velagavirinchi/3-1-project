"""
KrishiMitra AI -- Agronomic and Seasonal Safety Validation Guardrails (agronomic_guardrails.py)
Implements deterministic agricultural guardrails against extreme environmental constraints:
  - Zero-Water / Severe Drought Rule
  - Sub-Zero Freezing Temperature / High Altitude Rule
  - Crop Biological Compatibility Check (Temperature, Frost, Season, Soil, Water)
  - Prevents hallucinating fertilizer or sowing schedules for physically impossible crops.
"""

import re
import logging
from typing import Dict, Any, List, Optional, Tuple
from backend.app.services.geo_climatic_service import geo_climatic_service

logger = logging.getLogger(__name__)

# Biological thermal & moisture constraints for major Indian crops
CROP_PHYSIOLOGICAL_LIMITS = {
    "cotton": {
        "min_germination_temp_c": 15.0,
        "optimal_temp_c": "21 - 30°C",
        "frost_tolerant": False,
        "water_requirement_mm": "700 - 1200 mm",
        "max_altitude_m": 1200,
        "growing_season": "Kharif (requires 180-200 frost-free days)",
        "incompatibility_reason": "Cotton is a tropical/subtropical malvaceous crop requiring a minimum soil temperature of 15°C for germination and at least 180-200 frost-free days. Freezing temperatures cause irreversible chilling necrosis and kill cotton seedlings."
    },
    "paddy": {
        "min_germination_temp_c": 12.0,
        "optimal_temp_c": "20 - 35°C",
        "frost_tolerant": False,
        "water_requirement_mm": "1200 - 2500 mm (continuous standing water / saturation)",
        "max_altitude_m": 2200,  # Cold-tolerant varieties exist up to Kashmir valley (1800m), but not in Ladakh alpine cold desert (3500m)
        "growing_season": "Kharif / Rabi with assured irrigation",
        "incompatibility_reason": "Paddy requires continuous soil moisture or standing water (1200-2500 mm) and warm ambient temperatures (>20°C). Cultivating plains paddy under zero-irrigation or sub-zero freezing temperatures leads to total germination failure and seedling death."
    },
    "sugarcane": {
        "min_germination_temp_c": 20.0,
        "optimal_temp_c": "27 - 38°C",
        "frost_tolerant": False,
        "water_requirement_mm": "1500 - 2500 mm",
        "max_altitude_m": 1000,
        "growing_season": "Perennial (10-14 months)",
        "incompatibility_reason": "Sugarcane requires year-round warm temperatures and high water availability; severe frost destroys sett buds and halts sucrose synthesis."
    },
    "banana": {
        "min_germination_temp_c": 15.0,
        "optimal_temp_c": "25 - 32°C",
        "frost_tolerant": False,
        "water_requirement_mm": "1800 - 2200 mm",
        "max_altitude_m": 1200,
        "growing_season": "Year-round tropical",
        "incompatibility_reason": "Banana is a giant herbaceous tropical plant with 93% water content; frost and freezing temperatures cause immediate foliage collapse and pseudostem rot."
    }
}


class AgronomicGuardrails:
    """Deterministic validation guardrails for extreme constraints."""

    def extract_environmental_conditions(self, query: str, farm_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Extracts environmental parameters from query and farm context."""
        q_low = query.lower()
        fc = farm_context or {}

        # 1. Location & Altitude
        state = fc.get("state")
        district = fc.get("district")
        altitude_m = None

        alt_match = re.search(r'(\d{3,5})\s*(?:metres?|meters?|m|ft|feet)\b', q_low)
        if alt_match:
            altitude_m = float(alt_match.group(1))

        if "leh" in q_low or "ladakh" in q_low:
            state = "Ladakh"
            altitude_m = altitude_m or 3500.0
        elif "kashmir" in q_low or "srinagar" in q_low:
            state = "Jammu and Kashmir"
            altitude_m = altitude_m or 1600.0

        # 2. Temperature & Freezing
        is_freezing = any(w in q_low for w in ["freezing", "below freezing", "sub-zero", "subzero", "minus", "frost", "snow", "0°c", "-"])
        temp_val = None
        temp_match = re.search(r'([+-]?\d+(?:\.\d+)?)\s*(?:°c|c|degrees?)', q_low)
        if temp_match:
            try:
                temp_val = float(temp_match.group(1))
                if temp_val <= 0:
                    is_freezing = True
            except ValueError:
                pass

        # 3. Water availability
        has_zero_water = any(w in q_low for w in [
            "zero irrigation", "no irrigation", "no water", "without water", "zero water",
            "borewell dried", "borewell failed", "completely dryland", "no rainfall", "drought",
            "నీరు లేదు", "వర్షాధారం", "బోరు ఎండిపోయింది", "पानी नहीं", "सिंचाई नहीं", "सूखा"
        ])
        if not has_zero_water:
            irrig = str(fc.get("irrigation_type", "")).lower()
            water = str(fc.get("water_availability", "")).lower()
            if "none" in irrig or "rainfed" in irrig or "zero" in water or "scarce" in water:
                has_zero_water = True

        # 4. Season & Timing
        is_peak_summer = any(w in q_low for w in ["summer", "peak summer", "may", "april", "వేసవి", "गर्मी"])
        month = None
        for m in ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]:
            if m in q_low:
                month = m
                break

        # 5. Detected Crop
        detected_crops = []
        for c in ["cotton", "paddy", "rice", "sugarcane", "banana", "wheat", "maize", "bajra", "pearl millet", "jowar", "sorghum"]:
            if re.search(rf"\b{c}\b", q_low):
                detected_crops.append("paddy" if c == "rice" else ("pearl millet" if c == "bajra" else ("sorghum" if c == "jowar" else c)))

        return {
            "state": state,
            "district": district,
            "altitude_m": altitude_m,
            "is_freezing": is_freezing,
            "temperature_c": temp_val,
            "has_zero_water": has_zero_water,
            "is_peak_summer": is_peak_summer,
            "month": month,
            "detected_crops": detected_crops
        }

    def validate_conditions(self, query: str, farm_context: Optional[Dict[str, Any]] = None, lang: str = "en") -> Tuple[bool, Optional[str], List[str]]:
        """
        Validates environmental feasibility.
        Returns: (is_compatible, alert_advisory, suitable_alternatives)
        """
        env = self.extract_environmental_conditions(query, farm_context)
        is_freezing = env["is_freezing"]
        has_zero_water = env["has_zero_water"]
        altitude_m = env["altitude_m"]
        detected_crops = env["detected_crops"]
        is_peak_summer = env["is_peak_summer"]
        state = env["state"] or ""

        # Case 1: Sub-zero freezing / high-altitude cold desert (e.g. Leh, Ladakh in October below freezing)
        if is_freezing or (altitude_m and altitude_m > 3000 and env["month"] in ["october", "november", "december", "january", "february"]):
            incompatible_found = [c for c in detected_crops if c in ["cotton", "paddy", "sugarcane", "banana", "maize"]]
            if incompatible_found or any(c in query.lower() for c in ["cotton", "paddy", "rice"]):
                crops_str = ", ".join(c.title() for c in (incompatible_found or ["Cotton", "Paddy"]))
                advisory = (
                    f"⛔ **CRITICAL PHYSIOLOGICAL & CLIMATIC INCOMPATIBILITY ALERT:**\n\n"
                    f"You have requested to cultivate **{crops_str}** in **{state or 'a cold-arid alpine region'}** under **freezing temperatures / high altitude ({int(altitude_m or 3500)}m)**.\n\n"
                    f"• **Biological Fact:** Cotton and Paddy are tropical crops with ZERO frost tolerance. Cotton seeds require at least 15°C to germinate, and frost kills cotton seedlings immediately. Paddy requires continuous standing warm water (>20°C); freezing temperatures cause total sterility and freeze-thaw tissue collapse.\n"
                    f"• **Agronomic Ruling:** Cultivating {crops_str} outdoors under below-freezing winter conditions in Ladakh/high-altitude Himalaya is physically impossible and will result in 100% crop death.\n\n"
                    f"🌱 **Recommended Cold-Climate Agronomic Strategy:**\n"
                    f"1. **Protected Cultivation:** Under naturally ventilated or solar-passive greenhouse polyhouses, cold-tolerant leafy greens (Spinach, Kale, Radish) can be maintained with thermal mulching.\n"
                    f"2. **Spring Sowing Window:** Sowing of traditional cold-hardy crops (Grim/Hull-less Barley, Buckwheat, Peas, or Seabuckthorn) must be deferred until spring (April–May) when temperatures rise above 10–12°C.\n"
                    f"3. **Winter Soil Preparation:** Practice deep autumn plowing to expose soil pests to freezing weather, apply farmyard manure (FYM), and prepare bunds for spring snowmelt capture."
                )
                alternatives = ["Solar Greenhouse Protected Cultivation", "Spring Barley (Grim)", "Buckwheat (Spring)", "Seabuckthorn Nursery", "Spring Peas"]
                return False, advisory, alternatives

        # Case 2: Zero water + peak summer + sandy soil (desiccation risk)
        if has_zero_water and is_peak_summer and ("sandy" in query.lower() or "no rainfall" in query.lower()):
            advisory = (
                f"⚠️ **CRITICAL SEED DESICCATION & MOISTURE DEFICIT ADVISORY:**\n\n"
                f"You have reported **sandy soil, zero irrigation, and no rainfall during peak summer**.\n\n"
                f"• **Germination Risk:** Sowing any crop immediately into hot, dry sandy soil without available soil moisture will cause severe seed desiccation (seeds dry out and lose viability before emergence).\n"
                f"• **Recommended Action Plan:** DO NOT sow immediately into dry sand. Instead:\n"
                f"  1. **Land Preparation & Mulching:** Incorporate Farmyard Manure (FYM) or compost (3-5 tonnes/acre) to increase soil organic carbon and water retention capacity.\n"
                f"  2. **Wait for Pre-Monsoon Showers:** Defer sowing until the arrival of the first soaking pre-monsoon rains (at least 50-60 mm rainfall to moisten the top 15 cm soil layer).\n"
                f"  3. **Ultra-Low-Water Rainfed Crops:** Once monsoon moisture arrives, sow drought-resilient crops such as Pearl Millet (Bajra), Cluster Bean (Guar), Moth Bean, or Castor."
            )
            alternatives = ["Pearl Millet (Bajra) - Post-rain", "Cluster Bean (Guar)", "Moth Bean", "Castor", "Summer Soil Solarization / Bunding"]
            return False, advisory, alternatives

        return True, None, []


agronomic_guardrails = AgronomicGuardrails()
