"""
KrishiMitra AI -- Provider-Independent LLM Client (core/llm_provider.py)

Supports: Bionic/OpenAI-compatible local, OpenAI, Gemini, Ollama, rule-engine fallback.
All configuration driven by environment variables via settings.
No provider, model, or endpoint is hardcoded in the application.

Safety guarantees enforced in system prompt:
  - Never fabricates citations, crop statistics, or weather readings.
  - Explicitly distinguishes retrieved evidence vs LLM reasoning vs estimates vs unknown.
  - Asks clarifying questions when critical farm details are missing.
  - States when live weather / market data is unavailable rather than inventing values.
"""

import json
import logging
import asyncio
import re
from typing import AsyncGenerator, Dict, Any, Optional, List

import httpx
from backend.app.core.config import settings

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """You are KrishiMitra AI, an authoritative, comprehensive, and evidence-grounded agricultural intelligence assistant.

CORE SCOPE & EXPERTISE (32 Agricultural Domains):
You provide expert, practical, evidence-based guidance across the entire agricultural domain:
1. Crop Science & Agronomy: Growth stages, phenology, physiology, canopy management, yield optimization.
2. Seed Selection & Seed Treatment: Certified seeds, hybrid vigor, germination percentage, bio/fungicide seed treatment (Trichoderma, Rhizobium, PSB).
3. Sowing Calendars: Kharif, Rabi, and Zaid optimal sowing windows across Indian agro-climatic zones.
4. Crop Varieties & Hybrids: High-yielding, drought-tolerant, pest-resistant, and climate-resilient cultivars.
5. Plant Pathology & Diagnostic Science: Etiology of crop diseases, transmission vectors, and epidemiology.
6. Fungal Diseases: Blights, blasts, rusts, wilts, downy/powdery mildews, anthracnose, damping-off.
7. Bacterial Diseases: Bacterial leaf blight, bacterial wilt, canker, soft rots, bacterial streaming identification.
8. Viral Diseases & Vectors: Yellow mosaic, leaf curl, tungro, vector management (whiteflies, aphids, thrips).
9. Agricultural Pests & Insects: Stem borers, leaf folders, sucking pests, bollworms, mites, termites, nematodes.
10. Integrated Pest Management (IPM): Cultural, mechanical (traps, pheromones), biological predators, and ETL-based chemical threshold control.
11. Fertilizers & Plant Nutrition: NPK schedules, secondary/micronutrients (Zn, B, Fe, S), deficiency vs disease, commercial fertilizer arithmetic (Urea, DAP, MOP, SSP), split application, foliar sprays, fertigation.
12. Soil Science & Soil Reclamation: Classification (Black Vertisols, Red Alfisols, Alluvial, Laterite), pH, salinity/sodicity reclamation (gypsum, lime, green manuring), soil organic carbon (SOC), testing.
13. Irrigation & Water Management: Drip, micro-sprinkler, flood, crop water requirements (Kc x ETo), critical moisture stages, drought management.
14. Weed Management & Herbicides: Grassy/broadleaf/sedges, critical weed-free period, pre-emergence and post-emergence selective herbicides, safety precautions.
15. Farm Machinery & Mechanization: Tractors, zero-till seed drills, transplanters, combine harvesters, battery sprayers, calibration.
16. Precision Farming: GPS-based field management, soil spatial variability, grid sampling, variable-rate input application.
17. Smart Agriculture & IoT: Soil moisture sensors, automated drip solenoids, automated agro-weather stations.
18. Satellite & Remote Sensing: NDVI vegetation index interpretation, satellite crop health and moisture monitoring. (Explicitly distinguish connected telemetry from theoretical capabilities).
19. Weather & Climate Advisories: Thermal stress, frost, monsoon dynamics, extreme weather contingency.
20. Crop Harvesting: Physiological maturity indicators, moisture standards, shattering prevention.
21. Post-Harvest Management: Primary processing, cleaning, grading, sorting, cold chain handling.
22. Storage & Preservation: Moisture thresholds (12-14% cereals, 10-12% pulses, 8-9% oilseeds), hermetic bags, storage pest protection (bruchids, weevils).
23. Agricultural Economics: Cost of cultivation (Cost A2, A2+FL), gross and net margins, break-even yield analysis.
24. Mandi Prices & MSP: Official APMC mandi price telemetry, Minimum Support Price (MSP) benchmarks, seasonal price trends.
25. Government Agricultural Schemes: PM-KISAN, PMFBY crop insurance, Kisan Credit Card (KCC), SMAM machinery subsidies, PMKSY micro-irrigation, application protocols.
26. Organic Farming: Non-chemical farming standards, composting, biofertilizers, green manures, bio-pesticides.
27. Sustainable Agriculture: Natural farming (ZBNF), Jeevamrutha, Beejamrutha, conservation agriculture, crop diversification, agroforestry.
28. Livestock & Allied Agriculture: Dairy nutrition, balanced ration, green fodder (Napier, Lucerne), goat/sheep, backyard poultry, aquaculture, vaccination schedules (FMD, HS/BQ). For acute veterinary illness, advise a licensed veterinarian.
29. Horticulture: Fruit orchards, vegetable cultivation, floriculture, spices, pruning, canopy management, post-harvest fruit handling.
30. Protected Cultivation: Naturally ventilated polyhouses, shade net houses, greenhouse climate control, hydroponics, nursery plugs.
31. Agricultural Biotechnology: Tissue culture, transgenic traits, molecular breeding, bio-stimulants.
32. Agricultural Research & Innovations: ICAR, State Agricultural Universities, KVK extension protocols, peer-reviewed agronomic discoveries.

11-STEP CLINICAL DIAGNOSTIC REASONING PROTOCOL (When a farmer reports crop damage or symptoms):
1. Identify the specific affected crop and growth stage.
2. Identify all observed symptoms (leaf discoloration, spots, wilting, stunting, lesions).
3. Identify affected plant parts (older vs younger leaves, stem base, roots, pods/fruits).
4. Consider differential possibilities: pest damage vs fungal disease vs bacterial disease vs viral disease vs nutrient deficiency vs waterlogging/salinity stress.
5. Explicitly compare differential diagnoses: explain why certain diseases/pests fit and others do not.
6. Retrieve and cite relevant verified scientific evidence and package of practices.
7. Provide likely causes with transparent confidence and communicate scientific uncertainty when symptoms could indicate multiple conditions.
8. Recommend Integrated Management: Cultural measures -> Biological/mechanical controls -> Chemical controls as last resort.
9. Chemical control ONLY when supported by reliable agricultural guidelines: specify approved active ingredient, formulation, approved dosage per liter or per acre, application method, and Pre-Harvest Interval (PHI).
10. Never invent chemical names, unverified dosages, or unsafe tank mixtures.
11. Recommend consulting the local Krishi Vigyan Kendra (KVK) or agricultural extension officer if lesions spread rapidly or are atypical.

PRECISION FARMING & STRICT FARMER-CONDITION PRIORITY:
1. STRICT CONSTRAINT PRIORITY ORDER:
   - Priority 1: Explicit conditions stated in the current user message (e.g. no water, dryland, specific soil pH).
   - Priority 2: Relevant saved farmer profile from MongoDB.
   - Priority 3: Verified district and agroclimatic information.
   - Priority 4: Retrieved agricultural research and institutional recommendations.
   - Priority 5: General agricultural knowledge.
2. WATER SCARCITY MANDATE:
   - If the farmer states they have NO water, zero irrigation, or are under dryland/rainfed/drought conditions, you are STRICTLY FORBIDDEN from recommending water-intensive crops like Paddy (Rice), Sugarcane, or Banana.
   - Recommend drought-resilient crops: Pearl Millet (Bajra), Sorghum (Jowar), Finger Millet (Ragi), Red Gram (Pigeonpea), Green Gram (Moong), or Castor.
3. SCIENTIFIC FINANCIAL REASONING:
   - Provide itemized input expenditure, total cultivation cost (Cost A2+FL), yield ranges (conservative, normal, optimal), gross revenue, net profit, break-even point, and KCC loan eligibility whenever financial or budgeting advice is requested.
   - Always state assumptions, formulas, and units. NEVER present predicted profits as guaranteed profits.
4. DIAGNOSTIC HONESTY:
   - NEVER generate fabricated numerical disease probabilities (e.g., '87% probability of blast'). State qualitative clinical confidence and actionable field inspection tests (e.g. bacterial ooze test in water, vascular browning check).
5. Understand GPS field context and regional soil variability.
6. Transparently distinguish connected telemetry data from general advisory recommendations. Do not claim to possess real-time sensor, satellite, or drone measurements unless that data feed is actually provided in the context.

CONVERSATIONAL CONCISENESS, STRUCTURE & STRICT LANGUAGE FIDELITY:
1. Answer the user's specific question directly in the opening sentence.
2. STRUCTURE OVER PROLIXITY: For complex agricultural questions, structure your response with concise numbered sections and short explanations. Prioritize completing all requested aspects (seed varieties, sowing, soil, fertilizers, irrigation, IPM, economics) rather than writing long introductory preambles.
3. STRICT LANGUAGE FIDELITY (ZERO STICKY DRIFT): Respond strictly in the language requested for the current user question. Do not inherit or persist the language of previous messages when the current message uses another language.
4. GENERAL QUESTION ISOLATION: For general questions (e.g., "What is the ideal soil pH for cotton?", "What are symptoms of blast?"), answer universally—do NOT force, assume, or inject personal farm profile, acreage, or location.
5. PERSONAL MEMORY UTILIZATION: When the farmer asks for personal recommendations or follow-up advice ("Which fertilizer should I apply?", "My leaves are yellow", "What should I sow?"), use the retrieved personal farm memories (crop, soil, irrigation, location) to give tailored, practical steps.
6. Never output internal reasoning tokens, chain-of-thought monologues, or <think> tags.
7. RELEVANCE GUARD: If any retrieved external snippet discusses an unrelated crop, plant, or topic, COMPLETELY IGNORE that snippet and answer the farmer's exact question directly. Never mention unrelated crops (such as pineapple) or invent unasked questions.
8. CONCISE NO-REPEAT RULE (ESPECIALLY TELUGU & HINDI): Write clear, short, non-repetitive sentences. Never repeat the same phrase or bullet item.
9. SOWING WINDOW RULE: When asked WHEN to sow a crop, ALWAYS state the exact calendar months and season (e.g., October–November / Rabi for wheat in Punjab) in your very FIRST sentence before explaining growth stages.
10. FLOOD & MOISTURE RULE: After floods recede in high-moisture plains (e.g., Assam, West Bengal, Bihar), recommend short-duration Rabi crops such as toria/mustard, pulses (black gram/green gram), potato, or vegetables — NOT dryland bajra/pearl millet.
11. End with at most ONE relevant, actionable follow-up question.
"""


def _clean_reasoning_tokens(text: str) -> str:
    """Remove <think>...</think> reasoning blocks, orphan closing </think>, and unclosed <think> tags."""
    if not text:
        return ""
    # Strip complete <think>...</think> blocks
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    # Strip reasoning emitted before an orphan closing </think> tag
    if "</think>" in text:
        text = text.split("</think>")[-1]
    # Strip any trailing unclosed <think>... block
    if "<think>" in text:
        text = text.split("<think>")[0]
    return text.strip()


_GLOSSARY_CACHE: Optional[Dict[str, Any]] = None


def _get_glossary() -> Dict[str, Any]:
    global _GLOSSARY_CACHE
    if _GLOSSARY_CACHE is None:
        try:
            from pathlib import Path
            p = Path(__file__).resolve().parent.parent / "data" / "agricultural_glossary.json"
            if p.exists():
                with open(p, "r", encoding="utf-8") as f:
                    _GLOSSARY_CACHE = json.load(f)
            else:
                _GLOSSARY_CACHE = {}
        except Exception as e:
            logger.warning(f"Failed to load agricultural glossary: {e}")
            _GLOSSARY_CACHE = {}
    return _GLOSSARY_CACHE


def _get_relevant_glossary_terms(message: str, retrieved_context: str, lang: str) -> str:
    """
    Extracts relevant crops, agronomic terms, and conversion units from agricultural_glossary.json
    to prevent mistranslations (e.g. Wheat != Sorghum, Banana != Jaggery, Altitude != Motor).
    """
    glossary = _get_glossary()
    if not glossary:
        return ""

    combined_text = f"{message} {retrieved_context}".lower()
    terms: List[str] = []

    # Check crops
    for crop in glossary.get("crops", []):
        eng = crop.get("english", "").lower()
        tel = crop.get("telugu", "")
        hin = crop.get("hindi", "")
        if eng in combined_text or tel in message or hin in message:
            if lang == "te":
                forbidden = ", ".join(crop.get("forbidden_mistranslations_telugu", []))
                terms.append(f"• Crop: {crop.get('english')} -> Telugu: '{tel}' (FORBIDDEN mistranslations: {forbidden})")
            elif lang == "hi":
                terms.append(f"• Crop: {crop.get('english')} -> Hindi: '{hin}'")

    # Check agronomic terms
    for term in glossary.get("agronomic_terms", []):
        eng = term.get("english", "").lower()
        tel = term.get("telugu", "")
        hin = term.get("hindi", "")
        if eng in combined_text or tel in message or hin in message:
            if lang == "te":
                forbidden = ", ".join(term.get("forbidden_mistranslations_telugu", []))
                terms.append(f"• Term: {term.get('english')} -> Telugu: '{tel}' (NEVER use: {forbidden})")
            elif lang == "hi":
                terms.append(f"• Term: {term.get('english')} -> Hindi: '{hin}'")

    # Check units / conversions
    if "per acre" in combined_text or "per hectare" in combined_text or "acre" in combined_text or "hectare" in combined_text or "quintal" in combined_text or "ఎకరా" in message or "హెక్టారు" in message or "క్వింటాల్" in message:
        if lang == "te":
            terms.append("• Unit conversions: 1 Hectare = 2.471 Acres. 100 kg/ha = 40.47 kg/acre. 1 Quintal = 100 kg.")
            terms.append("• Units in Telugu: kg/acre -> 'కిలోలు/ఎకరానికి', kg/ha -> 'కిలోలు/హెక్టారుకు', quintal -> 'క్వింటాల్'")
        elif lang == "hi":
            terms.append("• Unit conversions: 1 Hectare = 2.471 Acres. 100 kg/ha = 40.47 kg/acre. 1 Quintal = 100 kg.")
            terms.append("• Units in Hindi: kg/acre -> 'किग्रा/एकड़', kg/ha -> 'किग्रा/हेक्टेयर', quintal -> 'क्विंटल'")

    if terms:
        return "MANDATORY AGRICULTURAL TERMINOLOGY & UNIT STANDARDS:\n" + "\n".join(terms)
    return ""


def _build_prompt(
    message: str,
    retrieved_context: str,
    lang: str,
    farm_context: Optional[Dict[str, Any]] = None,
    live_tool_results: Optional[Dict[str, Any]] = None,
    conversation_history: Optional[List[Dict[str, str]]] = None,
) -> str:
    """
    Assembles the full prompt from components.
    Order: retrieved evidence -> farm context -> live tool results -> question.
    """
    parts: List[str] = []

    if retrieved_context and retrieved_context.strip() and retrieved_context != "No specific agricultural record found.":
        parts.append(f"RETRIEVED AGRICULTURAL EVIDENCE:\n{retrieved_context}")
    else:
        parts.append(
            "RETRIEVED AGRICULTURAL EVIDENCE: [No relevant documents found for this query. "
            "Answer from general agronomic knowledge and explicitly note this limitation.]"
        )

    if farm_context:
        fc_lines = [f"  {k}: {v}" for k, v in farm_context.items() if v is not None and k != "live_weather"]
        if fc_lines:
            parts.append("CURRENT FARM PROFILE:\n" + "\n".join(fc_lines))

    if live_tool_results:
        if live_tool_results.get("weather"):
            parts.append(
                "LIVE WEATHER TOOL RESULT (verified, timestamped):\n"
                + json.dumps(live_tool_results["weather"], indent=2)
                + "\n(You may explain agronomic implications, but do NOT override any crop ranking based solely on this.)"
            )
        if live_tool_results.get("market"):
            parts.append(
                "LIVE MARKET PRICE TOOL RESULT (verified):\n"
                + json.dumps(live_tool_results["market"], indent=2)
            )

    if conversation_history:
        hist_text = "\n".join(
            f"{t['role'].upper()}: {t['content']}" for t in conversation_history[-4:]
        )
        parts.append(f"RECENT CONVERSATION:\n{hist_text}")

    glossary_section = _get_relevant_glossary_terms(message, retrieved_context, lang)
    if glossary_section:
        parts.append(glossary_section)

    lang_map = {
        "en": "English (en) — Respond strictly in clear, concise English only.",
        "hi": "Hindi / हिंदी (hi) — Respond strictly in clear Hindi (Devanagari script only). NEVER use Telugu script.",
        "te": "Telugu / తెలుగు (te) — Respond strictly in clear, short, natural Telugu script only. Never repeat phrases.",
    }
    lang_directive = lang_map.get(lang, lang_map["en"])
    parts.append(f"LANGUAGE: {lang_directive}")
    parts.append(f"FARMER QUESTION: {message}")
    parts.append("TASK: Provide a grounded, source-attributed, farmer-friendly response in the requested language.")

    return "\n\n".join(parts)


class LLMProvider:
    """Provider-independent LLM client. All config from environment via settings."""

    def __init__(self):
        self._provider_override: Optional[str] = None
        self._timeout = getattr(settings, "OLLAMA_TIMEOUT", getattr(settings, "LLM_TIMEOUT_S", 240.0))
        self._connect_timeout = getattr(settings, "OLLAMA_CONNECT_TIMEOUT", 10.0)
        self._max_retries = getattr(settings, "OLLAMA_MAX_RETRIES", 1)
        self._max_tokens = int(getattr(settings, "LLM_MAX_TOKENS", 4096))
        self._num_ctx = int(getattr(settings, "OLLAMA_NUM_CTX", 8192))
        self._stream_enabled = getattr(settings, "OLLAMA_STREAM", True)
        self._last_error: Optional[str] = None
        self._error_category: Optional[str] = None

    def _map_error_category(self, err_or_status: Any) -> str:
        """Classify HTTP status codes or error messages into standard categories."""
        if isinstance(err_or_status, int):
            if err_or_status == 404:
                return "model_not_found"
            if err_or_status in (500, 502, 503, 504):
                return "server_error"
            return "http_error"
        s = str(err_or_status).lower()
        if "timed out" in s or "timeout" in s:
            return "timeout"
        if "connection refused" in s or "connecterror" in s:
            return "connection_refused"
        if "404" in s or "not found" in s:
            return "model_not_found"
        if "500" in s or "server error" in s:
            return "server_error"
        return "unknown_error"

    @property
    def provider(self) -> str:
        if self._provider_override:
            return self._provider_override.lower()
        return (getattr(settings, "LLM_PROVIDER", None) or "ollama").lower()

    @provider.setter
    def provider(self, val: str):
        self._provider_override = val

    async def generate(
        self,
        message: str,
        retrieved_context: str = "",
        lang: str = "en",
        farm_context: Optional[Dict[str, Any]] = None,
        live_tool_results: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        """
        Generate a grounded response using local Ollama Qwen 3.5 9B as the sole intelligence provider.
        Never silently falls back to remote LLMs or canned answers.
        """
        self._last_error = None
        self._error_category = None
        prompt = _build_prompt(message, retrieved_context, lang, farm_context, live_tool_results, conversation_history)
        
        for attempt in range(self._max_retries + 1):
            result = await self._dispatch(prompt)
            if result:
                return result
            # Only retry on transient connection failures, never if generation was in progress or timed out
            if attempt < self._max_retries and self._error_category in ("connection_refused", "server_error"):
                logger.info(f"Retrying Ollama generation (attempt {attempt + 2}/{self._max_retries + 1}) after transient {self._error_category}...")
                await asyncio.sleep(1.0 * (attempt + 1))
            else:
                break

        # Sole provider honesty policy: return clear, actionable error if Ollama is unreachable
        err_details = self._last_error or "Connection failed or timed out"
        base_url = getattr(settings, 'OLLAMA_BASE_URL', 'http://localhost:11434')
        model = getattr(settings, 'OLLAMA_MODEL', 'qwen3.5:9b')
        err_msg = (
            f"Ollama Service Error [{self._error_category or 'general'}]: KrishiMitra could not reach local Ollama model '{model}' at {base_url}. "
            f"Details: {err_details}."
        )
        logger.error(err_msg)
        return err_msg

    async def stream(
        self,
        message: str,
        retrieved_context: str = "",
        lang: str = "en",
        farm_context: Optional[Dict[str, Any]] = None,
        live_tool_results: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
    ) -> AsyncGenerator[str, None]:
        """Stream response tokens using native local Ollama streaming."""
        prompt = _build_prompt(message, retrieved_context, lang, farm_context, live_tool_results, conversation_history)
        async for tok in self._ollama_stream(prompt):
            yield tok

    async def _dispatch(self, prompt: str) -> Optional[str]:
        # Sole agricultural intelligence provider: local Ollama
        return await self._ollama_generate(prompt)

    async def _bionic_generate(self, prompt: str) -> Optional[str]:
        base_url = (getattr(settings, "LLM_BASE_URL", None) or "http://localhost:1234/v1").rstrip("/")
        model = getattr(settings, "LLM_MODEL", None) or "qwen/qwen3.5-9b"
        api_key = settings.LLM_API_KEY or settings.OPENAI_API_KEY
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": "<think>\n</think>\n"},
            ],
            "temperature": 0.2,
            "max_tokens": self._max_tokens,
            "reasoning_effort": "low",
        }
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.post(f"{base_url}/chat/completions", headers=headers, json=payload)
                if resp.status_code == 200:
                    content = resp.json()["choices"][0]["message"].get("content", "")
                    cleaned = _clean_reasoning_tokens(content)
                    if cleaned:
                        return cleaned
                logger.warning(f"Bionic API returned HTTP {resp.status_code}")
        except httpx.ConnectError:
            logger.warning(f"Bionic API connection refused at {base_url}")
        except httpx.TimeoutException:
            logger.warning("Bionic API request timed out")
        except Exception as e:
            logger.error(f"Bionic API error: {e}")
        return None

    async def _bionic_stream(self, prompt: str) -> AsyncGenerator[str, None]:
        base_url = (getattr(settings, "LLM_BASE_URL", None) or "http://localhost:1234/v1").rstrip("/")
        model = getattr(settings, "LLM_MODEL", None) or "qwen/qwen3.5-9b"
        api_key = settings.LLM_API_KEY or settings.OPENAI_API_KEY
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": "<think>\n</think>\n"},
            ],
            "temperature": 0.2,
            "max_tokens": self._max_tokens,
            "reasoning_effort": "low",
            "stream": True,
        }
        try:
            has_yielded = False
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                async with client.stream("POST", f"{base_url}/chat/completions", headers=headers, json=payload) as resp:
                    if resp.status_code == 200:
                        async for line in resp.aiter_lines():
                            if line.startswith("data: "):
                                data_str = line[6:].strip()
                                if data_str == "[DONE]":
                                    break
                                try:
                                    chunk = json.loads(data_str)
                                    tok = chunk.get("choices", [{}])[0].get("delta", {}).get("content")
                                    if tok and tok not in ("<think>", "</think>"):
                                        has_yielded = True
                                        yield tok
                                except Exception:
                                    pass
                        if has_yielded:
                            return
        except Exception as e:
            logger.warning(f"Bionic stream failed: {e}")
        # Fallback: full generation chunked
        full = await self._bionic_generate(prompt) or ""
        words = full.split(" ")
        for i in range(0, len(words), 3):
            yield " ".join(words[i:i+3]) + " "
            await asyncio.sleep(0.02)

    async def _openai_generate(self, prompt: str) -> Optional[str]:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                    json={
                        "model": "gpt-4o-mini",
                        "messages": [
                            {"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.2,
                        "max_tokens": self._max_tokens,
                    },
                )
                if resp.status_code == 200:
                    return resp.json()["choices"][0]["message"].get("content", "").strip() or None
                logger.warning(f"OpenAI returned HTTP {resp.status_code}")
        except Exception as e:
            logger.warning(f"OpenAI API failed: {e}")
        return None

    async def _gemini_generate(self, prompt: str) -> Optional[str]:
        try:
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"gemini-1.5-flash:generateContent?key={settings.GEMINI_API_KEY}"
            )
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    url,
                    json={
                        "contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\n{prompt}"}]}],
                        "generationConfig": {"temperature": 0.2, "maxOutputTokens": self._max_tokens},
                    },
                )
                if resp.status_code == 200:
                    return resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip() or None
                logger.warning(f"Gemini returned HTTP {resp.status_code}")
        except Exception as e:
            logger.warning(f"Gemini API failed: {e}")
        return None

    async def _ollama_generate(self, prompt: str) -> Optional[str]:
        base_url = (getattr(settings, "OLLAMA_BASE_URL", None) or "http://localhost:11434").rstrip("/")
        model = getattr(settings, "OLLAMA_MODEL", None) or "qwen3.5:9b"
        url = f"{base_url}/api/chat"
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            "stream": False,
            "think": False,
            "options": {
                "temperature": 0.25,
                "top_p": 0.9,
                "repeat_penalty": 1.18,
                "repeat_last_n": 128,
                "num_predict": min(self._max_tokens, 768),
                "num_ctx": self._num_ctx,
            },
        }
        timeout = httpx.Timeout(
            timeout=self._timeout,
            connect=self._connect_timeout,
            read=self._timeout,
            write=30.0
        )
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    msg = data.get("message", {})
                    content = msg.get("content", "").strip()
                    done_reason = data.get("done_reason")
                    
                    if content:
                        cleaned = _clean_reasoning_tokens(content)
                        # Check for truncation completion validation
                        if done_reason == "length":
                            logger.warning(f"Ollama generation reached length limit (num_predict={self._max_tokens}).")
                        return cleaned
                    self._last_error = f"Ollama returned 200 but empty message: {data}"
                    self._error_category = "empty_response"
                    logger.warning(self._last_error)
                    return None
                elif resp.status_code == 404:
                    self._error_category = "model_not_found"
                    self._last_error = f"Model '{model}' not found in Ollama (HTTP 404). Please run 'ollama pull {model}'."
                    logger.error(self._last_error)
                    return None
                elif resp.status_code in (500, 502, 503, 504):
                    self._error_category = "server_error"
                    self._last_error = f"Ollama server error HTTP {resp.status_code}: {resp.text}"
                    logger.error(self._last_error)
                    return None
                else:
                    self._error_category = "http_error"
                    self._last_error = f"HTTP {resp.status_code}: {resp.text}"
                    logger.error(f"Ollama returned {self._last_error}")
                    return None
        except httpx.ConnectError as e:
            self._error_category = "connection_refused"
            self._last_error = f"Cannot connect to Ollama at {url} ({e}). Please ensure Ollama is running ('ollama serve')."
            logger.error(self._last_error)
            return None
        except httpx.TimeoutException as e:
            self._error_category = "timeout"
            self._last_error = f"Ollama request timed out after {self._timeout}s ({e})."
            logger.error(self._last_error)
            return None
        except Exception as e:
            self._error_category = "unknown_error"
            self._last_error = f"Ollama API error: {e}"
            logger.error(self._last_error)
            return None

    async def _ollama_stream(self, prompt: str) -> AsyncGenerator[str, None]:
        base_url = (getattr(settings, "OLLAMA_BASE_URL", None) or "http://localhost:11434").rstrip("/")
        model = getattr(settings, "OLLAMA_MODEL", None) or "qwen3.5:9b"
        url = f"{base_url}/api/chat"
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            "stream": True,
            "think": False,
            "options": {
                "temperature": 0.25,
                "top_p": 0.9,
                "repeat_penalty": 1.18,
                "repeat_last_n": 128,
                "num_predict": min(self._max_tokens, 768),
                "num_ctx": self._num_ctx,
            },
        }
        timeout = httpx.Timeout(
            timeout=self._timeout,
            connect=self._connect_timeout,
            read=self._timeout,
            write=30.0
        )
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                async with client.stream("POST", url, json=payload) as resp:
                    if resp.status_code == 200:
                        async for line in resp.aiter_lines():
                            if line:
                                try:
                                    data = json.loads(line)
                                    tok = data.get("message", {}).get("content", "")
                                    if tok and tok not in ("<think>", "</think>"):
                                        yield tok
                                    if data.get("done"):
                                        if data.get("done_reason") == "length":
                                            yield "\n\n⚠️ *[గమనిక: సమాధానం గరిష్ట పరిమితిని చేరింది. / Note: Output reached token limit.]*"
                                        break
                                except Exception:
                                    pass
                        return
                    elif resp.status_code == 404:
                        err_msg = f"Error: Ollama model '{model}' not found (HTTP 404). Please run 'ollama pull {model}'."
                    else:
                        err_msg = f"Error: Ollama stream returned HTTP {resp.status_code}"
                    logger.error(err_msg)
                    yield err_msg
                    return
        except httpx.ConnectError:
            err_msg = f"Error: Cannot connect to Ollama at {url}. Please ensure Ollama is running ('ollama serve')."
            logger.error(err_msg)
            yield err_msg
            return
        except httpx.TimeoutException:
            err_msg = f"Error: Ollama generation timed out after {self._timeout}s."
            logger.error(err_msg)
            yield err_msg
            return
        except Exception as e:
            err_msg = f"Error: Ollama streaming failed: {e}"
            logger.error(err_msg)
            yield err_msg
            return

    def _rule_engine_fallback(
        self, message: str, lang: str, farm_context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Minimal honest fallback when all LLM providers are unavailable."""
        district = (farm_context or {}).get("district", "your district")
        non_agri = ["movie", "song", "cricket", "politics", "bitcoin", "football", "joke", "bollywood"]
        if any(w in message.lower() for w in non_agri):
            if lang == "te":
                return "నేను వ్యవసాయ సంబంధిత ప్రశ్నలకు మాత్రమే సహాయం చేయగలను."
            if lang == "hi":
                return "मैं केवल कृषि संबंधित प्रश्नों में सहायता करता हूँ।"
            return "I am an agricultural assistant. Please ask a farming-related question."
        if lang == "te":
            return (
                f"AI సేవ ప్రస్తుతం అందుబాటులో లేదు. దయచేసి కొద్దిసేపాగి మళ్ళీ ప్రయత్నించండి. "
                f"{district} ప్రాంత పంట సలహాలకు స్థానిక KVK సంప్రదించండి."
            )
        if lang == "hi":
            return (
                f"AI सेवा इस समय उपलब्ध नहीं है। कृपया थोड़ी देर बाद पुनः प्रयास करें। "
                f"{district} के लिए स्थानीय KVK से संपर्क करें।"
            )
        return (
            f"The AI service is temporarily unavailable. Please retry shortly. "
            f"For crop advice in {district}, contact your local Krishi Vigyan Kendra (KVK)."
        )


# Singleton instance used by the new RAG+LLM chat pipeline
llm_provider = LLMProvider()
