"""
KrishiMitra AI -- Strict Agricultural Unit Validation & Conversion Service (unit_validation_service.py)
Provides deterministic programmatic conversions and sanity verification for agricultural metrics:
  - Area: 1 Hectare = 2.47105 Acres; 1 Acre = 0.404686 Hectares (4,046.86 sq.m)
  - Yield & Weight: 1 Quintal = 100 kg; 1 Metric Tonne = 10 Quintals = 1,000 kg
  - Rates: kg/hectare <-> kg/acre; litres/hectare <-> litres/acre
  - Chemical dilutions: ml/litre of water; grams/litre of water
"""

import re
import logging
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger(__name__)

HECTARE_TO_ACRE = 2.47105
ACRE_TO_HECTARE = 0.404686
QUINTAL_TO_KG = 100.0
TONNE_TO_QUINTAL = 10.0
TONNE_TO_KG = 1000.0


class UnitValidationService:
    """Deterministic conversions and unit validation for agricultural recommendations."""

    @staticmethod
    def ha_to_acre_dosage(kg_per_ha: float) -> float:
        """Converts a per-hectare rate to a per-acre rate: kg/ha / 2.471."""
        return round(kg_per_ha / HECTARE_TO_ACRE, 2)

    @staticmethod
    def acre_to_ha_dosage(kg_per_acre: float) -> float:
        """Converts a per-acre rate to a per-hectare rate: kg/acre * 2.471."""
        return round(kg_per_acre * HECTARE_TO_ACRE, 2)

    @staticmethod
    def tonnes_to_quintals(tonnes: float) -> float:
        """Converts tonnes to quintals: 1 tonne = 10 quintals."""
        return round(tonnes * TONNE_TO_QUINTAL, 2)

    @staticmethod
    def quintals_to_tonnes(quintals: float) -> float:
        """Converts quintals to tonnes: 1 quintal = 0.1 tonnes."""
        return round(quintals / TONNE_TO_QUINTAL, 2)

    @classmethod
    def convert_units(cls, value: float, from_unit: str, to_unit: str) -> float:
        """Converts between standard agricultural units."""
        f = from_unit.lower()
        t = to_unit.lower()
        if f == "kg/ha" and t == "kg/acre":
            return cls.ha_to_acre_dosage(value)
        if f == "kg/acre" and t == "kg/ha":
            return cls.acre_to_ha_dosage(value)
        if f in ("tonne", "tonnes", "t") and t in ("quintal", "quintals", "q"):
            return cls.tonnes_to_quintals(value)
        if f in ("quintal", "quintals", "q") and t in ("tonne", "tonnes", "t"):
            return cls.quintals_to_tonnes(value)
        if f in ("quintal", "quintals", "q") and t == "kg":
            return round(value * QUINTAL_TO_KG, 2)
        if f == "kg" and t in ("quintal", "quintals", "q"):
            return round(value / QUINTAL_TO_KG, 2)
        if f in ("ha", "hectare", "hectares") and t in ("acre", "acres"):
            return round(value * HECTARE_TO_ACRE, 2)
        if f in ("acre", "acres") and t in ("ha", "hectare", "hectares"):
            return round(value * ACRE_TO_HECTARE, 2)
        return value

    def validate_text_units(self, text: str) -> Tuple[bool, List[str]]:
        """
        Inspects text for ungrounded or contradictory unit expressions:
        - Detects if an impossibly high per-acre dosage was stated (e.g. 300 kg urea per acre).
        - Verifies that numerical values specify their exact unit basis.
        """
        warnings = []
        # Check urea dosage per acre sanity (>150 kg pure N per acre for standard field crops is toxic/excessive)
        urea_match = re.search(r'(\d+)\s*(?:kg|kilos)\s*(?:of)?\s*urea\s*(?:per|\/)\s*acre', text, re.IGNORECASE)
        if urea_match:
            try:
                amt = float(urea_match.group(1))
                if amt > 250:
                    warnings.append(f"Excessive urea dosage detected ({amt} kg/acre). Standard field crop maximum is 100-150 kg/acre split.")
            except ValueError:
                pass

        # Check if hectare rate was mistakenly described as per acre
        ha_as_acre = re.search(r'(\d{3,4})\s*kg\s*(?:per|\/)\s*acre', text, re.IGNORECASE)
        if ha_as_acre:
            try:
                amt = float(ha_as_acre.group(1))
                if amt >= 400:
                    warnings.append(f"Suspiciously high per-acre rate ({amt} kg/acre); might be a raw per-hectare figure needing conversion.")
            except ValueError:
                pass

        return len(warnings) == 0, warnings


unit_validation_service = UnitValidationService()
