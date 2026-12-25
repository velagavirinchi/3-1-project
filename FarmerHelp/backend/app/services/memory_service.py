"""
Long-Term Agricultural Memory Service for KrishiMitra AI.
Extracts, scores, and injects user agricultural context from MongoDB.
"""

import re
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

from backend.app.core.mongodb import mongodb

logger = logging.getLogger(__name__)

GENERAL_INQUIRY_PATTERNS = [
    r"^what is (the )?(ideal|recommended|optimal|standard|normal)",
    r"^what are (the )?(symptoms|characteristics|types|varieties)",
    r"^explain (the )?(life cycle|process|concept|mechanism)",
    r"^define\b",
    r"^difference between\b",
    r"^how does\b",
    r"ideal soil ph for\b",
    r"recommended sowing time for\b",
    r"package of practices for\b",
]

PERSONAL_ADVICE_TRIGGERS = [
    r"\bmy\b", r"\bmine\b", r"\bi have\b", r"\bi cultivate\b", r"\bi grow\b",
    r"\bi use\b", r"\bfor me\b", r"\bwhich fertilizer should i\b",
    r"\bwhat should i (do|spray|apply|plant|sow|harvest)\b",
    r"\bhow much should i\b", r"\bcan i grow\b", r"\brecommend for my\b",
    r"\bనా\b", r"\bనేను\b", r"\bమేము\b", r"\bమేం\b", r"\bవేయాలి\b",
    r"\bमेरा\b", r"\bमेरी\b", r"\bमुझे\b", r"\bमैं\b", r"\bडालूं\b"
]


CONFIRMATION_REQUEST_PATTERNS = [
    r"\bremember\b", r"\bsave (my|this|the)\b", r"\bupdate my (farm|profile|details)\b",
    r"\bconfirm (my|this)\b", r"\bstore (my|this)\b", r"\bkeep this in my profile\b",
    r"\bగుర్తుంచుకో\b", r"\bసేవ్ చేయి\b", r"\bనమోదు చేయి\b", r"\bయాడ్ చేయి\b",
    r"\bयाद रखो\b", r"\bसेव करो\b", r"\bदर्ज करो\b", r"\bअपडेट करो\b"
]

HYPOTHETICAL_SCENARIO_PATTERNS = [
    r"\bhypothetical\b", r"\btesting\b", r"\bsuppose\b", r"\bassume\b",
    r"\bscenario\b", r"\bwhat if\b", r"\blet'?s say\b", r"\bfor example\b",
    r"\bimaginary\b", r"\bjust asking\b",
    r"\bఊహించుకోండి\b", r"\bఉదాహరణకు\b", r"\bఒకవేళ\b",
    r"\bमान लो\b", r"\bयदि\b", r"\bकाल्पनिक\b", r"\bउदाहरण के लिए\b"
]


class MemoryService:
    def is_explicit_confirmation_request(self, message: str) -> bool:
        """Determines if the farmer explicitly requests to save/remember their profile."""
        msg_low = message.lower()
        return any(re.search(p, msg_low, re.IGNORECASE) for p in CONFIRMATION_REQUEST_PATTERNS)

    def is_hypothetical_or_scenario(self, message: str) -> bool:
        """Determines if the farmer is presenting a hypothetical test or temporary scenario."""
        msg_low = message.lower()
        return any(re.search(p, msg_low, re.IGNORECASE) for p in HYPOTHETICAL_SCENARIO_PATTERNS)

    def is_general_agronomic_query(self, query: str, category: Optional[str] = None) -> bool:
        """Determines if query is general science/agronomy vs personalized advice."""
        q_clean = query.strip().lower()

        # If user explicitly uses first-person pronouns, it is personal
        for p in PERSONAL_ADVICE_TRIGGERS:
            if re.search(p, q_clean, re.IGNORECASE):
                return False

        # If matches general question structure
        for p in GENERAL_INQUIRY_PATTERNS:
            if re.search(p, q_clean, re.IGNORECASE):
                return True

        if category in ["CROP_FACT", "GENERAL_KNOWLEDGE"]:
            return True

        return False

    def extract_agricultural_facts(self, message: str, entities: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Extracts structured agricultural facts with distinction between user-provided and inferred."""
        facts: List[Dict[str, Any]] = []
        msg_lower = message.lower()
        ent = entities or {}

        # 1. Crops Cultivated
        crop_match = re.search(r'(?:cultivate|grow|plant|farming|harvest|crop is|పండిస్తున్నాను|సాగు|బోते हैं|फसल)\s+([a-zA-Z\s]+)', msg_lower)
        if crop_match:
            c_name = crop_match.group(1).split()[0].title()
            if len(c_name) > 2 and c_name not in ["My", "A", "The", "In", "Some"]:
                facts.append({"category": "crop", "fact_key": "cultivated_crop", "fact_value": c_name, "source_type": "user_provided", "confidence": 1.0})
        elif ent.get("crop_mentions"):
            for c in ent["crop_mentions"][:1]:
                facts.append({"category": "crop", "fact_key": "cultivated_crop", "fact_value": c.title(), "source_type": "inferred", "confidence": 0.8})

        # 2. Soil Type
        soil_keywords = {
            "black cotton": "Black Cotton Soil", "black soil": "Black Soil",
            "red sandy loam": "Red Sandy Loam", "red loam": "Red Loam", "red soil": "Red Soil",
            "alluvial": "Alluvial Soil", "laterite": "Laterite Soil", "clay": "Clay Loam Soil",
            "sandy loam": "Sandy Loam", "sandy": "Sandy Soil",
            "నల్లరేగడి": "Black Soil", "ఎర్ర నేల": "Red Soil", "काली मिट्टी": "Black Soil", "लाल मिट्टी": "Red Soil"
        }
        for k, v in soil_keywords.items():
            if k in msg_lower:
                facts.append({"category": "soil", "fact_key": "soil_type", "fact_value": v, "source_type": "user_provided", "confidence": 1.0})
                break

        # 3. Irrigation Method
        irrig_keywords = {
            "drip irrigation": "Drip Irrigation", "drip": "Drip Irrigation",
            "sprinkler": "Sprinkler Irrigation", "borewell": "Borewell",
            "canal": "Canal Irrigation", "rainfed": "Rainfed", "well": "Open Well",
            "బిందు సేద్యం": "Drip Irrigation", "డ్రిప్": "Drip Irrigation", "ड्रिप": "Drip Irrigation"
        }
        for k, v in irrig_keywords.items():
            if k in msg_lower:
                facts.append({"category": "irrigation", "fact_key": "irrigation_method", "fact_value": v, "source_type": "user_provided", "confidence": 1.0})
                break

        # 4. Farm Size
        size_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:acres?|acre|ఎకరాలు|एकड़)', msg_lower)
        if size_match:
            facts.append({"category": "farm_size", "fact_key": "farm_size_acres", "fact_value": float(size_match.group(1)), "source_type": "user_provided", "confidence": 1.0})

        # 5. Farming Preference
        if any(w in msg_lower for w in ["organic", "natural farming", "zbnf", "సేంద్రీయ", "जैविक"]):
            facts.append({"category": "preference", "fact_key": "farming_practice", "fact_value": "Organic / Natural Farming", "source_type": "user_provided", "confidence": 1.0})

        # 6. Disease / Pest Occurrence
        disease_match = re.search(r'(yellow leaves|yellowing|brown spots|leaf curl|blast|wilt|stem borer|bollworm|aphids|thrips|మచ్చలు|తెగులు|పురుగు|धब्बे|कीट)', msg_lower)
        if disease_match and any(w in msg_lower for w in ["my", "in my", "have", "seen", "attacked", "ఉంది", "వచ్చింది", "लगा है"]):
            facts.append({"category": "disease", "fact_key": "reported_issue", "fact_value": disease_match.group(1).title(), "source_type": "user_provided", "confidence": 0.9})

        # 7. Location explicitly provided in message
        if ent.get("district"):
            loc_val = {"district": ent["district"]}
            if ent.get("state"):
                loc_val["state"] = ent["state"]
            facts.append({"category": "location", "fact_key": "farm_location", "fact_value": loc_val, "source_type": "user_provided", "confidence": 1.0})

        return facts

    async def save_turn_memories(
        self,
        user_id: str,
        conversation_id: str,
        message: str,
        entities: Optional[Dict[str, Any]] = None,
        generation_success: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Three-Layer Memory Architecture:
        1. Failed Generation Protection: Never save memory if answer generation failed.
        2. Explicit Confirmation Gate: Only save to permanent 'farmers' / 'user_memories' if user explicitly asked to save/remember their profile.
        3. Temporary Scenario Isolation: Save all conversational/hypothetical/scenario facts strictly to 'farm_scenarios' scoped to conversation_id.
        """
        if not user_id or user_id == "anonymous":
            return []

        # Failed Generation Protection
        if not generation_success:
            logger.info("Generation failed: Aborting memory persistence to protect profile integrity.")
            return []

        facts = self.extract_agricultural_facts(message, entities)
        if not facts:
            return []

        is_explicit = self.is_explicit_confirmation_request(message)
        is_hypothetical = self.is_hypothetical_or_scenario(message)

        saved = []
        if is_explicit and not is_hypothetical:
            # Layer A: Permanent Farmer Profile
            profile_dict = {}
            for f in facts:
                profile_dict[f["fact_key"]] = f["fact_value"]
                try:
                    res = await mongodb.upsert_user_memory(
                        user_id=user_id,
                        category=f["category"],
                        fact_key=f["fact_key"],
                        fact_value=f["fact_value"],
                        source_type="explicit_confirmation",
                        confidence=1.0,
                        conversation_id=conversation_id
                    )
                    saved.append(res)
                    logger.info(f"Saved confirmed permanent memory for user {user_id}: {f['fact_key']} = {f['fact_value']}")
                except Exception as e:
                    logger.warning(f"Failed to upsert permanent memory: {e}")
            if profile_dict:
                await mongodb.save_confirmed_farmer(user_id, profile_dict)
        else:
            # Layer B: Session-Scoped Scenario (Never contaminates permanent profile)
            scenario_dict = {}
            for f in facts:
                scenario_dict[f["fact_key"]] = f["fact_value"]
            if scenario_dict:
                await mongodb.save_session_scenario(conversation_id, user_id, scenario_dict)
                logger.info(f"Saved session-scoped temporary scenario for {conversation_id}: {scenario_dict}")

        return saved

    async def retrieve_relevant_memories(
        self,
        user_id: str,
        query: str,
        category: Optional[str] = None,
        conversation_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieves user memories using strict priority:
        1. Current query conditions.
        2. Current conversation's temporary farm_scenario (if any).
        3. Confirmed permanent farmer profile.
        4. General query gating: returns empty list for universal agronomic questions.
        """
        if not user_id or user_id == "anonymous":
            return []

        # Gate Check: Never inject personal memory into general universal queries
        if self.is_general_agronomic_query(query, category):
            logger.info(f"Query '{query}' classified as GENERAL — personal memory gated.")
            return []

        q_low = query.lower()
        scored_memories = []

        # Priority 2: Check active conversation's temporary scenario first
        if conversation_id:
            scenario_doc = await mongodb.get_session_scenario(conversation_id, user_id)
            if scenario_doc and "scenario_facts" in scenario_doc:
                for k, v in scenario_doc["scenario_facts"].items():
                    scored_memories.append({
                        "category": "scenario",
                        "fact_key": k,
                        "fact_value": v,
                        "source_type": "current_session_scenario",
                        "relevance_score": 1.0
                    })

        # Priority 3: Confirmed permanent farmer profile
        confirmed_profile = await mongodb.get_confirmed_farmer(user_id)
        if confirmed_profile and "confirmed_profile" in confirmed_profile:
            scenario_keys = {m["fact_key"] for m in scored_memories}
            for k, v in confirmed_profile["confirmed_profile"].items():
                if k not in scenario_keys:
                    scored_memories.append({
                        "category": "profile",
                        "fact_key": k,
                        "fact_value": v,
                        "source_type": "confirmed_permanent_profile",
                        "relevance_score": 0.9
                    })

        # Legacy confirmed user_memories fallback if no confirmed profile document
        if not confirmed_profile:
            all_memories = await mongodb.get_user_memories(user_id)
            scenario_keys = {m["fact_key"] for m in scored_memories}
            for m in all_memories:
                key = m.get("fact_key")
                if key not in scenario_keys:
                    cat = m.get("category")
                    val = str(m.get("fact_value", "")).lower()
                    score = 0.7
                    if any(w in q_low for w in ["fertilizer", "urea", "dap", "npk"]):
                        if cat in ["crop", "soil", "irrigation", "farm_size"]:
                            score = 0.95
                    elif any(w in q_low for w in ["water", "irrigation"]):
                        if cat in ["irrigation", "soil", "crop"]:
                            score = 0.95
                    elif any(w in q_low for w in ["which crop", "recommend", "suitable"]):
                        if cat in ["soil", "location", "irrigation", "farm_size"]:
                            score = 0.9
                    if score >= 0.7:
                        scored_memories.append({**m, "relevance_score": score})

        scored_memories.sort(key=lambda x: x["relevance_score"], reverse=True)
        return scored_memories[:6]

    def format_memories_for_prompt(self, memories: List[Dict[str, Any]]) -> str:
        """Formats scored memories into context injection block."""
        if not memories:
            return ""

        lines = ["RELEVANT USER MEMORY & FARM HISTORY (From past conversations):"]
        for m in memories:
            k = m.get("fact_key", "").replace("_", " ").title()
            v = m.get("fact_value")
            if isinstance(v, dict):
                v_str = ", ".join(f"{dk}: {dv}" for dk, dv in v.items() if dv)
            else:
                v_str = str(v)
            src = m.get("source_type", "user_provided")
            lines.append(f"  • {k}: {v_str} ({src})")

        lines.append("Instructions: Ground your response using this user context where applicable. Do not contradict or re-ask for these details.")
        return "\n".join(lines)


memory_service = MemoryService()
