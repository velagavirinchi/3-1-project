"""
Systematic Agricultural Diagnostic Engine for KrishiMitra AI.
Implements the 8-step clinical differential diagnostic protocol for crop health inquiries:
  1. Multiple candidate etiologies (Fungal, Bacterial, Viral, Insect Pests, Nematodes, Nutritional, Abiotic)
  2. Distinguishing differential symptoms
  3. Field inspection tests (Bacterial ooze test, stem split vascular check, hand lens check)
  4. Clarifying field information requirements
  5. Cultural & preventive sanitation
  6. Biological control & IPM options (Bio-fungicides, botanicals, pheromone/sticky traps)
  7. Registered chemical interventions based on ETL thresholds
  8. Specific dosages, formulations, safety gear, and Pre-Harvest Intervals (PHI)

NO fabricated numerical disease probabilities.
"""

import re
import logging
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger(__name__)

DIAGNOSTIC_KNOWLEDGE_BASE = {
    "paddy": {
        "leaf_yellowing": {
            "pathological": [
                {
                    "condition": "Bacterial Leaf Blight (Xanthomonas oryzae pv. oryzae)",
                    "symptoms": "Water-soaked lesions on leaf margins turning yellow to straw-colored with wavy edges; milky bacterial ooze under humid conditions.",
                    "field_test": "Cut 2 cm of fresh leaf lesion and submerge in a clear glass of water without shaking; within 1-2 minutes, milky white bacterial threads stream out.",
                    "favored_by": "High humidity (>85%), warm temperatures (28-34°C), strong winds, excessive nitrogen fertilizer."
                },
                {
                    "condition": "Brown Spot (Bipolaris oryzae / Helminthosporium oryzae)",
                    "symptoms": "Oval or circular brown lesions with yellowish halo; leaf turns yellow as lesions coalesce.",
                    "field_test": "Examine leaf spots under 10x lens; dark brown center with yellow chlorotic halo on older leaves.",
                    "favored_by": "Poor soil fertility, potassium/silicon deficiency, water stress followed by rain."
                },
                {
                    "condition": "Rice Blast (Magnaporthe oryzae)",
                    "symptoms": "Diamond or spindle-shaped lesions with grayish center and brown margins on leaves; severe infection causes leaf drying/yellowing.",
                    "field_test": "Spindle-shaped pointed lesions on leaves and dark necrosis at nodes or neck.",
                    "favored_by": "Cool nights (20-22°C), high humidity (>90%), dew, high nitrogen application."
                }
            ],
            "entomological": [
                {
                    "condition": "Brown Planthopper (Nilaparvata lugens / BPH)",
                    "symptoms": "Small brown insects clustered at the water level on lower stems/tillers. Sucks sap causing circular patches of yellowing known as 'hopper burn'.",
                    "field_test": "Part the tillers near the water line; check for clusters of brown nymphs and adults.",
                    "favored_by": "Dense planting, continuous submergence/standing water, high nitrogen, synthetic pyrethroids."
                },
                {
                    "condition": "Yellow Stem Borer (Scirpophaga incertulas)",
                    "symptoms": "Larvae bore into stem base; central leaf whorl yellows and dries up producing 'dead heart' at vegetative stage, or 'white earhead' at panicle stage.",
                    "field_test": "Pull the central yellow shoot; if it easily slides out and has cut marks/frass at the base, stem borer is confirmed.",
                    "favored_by": "Late planting, staggered planting, cloudy weather."
                }
            ],
            "nutritional_abiotic": [
                {
                    "condition": "Nitrogen (N) Deficiency",
                    "symptoms": "Uniform general yellowing starting strictly from older bottom leaves, advancing upwards; reduced tillering and stunted growth.",
                    "field_test": "Check leaf blade: uniform chlorosis without distinct lesions or insect frass; responds within 3-4 days to urea test spray.",
                    "favored_by": "Leaching in sandy soils, inadequate basal nitrogen."
                },
                {
                    "condition": "Zinc (Zn) Deficiency (Khaira Disease)",
                    "symptoms": "Rusty brown discoloration and bronzing along midrib and leaf blades of younger leaves 2-3 weeks after transplanting.",
                    "field_test": "Rusty reddish-brown pigmentation appears on 3rd and 4th leaves; roots remain stunted and brown.",
                    "favored_by": "Continuous waterlogging, high soil pH (>7.5), high phosphorus application."
                }
            ]
        }
    },
    "cotton": {
        "leaf_yellowing": {
            "pathological": [
                {
                    "condition": "Fusarium / Verticillium Wilt",
                    "symptoms": "Interveinal yellowing followed by vascular browning inside split stem; wilting during hot noon hours.",
                    "field_test": "Split the main stem lengthwise near collar; brown/black vascular discoloration indicates fungal wilt.",
                    "favored_by": "Acidic or alkaline poorly-drained soils, nematode wounding."
                },
                {
                    "condition": "Cotton Leaf Curl Virus (CLCuV)",
                    "symptoms": "Upward or downward leaf curling, vein thickening, enations on underside, stunted plants.",
                    "field_test": "Examine underside of leaves for vein swelling and tiny green enation outgrowths; inspect for whiteflies.",
                    "favored_by": "Whitefly (Bemisia tabaci) vector transmission in hot, dry weather."
                }
            ],
            "entomological": [
                {
                    "condition": "Sucking Pest Complex (Aphids, Jassids / Leafhoppers, Thrips)",
                    "symptoms": "Jassids cause downward cupping of leaves with yellowing at leaf margins ('hopper burn') turning bronze/brown. Whiteflies excrete honeydew attracting sooty mold.",
                    "field_test": "Examine underside of top 3-4 leaves with 10x lens; count yellow-green jassid nymphs running sideways.",
                    "favored_by": "Dry spells followed by light showers, excess nitrogen fertilizer."
                },
                {
                    "condition": "Red Spider Mites (Tetranychus urticae)",
                    "symptoms": "Yellow stippling/speckling on upper leaf surface, fine webbing on underside; leaves turn reddish-bronze.",
                    "field_test": "Hold leaf against light; fine silken webs and tiny moving red dots on lower surface.",
                    "favored_by": "Prolonged dry, hot spells."
                }
            ],
            "nutritional_abiotic": [
                {
                    "condition": "Magnesium (Mg) Deficiency (Reddening / Interveinal Chlorosis)",
                    "symptoms": "Purplish-red or yellowish interveinal discoloration on lower leaves while main veins remain green.",
                    "field_test": "Discoloration strictly interveinal on mature lower leaves; no leaf distortion or curling.",
                    "favored_by": "Light sandy red soils, heavy boll load, high potassium application."
                }
            ]
        }
    },
    "chilli": {
        "leaf_yellowing": {
            "pathological": [
                {
                    "condition": "Chilli Leaf Curl Virus (ChiLCV)",
                    "symptoms": "Severe upward leaf curling, puckering, reduced leaf size, shortened internodes, and stunted growth.",
                    "field_test": "Upward leaf cupping and thickening without webbing, associated with active whitefly populations.",
                    "favored_by": "Warm dry weather favoring whitefly proliferation."
                },
                {
                    "condition": "Powdery Mildew (Leveillula taurica)",
                    "symptoms": "White powdery patches on lower leaf surface corresponding to yellow chlorotic patches on upper surface, leading to severe leaf drop.",
                    "field_test": "Look beneath yellow leaf patches; dusty white fungal growth visible.",
                    "favored_by": "Warm days (26-30°C) with dry atmosphere and high relative humidity at night."
                },
                {
                    "condition": "Bacterial Leaf Spot (Xanthomonas campestris pv. vesicatoria)",
                    "symptoms": "Small, dark water-soaked spots with yellow halo turning necrotic; severe defoliation.",
                    "field_test": "Bacterial streaming in water; spots visible on both fruit and leaves.",
                    "favored_by": "Splashing rain, warm humid weather (24-30°C)."
                }
            ],
            "entomological": [
                {
                    "condition": "Chilli Thrips (Scirtothrips dorsalis)",
                    "symptoms": "Upward curling of leaf margins ('boat-shaped leaves'), silvery sheen on lower leaf surface, brown scar marks on fruits.",
                    "field_test": "Tap flower buds or tender leaves onto white paper; tiny slender yellow/brown thrips crawl actively.",
                    "favored_by": "Continuous dry weather."
                },
                {
                    "condition": "Yellow Mite / Broad Mite (Polyphagotarsonemus latus)",
                    "symptoms": "Downward curling and inverted cup-like curling of tender leaves ('inverted boat'), brittle leathery leaves, elongated petiole.",
                    "field_test": "Downward curling differentiates mites from thrips; shiny bronze appearance underneath.",
                    "favored_by": "High humidity, warm cloudy conditions."
                }
            ],
            "nutritional_abiotic": [
                {
                    "condition": "Nitrogen / Calcium Deficiency",
                    "symptoms": "General yellowing of older leaves (N) or blossom end rot of fruit tips (Ca).",
                    "field_test": "General yellowing without crinkling or cupping.",
                    "favored_by": "Irregular irrigation, low organic matter."
                }
            ]
        }
    },
    "tomato": {
        "leaf_yellowing": {
            "pathological": [
                {
                    "condition": "Early Blight (Alternaria solani)",
                    "symptoms": "Concentric dark brown target-board rings on leaves surrounded by yellow chlorotic halo, starting on lower canopy.",
                    "field_test": "Target-board concentric rings visible to naked eye; stems show dark sunken collar lesions.",
                    "favored_by": "Warm temperatures (24-29°C) with alternating wet and dry periods."
                },
                {
                    "condition": "Tomato Leaf Curl Virus (ToLCV)",
                    "symptoms": "Severe upward leaf cupping, curling, yellowing of leaf margins, severe stunting and bushy appearance.",
                    "field_test": "Upward curling with chlorotic margins; plants fail to set fruit.",
                    "favored_by": "Whitefly vector pressure."
                },
                {
                    "condition": "Bacterial Wilt (Ralstonia solanacearum)",
                    "symptoms": "Rapid daytime wilting while foliage remains green or turns slightly pale; vascular browning; white bacterial stream in clean water.",
                    "field_test": "Cut stem base and suspend in clear glass of water; immediate white milky bacterial streaming out of vascular ring.",
                    "favored_by": "Warm soil (>30°C), acidic sandy loam, high moisture."
                }
            ],
            "entomological": [
                {
                    "condition": "Whiteflies & Aphids",
                    "symptoms": "Sucking sap on leaf undersides, leaf yellowing, vectoring geminiviruses.",
                    "field_test": "Clouds of tiny white flies flutter when plant canopy is disturbed.",
                    "favored_by": "Warm, sunny, calm conditions."
                }
            ],
            "nutritional_abiotic": [
                {
                    "condition": "Nitrogen Deficiency",
                    "symptoms": "Older leaves turn pale yellow, stems become slender and fibrous.",
                    "field_test": "Lower leaves uniform yellow, no fungal target spots.",
                    "favored_by": "Leaching rains, low soil organic carbon."
                }
            ]
        }
    },
    "wheat": {
        "leaf_yellowing": {
            "pathological": [
                {
                    "condition": "Yellow / Stripe Rust (Puccinia striiformis)",
                    "symptoms": "Bright yellow pustules (uredinia) arranged in distinct linear stripes along leaf veins; yellow powder rubs off on fingers.",
                    "field_test": "Rub leaf surface between thumb and index finger; powdery yellow/orange fungal spores stain finger.",
                    "favored_by": "Cool temperatures (10-15°C), high humidity, dew."
                },
                {
                    "condition": "Spot Blotch (Bipolaris sorokiniana)",
                    "symptoms": "Small oval brown spots expanding into oblong necrotic lesions with yellow halo.",
                    "field_test": "Necrotic brown lesions with distinct chlorotic yellow zones; leaf tips dry prematurely.",
                    "favored_by": "Warm humid conditions during post-anthesis grain filling."
                }
            ],
            "entomological": [
                {
                    "condition": "Wheat Aphids (Rhopalosiphum padi / Sitobion avenae)",
                    "symptoms": "Colonies of green aphids clustered on leaves and earheads; leaves yellow from continuous sap drainage.",
                    "field_test": "Look inside earheads and under flag leaves for dense aphid clusters.",
                    "favored_by": "Cloudy weather during heading stage."
                }
            ],
            "nutritional_abiotic": [
                {
                    "condition": "Nitrogen / Sulfur Deficiency",
                    "symptoms": "Uniform pale yellowing; N affects older leaves first, S affects younger leaves first.",
                    "field_test": "Compare youngest flag leaf vs lower leaf color; flag leaf yellow indicates sulfur deficiency.",
                    "favored_by": "Light sandy soils, low organic matter."
                }
            ]
        }
    },
    "maize": {
        "leaf_yellowing": {
            "pathological": [
                {
                    "condition": "Maydis / Turcicum Leaf Blight",
                    "symptoms": "Long elliptical grayish-green or tan lesions running parallel to leaf veins, surrounded by yellow chlorosis.",
                    "field_test": "Cigar-shaped lesions (3-15 cm) running along veins.",
                    "favored_by": "Moderate temperatures (20-27°C), heavy dew, high humidity."
                }
            ],
            "entomological": [
                {
                    "condition": "Fall Armyworm (Spodoptera frugiperda / FAW)",
                    "symptoms": "Pin-holes and windowpane feeding on leaves; central whorl packed with coarse sawdust-like frass and ragged torn leaves.",
                    "field_test": "Examine central whorl: large brownish caterpillar with inverted 'Y' on head and 4 dots in square on 8th abdominal segment.",
                    "favored_by": "Warm dry spells during early vegetative growth (15-45 DAS)."
                }
            ],
            "nutritional_abiotic": [
                {
                    "condition": "Nitrogen Deficiency",
                    "symptoms": "Characteristic 'V-shaped' yellowing starting at leaf tip and progressing down the midrib of older leaves.",
                    "field_test": "Distinct inverted 'V' yellow chlorosis pattern along midrib while outer leaf margins remain green.",
                    "favored_by": "Waterlogging or insufficient basal/top-dress nitrogen."
                }
            ]
        }
    }
}


class SystematicDiagnosticEngine:
    """Clinical 8-step differential diagnostic protocol engine for crop pathology."""

    @classmethod
    def analyze_symptoms(
        cls,
        query: str,
        crop: Optional[str] = None,
        language: str = "en"
    ) -> Dict[str, Any]:
        """Executes multi-step clinical symptom triage and differential diagnosis."""
        q_lower = query.lower()

        # Step 1: Detect reported crop
        resolved_crop = (crop or "").lower()
        if not resolved_crop:
            for c_cand in ["paddy", "rice", "cotton", "chilli", "tomato", "wheat", "maize", "soybean", "groundnut", "arhar", "pigeonpea"]:
                if c_cand in q_lower:
                    resolved_crop = "paddy" if c_cand in ["paddy", "rice"] else c_cand
                    break
        if not resolved_crop:
            resolved_crop = "paddy"

        # Step 2: Separate symptom components
        observed_symptoms = []
        if any(w in q_lower for w in ["yellow", "yellowing", "pale", "పసుపు", "पीले", "पीला"]):
            observed_symptoms.append("Leaf chlorosis / yellowing")
        if any(w in q_lower for w in ["spot", "spots", "lesion", "lesions", "blotch", "మచ్చలు", "धब्बे"]):
            observed_symptoms.append("Necrotic foliar lesions or brown spots")
        if any(w in q_lower for w in ["insect", "insects", "bug", "bugs", "fly", "flies", "worm", "caterpillar", "పురుగు", "కీటకం", "कीट", "कीड़े"]):
            observed_symptoms.append("Insect pest presence on foliage or stem base")
        if any(w in q_lower for w in ["curl", "curling", "wrinkled", "ముడత", "मुड़ना"]):
            observed_symptoms.append("Leaf curling / puckering / distortion")
        if any(w in q_lower for w in ["wilt", "wilting", "drooping", "ఎండిపోవడం", "मुरझाना"]):
            observed_symptoms.append("Vascular wilting or plant drooping")
        if not observed_symptoms:
            observed_symptoms.append("Crop health abnormality reported")

        # Fetch candidate etiologies from knowledge base
        crop_data = DIAGNOSTIC_KNOWLEDGE_BASE.get(resolved_crop, DIAGNOSTIC_KNOWLEDGE_BASE["paddy"])
        leaf_kb = crop_data.get("leaf_yellowing", DIAGNOSTIC_KNOWLEDGE_BASE["paddy"]["leaf_yellowing"])

        pest_candidates = leaf_kb.get("entomological", [])
        disease_candidates = leaf_kb.get("pathological", [])
        abiotic_candidates = leaf_kb.get("nutritional_abiotic", [])

        # Differential reasoning comparing competing hypotheses
        differential_analysis = [
            f"FUNGAL ETIOLOGY: Leaf spots with concentric rings or halos (e.g. Blight or Brown Spot) spread via airborne spores in humid weather.",
            f"BACTERIAL ETIOLOGY: Water-soaked lesions turning straw-colored with wavy margins (e.g. Bacterial Leaf Blight or Bacterial Wilt). Distinct bacterial streaming test confirms diagnosis.",
            f"ENTOMOLOGICAL / PEST ETIOLOGY: Sap-sucking insects (planthoppers, jassids, aphids, thrips) cause hopper-burn or curling, while stem borers cause dead hearts.",
            f"NUTRITIONAL / ABIOTIC STRESS: General yellowing starting strictly from older bottom leaves indicates Nitrogen deficiency; 'V-shaped' chlorosis or interveinal yellowing indicates specific nutrient stress."
        ]

        # Field inspection methods
        field_tests = [
            "Bacterial Ooze Test: Cut a 2 cm piece of fresh leaf lesion and suspend in clear glass of water without shaking; milky white streaming confirms bacterial infection.",
            "Stem Splitting Check: Slice stem lengthwise at the collar region; brown/black internal vascular discoloration indicates fungal wilt (Fusarium) or stem borer tunneling frass.",
            "Underside 10x Lens Inspection: Examine leaf undersides for fine webs (spider mites), active nymphs (jassids/thrips), or whitefly clusters.",
            "Deficiency vs Disease Pattern: Nitrogen deficiency is uniform across older leaves without dark necrotic spots; viral diseases cause curling and vein clearing."
        ]

        # IPM and chemical intervention options
        ipm_recommendations = {
            "cultural": [
                "Remove and burn severely infected crop debris and weed hosts from field bunds.",
                "Avoid excessive split applications of urea/nitrogen, which produce succulent tissue highly prone to blast and sucking pests.",
                "Adopt Alternate Wetting & Drying (AWD) rather than continuous stagnant flooding to oxygenate roots and suppress planthoppers."
            ],
            "biological_mechanical": [
                "Soil treatment / foliar spray of Trichoderma harzianum or Pseudomonas fluorescens @ 5-10 g/L.",
                "Spray botanical Azadirachtin 1500 ppm (Neem oil) @ 2-3 ml per liter of water as an eco-friendly repellent.",
                "Install yellow and blue sticky traps (10-12 traps per acre) for monitoring and trapping whiteflies, thrips, and aphids."
            ],
            "chemical_safety_threshold": [
                "Apply chemicals ONLY when Economic Threshold Level (ETL) is exceeded (e.g., >5-10 sucking insects per hill/leaf, or >2-3% foliar infection).",
                "For Fungal Leaf Spot / Blight: Mancozeb 75% WP @ 2 g/L OR Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1 ml/L.",
                "For Sap-Sucking Pests: Pymetrozine 50% WG @ 120 g/acre OR Thiamethoxam 25% WG @ 0.3 g/L.",
                "SAFETY MANDATES: Wear protective face mask and gloves during spraying. Do NOT spray against wind direction. Strictly observe the 15-21 days Pre-Harvest Interval (PHI)."
            ]
        }

        clarifying_questions = [
            "Is the yellowing starting strictly from older bottom leaves, or on the newest upper leaves?",
            "Do the spots have concentric rings, a yellowish halo, or water-soaked wavy edges?",
            "When you inspect the base of the stems near the soil, do you see small brown insects clustered there?"
        ]

        return {
            "crop": resolved_crop,
            "observed_symptoms": observed_symptoms,
            "pest_candidates": pest_candidates,
            "disease_candidates": disease_candidates,
            "abiotic_candidates": abiotic_candidates,
            "differential_analysis": differential_analysis,
            "field_tests": field_tests,
            "ipm_recommendations": ipm_recommendations,
            "clarifying_questions": clarifying_questions,
            "professional_consultation": "If symptoms spread rapidly across more than 10-15% of your field area, immediately bring fresh plant samples in a clean bag to your local Krishi Vigyan Kendra (KVK) or Assistant Agricultural Officer (AAO)."
        }

    @classmethod
    def format_diagnostic_response(cls, diagnosis: Dict[str, Any], language: str = "en") -> str:
        """Formats the structured clinical diagnosis into an authoritative advisory."""
        crop_name = diagnosis.get("crop", "crop").title()
        symptoms = diagnosis.get("observed_symptoms", [])
        diffs = diagnosis.get("differential_analysis", [])
        tests = diagnosis.get("field_tests", [])
        ipm = diagnosis.get("ipm_recommendations", {})
        questions = diagnosis.get("clarifying_questions", [])

        if language == "te":
            lines = [
                f"🔬 **{crop_name} పంట సమగ్ర ఆరోగ్య నిర్ధారణ మరియు నివారణ సలహా:**\n",
                "⚠️ **గమనించిన లక్షణాలు:**"
            ]
            for s in symptoms:
                lines.append(f"• {s}")
            lines.append("\n⚖️ **భిన్న కారణాల సమగ్ర పరిశీలన (Differential Diagnosis):**")
            lines.append("మీరు తెలిపిన లక్షణాలకు బహుళ కారణాలు దోహదం చేసి ఉండవచ్చు (కేవలం ఊహాజనిత సంఖ్యలు కాకుండా శాస్త్రీయ విశ్లేషణ):")
            for d in diffs:
                lines.append(f"• {d}")
            lines.append("\n🧪 **క్షేత్రస్థాయి నిర్ధారణ పరీక్షలు (Field Inspection Methods):**")
            for t in tests:
                lines.append(f"• {t}")
            lines.append("\n🌿 **సమగ్ర సస్యరక్షణ చర్యలు (IPM Recommendations):**")
            lines.append("• **జీవ నియంత్రణ:** వేపనూనె (Azadirachtin 1500 ppm) లీటరు నీటికి 2-3 మి.లీ కలిపి పిచికారీ చేయండి. మిత్రపురుగులను కాపాడండి.")
            lines.append("• **బాధ్యతాయుత రసాయన నివారణ (తీవ్రత పరిమితి దాటినప్పుడు మాత్రమే):**")
            for c in ipm.get("chemical_safety_threshold", []):
                lines.append(f"  - {c}")
            lines.append(f"\n❓ **ఖచ్చితమైన నిర్ధారణకు ప్రశ్న:** {questions[0]}")
            lines.append(f"🏛️ **క్షేత్రస్థాయి సలహా:** {diagnosis['professional_consultation']}")
            return "\n".join(lines)

        elif language == "hi":
            lines = [
                f"🔬 **{crop_name} फसल स्वास्थ्य निदान एवं एकीकृत प्रबंधन परामर्श:**\n",
                "⚠️ **पहचाने गए लक्षण:**"
            ]
            for s in symptoms:
                lines.append(f"• {s}")
            lines.append("\n⚖️ **विभेदक निदान (Differential Diagnosis):**")
            lines.append("लक्षणों के आधार पर कई संभावित कारणों का वैज्ञानिक विश्लेषण:")
            for d in diffs:
                lines.append(f"• {d}")
            lines.append("\n🧪 **खेत पर जांच के तरीके (Field Inspection Methods):**")
            for t in tests:
                lines.append(f"• {t}")
            lines.append("\n🌿 **एकीकृत कीट व रोग प्रबंधन (IPM):**")
            lines.append("• **जैविक नियंत्रण:** नीम तेल (Azadirachtin 1500 ppm) 2-3 मिली/लीटर पानी में मिलाकर छिड़कें।")
            lines.append("• **रासायनिक उपचार (केवल आर्थिक सीमा स्तर ETL पार होने पर):**")
            for c in ipm.get("chemical_safety_threshold", []):
                lines.append(f"  - {c}")
            lines.append(f"\n❓ **सटीक पुष्टि के लिए प्रश्न:** {questions[0]}")
            lines.append(f"\n🏛️ **विशेषज्ञ परामर्श:** {diagnosis['professional_consultation']}")
            return "\n".join(lines)

        lines = [
            f"🔬 **Systematic Clinical Diagnosis for {crop_name}:**\n",
            "⚠️ **Identified Symptom Components:**"
        ]
        for s in symptoms:
            lines.append(f"• {s}")
        lines.append("\n⚖️ **Differential Diagnosis & Plausible Etiologies:**")
        for diff in diffs:
            lines.append(f"• {diff}")
        lines.append("\n🧪 **Actionable Field Inspection Methods:**")
        for t in tests:
            lines.append(f"• {t}")
        lines.append("\n🌿 **Evidence-Based Integrated Pest & Disease Management (IPM):**")
        lines.append("• **Cultural:** Clean field sanitation; avoid excess nitrogen; adopt AWD water management.")
        lines.append("• **Biological:** Spray Azadirachtin 1500 ppm @ 2-3 ml/L; soil apply Trichoderma / Pseudomonas.")
        lines.append("• **Approved Chemical Intervention (Strictly if ETL exceeded):**")
        for c in ipm.get("chemical_safety_threshold", []):
            lines.append(f"  - {c}")
        lines.append(f"\n❓ **Targeted Follow-Up Verification:** {questions[0]}")
        lines.append(f"\n🏛️ **Extension Advisory:** {diagnosis['professional_consultation']}")
        return "\n".join(lines)


diagnostic_engine = SystematicDiagnosticEngine()
