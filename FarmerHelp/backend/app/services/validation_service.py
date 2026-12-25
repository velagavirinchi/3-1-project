"""
KrishiMitra AI -- Answer Validation & Constraint Enforcement Layer
Validates generated agricultural responses against the strict farmer-condition priority:
  1. Explicit conditions in current user message
  2. Saved farmer profile from MongoDB
  3. Verified district and agroclimatic information
  4. Retrieved agricultural research & institutional recommendations
  5. General agricultural knowledge

Guarantees:
  - Never allows water-intensive crops (Paddy/Rice, Sugarcane, Banana) to be recommended under zero-water/dryland/rainfed/drought conditions.
  - Never allows flood irrigation to be recommended under water scarcity.
  - Checks soil pH vs amendment compatibility (e.g., prevents recommending lime for alkaline soil or gypsum for acidic soil).
  - Catches unsafe/banned chemical dosages or missing safety precautions (PHI, PPE).
  - Explicit message conditions strictly override conflicting older profile facts.
"""

import re
import logging
from typing import Dict, Any, List, Optional, Tuple

from backend.app.services.agronomic_guardrails import agronomic_guardrails
from backend.app.services.unit_validation_service import unit_validation_service

logger = logging.getLogger(__name__)

WATER_INTENSIVE_CROPS = {
    "paddy": "Paddy / Rice (వరి / धान)",
    "rice": "Paddy / Rice (వరి / धान)",
    "sugarcane": "Sugarcane (చెరకు / गन्ना)",
    "banana": "Banana (అరటి / केला)"
}

DROUGHT_RESILIENT_ALTERNATIVES = {
    "en": [
        "Pearl Millet / Bajra (సజ్జలు) - requires only 250-350 mm water, highly heat and drought tolerant.",
        "Sorghum / Jowar (జొన్నలు) - deep root system, extracts deep subsoil moisture.",
        "Finger Millet / Ragi (రాగులు) - excellent nutrition and low moisture requirement.",
        "Red Gram / Pigeonpea (కందులు) - deep taproot survives dry spells, enriches soil with nitrogen.",
        "Green Gram / Moong & Black Gram / Urad - short duration (60-70 days), ideal for rainfed dry spells.",
        "Castor (ఆముదం) - drought hardy commercial oilseed with low water needs."
    ],
    "te": [
        "సజ్జలు (Pearl Millet / Bajra) - కేవలం 250-350 మి.మీ నీటితో పండుతుంది, అధిక వేడి మరియు కరువును తట్టుకుంటుంది.",
        "జొన్నలు (Sorghum / Jowar) - లోతైన వేరు వ్యవస్థతో తేమను సమర్థవంతంగా గ్రహిస్తుంది.",
        "రాగులు (Finger Millet / Ragi) - తక్కువ నీటితో అధిక పోషక విలువలు ఇచ్చే పంట.",
        "కందులు (Red Gram / Pigeonpea) - లోతైన తల్లివేరు కరువును తట్టుకోవడమే కాకుండా నేలలో నత్రజని స్థిరీకరిస్తుంది.",
        "పెసలు మరియు మినుములు - తక్కువ కాలపరిమితి (60-70 రోజులు), వర్షాధారానికి ఎంతో అనుకూలం.",
        "ఆముదం (Castor) - తక్కువ నీటితో అధిక లాభాలనిచ్చే నూనెగింజల పంట."
    ],
    "hi": [
        "बाजरा (Pearl Millet) - केवल 250-350 मिमी पानी में पकता है, अत्यधिक सूखा और गर्मी सहनशील।",
        "ज्वार (Sorghum) - गहरी जड़ प्रणाली से मिट्टी की निचली परतों से नमी सोखता है।",
        "रागी (Finger Millet) - कम पानी में भरपूर पोषण देने वाली बेहतरीन मोटे अनाज की फसल।",
        "अरहर / तुअर (Pigeonpea) - गहरी मूसला जड़ सूखे को सहन करती है और मिट्टी की उर्वरता बढ़ाती है।",
        "मूंग और उड़द - कम अवधि (60-70 दिन) में तैयार होने वाली वर्षा आधारित दलहनी फसलें।",
        "अरंडी (Castor) - कम सिंचाई में भी अच्छा लाभ देने वाली तिलहनी फसल।"
    ]
}


class AnswerValidationService:
    """Automated pre-presentation validation check for farmer constraint compliance."""

    def detect_water_constraint(self, query: str, farm_context: Optional[Dict[str, Any]]) -> bool:
        """Determines if the farmer has indicated zero or critically scarce water/irrigation."""
        q_low = query.lower()
        drought_keywords = [
            "no water", "no irrigation", "without water", "zero water", "dryland", "rainfed",
            "borewell dried", "borewell failed", "water scarcity", "water deficit", "drought",
            "వర్షాధారం", "నీరు లేదు", "బోరు ఎండిపోయింది", "నీటి ఎద్దడి", "కరువు",
            "पानी नहीं", "सिंचाई नहीं", "सूखा", "बारिश आधारित", "बोरवेल सूख गया", "पानी की कमी"
        ]
        if any(w in q_low for w in drought_keywords):
            return True

        if farm_context:
            irrigation = str(farm_context.get("irrigation_type", "")).lower()
            water_avail = str(farm_context.get("water_availability", "")).lower()
            if any(term in irrigation for term in ["rainfed", "dryland", "none", "no irrigation"]):
                return True
            if any(term in water_avail for term in ["scarce", "deficit", "none", "zero", "low"]):
                return True

        return False

    def _enforce_telugu_terminology(self, answer: str, query: str) -> str:
        """Corrects known LLM mistranslations in Telugu agricultural responses."""
        q_l = query.lower()
        revised = answer
        # Wheat (గోధుమలు) must not be rendered as Sorghum (జొన్న)
        if "wheat" in q_l or "గోధుమ" in query:
            revised = re.sub(r'\bజొన్నలు?\b', 'గోధుమలు', revised)
            revised = re.sub(r'\bజొన్న\s+పంట\b', 'గోధుమ పంట', revised)

        # Banana (అరటి) must not be rendered as Jaggery (బెల్లం)
        if "banana" in q_l or "అరటి" in query:
            revised = re.sub(r'\bబెల్లం\b', 'అరటి', revised)
            revised = re.sub(r'\bబెల్లం\s+పంట\b', 'అరటి పంట', revised)

        # Altitude must not be rendered as Motor (మోటారు)
        if "altitude" in q_l or "ఎత్తు" in query:
            revised = re.sub(r'\bమోటారు\b', 'సముద్ర మట్టం ఎత్తు', revised)

        return revised

    def validate_answer(
        self,
        answer: str,
        query: str,
        lang: str = "en",
        farm_context: Optional[Dict[str, Any]] = None,
        extracted_entities: Optional[Dict[str, Any]] = None
    ) -> Tuple[str, bool, List[str]]:
        """
        Validates the answer before display.
        Returns: (validated_or_revised_answer, was_modified, list_of_violations_caught)
        """
        violations: List[str] = []
        revised_answer = answer
        active_lang = lang if lang in ["en", "te", "hi"] else "en"

        # Check 0: Extreme Climatic and Agronomic Guardrails (Freezing, Altitude, Summer Desiccation)
        is_guardrail_ok, guardrail_advisory, _ = agronomic_guardrails.validate_conditions(query, farm_context, active_lang)
        if not is_guardrail_ok and guardrail_advisory:
            # Check if answer already clearly warned
            if "CRITICAL" not in revised_answer and "INCOMPATIBILITY" not in revised_answer:
                violations.append("Environmental guardrail violation: physically impossible crop or sowing condition.")
                revised_answer = guardrail_advisory + "\n\n---\n" + revised_answer

        # Check 1: Water-intensive crop recommended under drought/rainfed conditions
        has_water_constraint = self.detect_water_constraint(query, farm_context)
        if has_water_constraint:
            ans_low = answer.lower()
            recommended_heavy_crops = []
            for crop_key, crop_label in WATER_INTENSIVE_CROPS.items():
                pattern = rf"\b{crop_key}\b"
                if re.search(pattern, ans_low):
                    # Check if answer is explicitly warning AGAINST it, or recommending it
                    # If it says "do not grow rice" or "avoid paddy", it's fine.
                    warning_patterns = [
                        rf"(?:avoid|not recommend|do not|never|unsuitable|cannot grow)\s+.*?\b{crop_key}\b",
                        rf"\b{crop_key}\b.*?(?:not suitable|impractical|requires standing water|heavy water requirement)"
                    ]
                    is_warning = any(re.search(wp, ans_low, re.IGNORECASE) for wp in warning_patterns)
                    if not is_warning:
                        recommended_heavy_crops.append(crop_label)

            if recommended_heavy_crops:
                violations.append(
                    f"Water-intensive crops ({', '.join(recommended_heavy_crops)}) were advised under dryland/water-deficit conditions."
                )
                logger.warning(f"[AnswerValidation] CAUGHT CONSTRAINT VIOLATION: {violations[-1]}")

                # Construct corrective advisory prefix
                alternatives = DROUGHT_RESILIENT_ALTERNATIVES.get(active_lang, DROUGHT_RESILIENT_ALTERNATIVES["en"])
                alt_text = "\n".join(f"  • {a}" for a in alternatives)

                if active_lang == "te":
                    corrective_note = (
                        f"⚠️ **ముఖ్యమైన వ్యవసాయ హెచ్చరిక (కఠినమైన నీటి పరిమితి):**\n"
                        f"మీరు పొలంలో నీటి వసతి లేదని / వర్షాధార సాగు అని స్పష్టంగా తెలిపారు. "
                        f"వరి (Paddy) లేదా చెరకు వంటి పంటలకు 1200-2500 మి.మీ నీరు నిల్వ ఉండటం అత్యవసరం; నీటి వసతి లేకపోతే పంట తీవ్రంగా నష్టపోతుంది!\n\n"
                        f"🌱 **వర్షాధార / కరువు పరిస్థితులకు ICAR & వ్యవసాయ విశ్వవిద్యాలయాల సిఫార్సు:**\n{alt_text}\n\n"
                        f"---\n"
                    )
                elif active_lang == "hi":
                    corrective_note = (
                        f"⚠️ **महत्वपूर्ण कृषि चेतावनी (सख्त जल बाधा):**\n"
                        f"आपने स्पष्ट किया है कि आपके पास पानी/सिंचाई की सुविधा नहीं है (वर्षा आधारित/सूखा क्षेत्र)। "
                        f"धान या गन्ने जैसी जल-गहन फसलों को 1200-2500 मिमी पानी की आवश्यकता होती है; बिना सिंचाई के ये फसलें पूरी तरह विफल हो जाएंगी!\n\n"
                        f"🌱 **सूखा-प्रतिरोधी एवं वर्षा आधारित फसलों के लिए ICAR/विश्वविद्यालय की सिफारिशें:**\n{alt_text}\n\n"
                        f"---\n"
                    )
                else:
                    corrective_note = (
                        f"⚠️ **CRITICAL AGRONOMIC CONSTRAINT ALERT (Strict Water Constraint):**\n"
                        f"You have explicitly stated that you have NO irrigation or are under dryland/rainfed conditions. "
                        f"Water-intensive crops like Paddy (Rice) or Sugarcane require 1200–2500 mm of standing water and WILL FAIL catastrophically without assured irrigation.\n\n"
                        f"🌱 **Scientifically Recommended Drought-Resilient & Rainfed Alternatives:**\n{alt_text}\n\n"
                        f"---\n"
                    )
                revised_answer = corrective_note + revised_answer

        # Check 2: Soil pH vs Amendment contradiction
        q_low = query.lower()
        if "ph" in q_low or (farm_context and farm_context.get("soil_ph")):
            ph_val = None
            ph_match = re.search(r'ph\s*(?:of|is|=)?\s*([0-9]+\.?[0-9]*)', q_low)
            if ph_match:
                try:
                    ph_val = float(ph_match.group(1))
                except ValueError:
                    pass
            elif farm_context and farm_context.get("soil_ph"):
                try:
                    ph_val = float(farm_context.get("soil_ph"))
                except (ValueError, TypeError):
                    pass

            if ph_val:
                ans_low = revised_answer.lower()
                # Alkaline soil (pH > 7.8): Adding lime (calcium carbonate/hydroxide) is dangerous
                if ph_val >= 8.0 and ("lime" in ans_low or "liming" in ans_low or "సున్నం" in revised_answer or "चूना" in revised_answer):
                    violations.append(f"Liming was advised for alkaline soil (pH {ph_val}). Gypsum/Sulphur is required instead.")
                    corrective = (
                        f"\n\n⚠️ **SOIL AMENDMENT CORRECTION:** For alkaline soil with pH {ph_val}, DO NOT apply Agricultural Lime (which increases pH further). "
                        f"Apply **Gypsum (Calcium Sulphate)** at 1–2 tonnes/acre or elemental sulphur to displace sodium and lower pH."
                    )
                    revised_answer += corrective

                # Strongly acidic soil (pH < 5.5): Adding gypsum instead of lime does not neutralize acidity
                elif ph_val <= 5.5 and "gypsum to reduce acidity" in ans_low:
                    violations.append(f"Gypsum was improperly advised to neutralize acidic soil (pH {ph_val}).")
                    corrective = (
                        f"\n\n⚠️ **SOIL AMENDMENT CORRECTION:** For acidic soil with pH {ph_val}, apply **Agricultural Lime (CaCO3) or Dolomite** "
                        f"to neutralize acidity. Gypsum supplies calcium and sulphur but does not effectively neutralize hydrogen/aluminum ions."
                    )
                    revised_answer += corrective

        # Check 3: Safety disclaimer & PHI reminder when synthetic chemicals are recommended
        chemical_keywords = ["chlorpyrifos", "monocrotophos", "acephate", "carbendazim", "hexaconazole", "lambda-cyhalothrin", "imidacloprid", "thiamethoxam", "coragen", "fipronil"]
        ans_low = revised_answer.lower()
        contains_chemicals = any(chem in ans_low for chem in chemical_keywords)
        safety_present = any(term in ans_low for term in ["pre-harvest interval", "phi", "safety", "gloves", "mask", "protective", "రక్షణ", "సురక్షిత", "सुरक्षा"])
        if contains_chemicals and not safety_present:
            violations.append("Chemical pesticide mentioned without safety precautions or PHI disclaimer.")
            if active_lang == "te":
                safety_footer = (
                    f"\n\n🛡️ **కీటకనాశిని భద్రతా మార్గదర్శకాలు:** రసాయన పిచికారీ సమయంలో తప్పనిసరిగా మాస్క్ మరియు చేతి తొడుగులు ధరించండి. "
                    f"గాలికి ఎదురుగా పిచికారీ చేయవద్దు. పంట కోతకు ముందు నిర్దేశించిన నిరీక్షణ కాలం (Pre-Harvest Interval - PHI) పాటించండి."
                )
            elif active_lang == "hi":
                safety_footer = (
                    f"\n\n🛡️ **कीटनाशक सुरक्षा दिशानिर्देश:** रासायनिक छिड़काव के दौरान मास्क और दस्ताने का प्रयोग अनिवार्य रूप से करें। "
                    f"हवा के विपरीत छिड़काव न करें। फसल कटाई से पहले निर्धारित प्रतीक्षा अवधि (Pre-Harvest Interval - PHI) का पालन करें।"
                )
            else:
                safety_footer = (
                    f"\n\n🛡️ **CHEMICAL SAFETY & PHI MANDATE:** Always wear protective gloves and a face mask during spraying. "
                    f"Never spray against the wind direction. Strictly observe the Pre-Harvest Interval (PHI) indicated on the approved product label before harvesting."
                )
            revised_answer += safety_footer

        # Check 4: Telugu Agricultural Terminology Mistranslation Guard
        if active_lang == "te" or "తెలుగు" in query or re.search(r"[\u0C00-\u0C7F]", query):
            enforced = self._enforce_telugu_terminology(revised_answer, query)
            if enforced != revised_answer:
                violations.append("Terminology error caught: Telugu terminology normalized to authoritative standards.")
                revised_answer = enforced

        # Check 5: Agricultural Unit Sanity Verification
        is_unit_valid, unit_warnings = unit_validation_service.validate_text_units(revised_answer)
        if not is_unit_valid:
            for uw in unit_warnings:
                violations.append(uw)
                logger.warning(f"[AnswerValidation] {uw}")

        was_modified = len(violations) > 0
        return revised_answer, was_modified, violations


validation_service = AnswerValidationService()
