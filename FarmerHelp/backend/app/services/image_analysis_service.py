"""
Image-Based Agricultural Assistance Service for KrishiMitra AI (services/image_analysis_service.py).
Provides transparent multimodal image processing:
  1. Detects available local vision models on Ollama (e.g. llava, qwen2.5-vl, moondream).
  2. If vision model is active, extracts botanical and pathological observations from image.
  3. If text-only Qwen 3.5 9B is active, provides structured visual intake without pretending to see pixels.
  4. Combines visual triage questions with diagnostic and IPM recommendations.
"""

import re
import json
import base64
import logging
from typing import Dict, Any, Optional, List
import httpx
from backend.app.core.config import settings

logger = logging.getLogger(__name__)

KNOWN_VISION_MODELS = [
    "qwen2.5-vl", "qwen2-vl", "llava", "llava:7b", "llava:13b",
    "bakllava", "moondream", "minicpm-v", "llama3.2-vision"
]


class ImageAnalysisService:
    def __init__(self):
        self._active_vision_model: Optional[str] = None
        self._probed = False

    async def probe_local_vision_capability(self) -> Optional[str]:
        """Checks if a compatible local vision model is available in Ollama."""
        base_url = (getattr(settings, "OLLAMA_BASE_URL", None) or "http://localhost:11434").rstrip("/")
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                resp = await client.get(f"{base_url}/api/tags")
                if resp.status_code == 200:
                    models = resp.json().get("models", [])
                    installed_names = [m.get("name", "").lower() for m in models]
                    for vm in KNOWN_VISION_MODELS:
                        for inst in installed_names:
                            if vm in inst:
                                self._active_vision_model = inst
                                self._probed = True
                                logger.info(f"[IMAGE_SERVICE] Detected local vision model: {inst}")
                                return inst
        except Exception as e:
            logger.debug(f"[IMAGE_SERVICE] Ollama vision probe: {e}")
        
        self._active_vision_model = None
        self._probed = True
        return None

    async def analyze_crop_image(
        self,
        image_data: str,
        user_query: str = "",
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Processes crop health image.
        If local vision model exists, performs computer vision inference.
        If text-only, performs transparent visual diagnostic intake.
        """
        # Clean image data (strip data:image/...;base64, header if present)
        clean_b64 = image_data
        image_format = "jpeg"
        if "," in image_data:
            header, clean_b64 = image_data.split(",", 1)
            if "png" in header.lower():
                image_format = "png"
            elif "webp" in header.lower():
                image_format = "webp"

        # Check byte size
        try:
            decoded_bytes = base64.b64decode(clean_b64)
            size_kb = round(len(decoded_bytes) / 1024, 1)
        except Exception:
            size_kb = 0.0

        if not self._probed:
            await self.probe_local_vision_capability()

        # If vision model is active on Ollama
        if self._active_vision_model:
            vision_result = await self._query_ollama_vision(clean_b64, user_query, self._active_vision_model)
            if vision_result:
                return {
                    "success": True,
                    "vision_model_used": self._active_vision_model,
                    "image_size_kb": size_kb,
                    "visual_observations": vision_result,
                    "is_direct_vision": True
                }

        # Text-only Qwen 3.5 9B fallback: Honest, structured clinical visual intake
        visual_intake_guide = self._build_visual_intake_prompt(user_query, size_kb, language)
        return {
            "success": True,
            "vision_model_used": None,
            "image_size_kb": size_kb,
            "visual_observations": visual_intake_guide,
            "is_direct_vision": False,
            "disclaimer": "Local Ollama is operating with text-only Qwen 3.5 9B. Structured visual clinical intake activated."
        }

    async def _query_ollama_vision(self, base64_img: str, query: str, model_name: str) -> Optional[str]:
        """Calls local Ollama vision endpoint."""
        base_url = (getattr(settings, "OLLAMA_BASE_URL", None) or "http://localhost:11434").rstrip("/")
        prompt = (
            f"You are an expert plant pathologist. Analyze this agricultural photo. "
            f"Farmer notes: '{query}'. "
            f"1. Identify the crop or plant part (leaf, stem, root, flower, fruit). "
            f"2. Describe visible symptoms (lesion shapes, colors, chlorosis, necrotic tissue, insect bodies, webbing). "
            f"3. Name the top 2 most probable candidate diseases or pests with distinguishing visual features."
        )
        payload = {
            "model": model_name,
            "prompt": prompt,
            "images": [base64_img],
            "stream": False,
            "options": {"temperature": 0.2, "num_predict": 300}
        }
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(f"{base_url}/api/generate", json=payload)
                if resp.status_code == 200:
                    return resp.json().get("response", "").strip()
        except Exception as e:
            logger.warning(f"[IMAGE_SERVICE] Vision generation failed: {e}")
        return None

    def _build_visual_intake_prompt(self, query: str, size_kb: float, language: str) -> str:
        """Constructs an honest, structured visual examination guide for farmers."""
        if language == "te":
            return (
                f"📷 **పంట ఫోటో స్వీకరించబడింది ({size_kb} KB):**\n\n"
                "ప్రస్తుత స్థానిక మోడల్ (Qwen 3.5 9B) ప్రధానంగా పాఠ్య విశ్లేషణను నిర్వహిస్తుంది. చిత్రం ఆధారంగా తప్పుడు అంచనాలు వేయకుండా, అత్యంత ఖచ్చితమైన నిర్ధారణ కోసం దయచేసి కింది వివరాలను పరిశీలించండి:\n\n"
                "1. **ప్రభావిత భాగం:** మచ్చలు లేదా నష్టం ఆకులపైనా, కాండం అడుగు భాగంలోనా, లేదా కాయలపై ఉందా?\n"
                "2. **మచ్చల స్వభావం:** మచ్చలు గుండ్రంగా వలయాలు కలిగి ఉన్నాయా (ఆల్టర్నేరియా/ఎర్లీ బ్లైట్), లేదా నూలు కండె ఆకారంలో మధ్యలో బూడిద రంగులో ఉన్నాయా (అగ్గితెగులు)?\n"
                "3. **ఆకు అడుగుభాగం:** ఆకు కింద తెల్లటి లేదా బూడిద రంగు బూజు వంటి పొడి ఉందా, లేదా సాలెగూడు వంటి సన్నని దారాలు ఉన్నాయా?\n"
                "4. **కీటకాలు:** కాండంపై లేదా ఆకుల కింద చిన్న నల్లని, గోధుమ రంగు లేదా పచ్చని పురుగులు కదులుతున్నాయా?"
            )
        elif language == "hi":
            return (
                f"📷 **फसल की तस्वीर प्राप्त हुई ({size_kb} KB):**\n\n"
                "वर्तमान स्थानीय मॉडल (Qwen 3.5 9B) मुख्य रूप से टेक्स्ट आधारित विश्लेषण करता है। फोटो के आधार पर बिना अनुमान लगाए सटीक निदान के लिए कृपया निम्न लक्षणों की पुष्टि करें:\n\n"
                "1. **प्रभावित भाग:** बीमारी के लक्षण पत्तियों पर हैं, तने के आधार पर, या फलों पर?\n"
                "2. **धब्बों का आकार व रंग:** क्या धब्बे गोल छल्लों जैसे हैं (अल्टरनेरिया/अगेती झुलसा) या आंख/नाव के आकार के हैं जिनके किनारे भूरे हैं (ब्लास्ट)?\n"
                "3. **पत्ती का निचला हिस्सा:** क्या पत्ती के नीचे सफेद फफूंद/पाउडर जैसा जमाव है, या महीन जाला दिखाई दे रहा है?\n"
                "4. **कीटों की मौजूदगी:** क्या तने के निचले हिस्से में या पत्ती के नीचे छोटे कीट, माहू या फुदके रेंग रहे हैं?"
            )
        else:
            return (
                f"📷 **Crop Image Received ({size_kb} KB):**\n\n"
                "The local AI model is currently operating in text-agronomic mode (Qwen 3.5 9B). To provide an accurate differential diagnosis without guessing:\n\n"
                "1. **Affected Plant Organ:** Are symptoms primarily on older lower leaves, new shoots, stem base, or fruits?\n"
                "2. **Lesion Morphology:** Are the spots circular with concentric rings (Target Board / Alternaria), diamond/spindle-shaped with grey centers (Blast), or water-soaked streaks along leaf edges (Bacterial Blight)?\n"
                "3. **Underside Inspection:** Do you observe white/grey powdery sporulation, or fine silky webbing (Mites)?\n"
                "4. **Insect Activity:** Are tiny insects clustered at the water-line/stem base (Planthoppers) or sucking sap under leaves (Whiteflies/Aphids)?"
            )


image_analysis_service = ImageAnalysisService()

