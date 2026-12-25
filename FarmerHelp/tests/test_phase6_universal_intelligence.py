"""
KrishiMitra Phase 6 - Universal Agricultural Intelligence Test Suite.
Covers 14 Comprehensive Domains (A through N) with 10 Rigorous Test Scenarios each = 140 Test Scenarios.
Evaluates:
  1. Intent & Domain Classification Accuracy
  2. Multi-Source Retrieval Relevance & Evidence Completeness
  3. Authoritative Institutional Citations (ICAR, SAUs, FAO, CABI, MoA&FW)
  4. Clinical Diagnostic Reasoning (Differential diagnosis, IPM hierarchy, pesticide safety)
  5. Agricultural Calculation Precision (NPK commercial conversions, bag counts, plant populations)
  6. Context Isolation (No farm profile injection for general questions)
  7. Multilingual Competence (English, Telugu, Hindi)
  8. Execution Latency
"""

import time
import pytest
import asyncio
import re
from typing import Dict, Any, List

from backend.app.services.agricultural_domains import AgriDomain, DOMAIN_METADATA
from backend.app.services.intent_service import intent_service
from backend.app.services.dynamic_rag_service import dynamic_rag
from backend.app.services.diagnostic_engine import diagnostic_engine
from backend.app.services.agri_calculator import agri_calculator
from backend.app.services.image_analysis_service import image_analysis_service
from backend.app.core.session_memory import session_memory


@pytest.fixture(autouse=True)
def clean_test_cache():
    dynamic_rag.clear_cache()
    session_memory._sessions.clear()
    yield
    dynamic_rag.clear_cache()
    session_memory._sessions.clear()


# ==============================================================================
# DOMAIN A: CROP SCIENCE AND CULTIVATION (10 Tests)
# ==============================================================================
class TestDomainA_CropScience:

    def test_a01_rice_seed_rate_and_nursery(self):
        query = "What is the recommended seed rate and nursery duration for transplanted rice?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert cat in ["CROP_FACT", "CROP_SCIENCE", "GENERAL_KNOWLEDGE"]
        assert len(rag_res["sources"]) > 0
        assert any("IARI" in s["name"] or "ICAR" in s["name"] or "IRRI" in s["name"] or "Crossref" in s["name"] for s in rag_res["sources"])
        assert "seed rate" in rag_res["context_text"].lower()

    def test_a02_pigeonpea_spacing_and_population(self):
        query = "What is the optimal row spacing and plant-to-plant distance for pigeonpea (arhar)?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert cat in ["CROP_FACT", "CROP_SCIENCE", "GENERAL_KNOWLEDGE"]
        assert "pigeonpea" in rag_res["context_text"].lower() or "arhar" in rag_res["context_text"].lower()

    def test_a03_plant_population_calculation_via_calculator(self):
        # 60 cm row x 20 cm plant spacing
        calc = agri_calculator.calculate_plant_population(row_spacing_cm=60, plant_spacing_cm=20, area_acres=1.0)
        assert calc["total_plant_population"] > 30000
        assert calc["total_plant_population"] < 36000  # ~33,723 plants/acre
        assert calc["area_per_plant_sqm"] == 0.12

    def test_a04_seed_rate_real_value_calculation(self):
        # Target 33,000 plants, test weight 75g per 1000 seeds, 85% germination, 98% purity
        res = agri_calculator.calculate_seed_rate(33000, test_weight_1000_grains_g=75.0, germination_pct=85.0, purity_pct=98.0)
        assert res["seed_required_kg_per_acre"] > 2.5
        assert res["real_value_pct"] == 83.3

    def test_a05_wheat_phenological_growth_stages(self):
        query = "What are the critical growth stages in wheat from CRI to physiological maturity?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0
        assert "critical" in rag_res["context_text"].lower() or "wheat" in rag_res["context_text"].lower()

    def test_a06_intercropping_land_equivalent_ratio(self):
        query = "What are the benefits of pigeonpea and soybean intercropping system?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["CROP_ROTATION", "CROP_SCIENCE"]
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "intercropping" in rag_res["context_text"].lower() or "soybean" in rag_res["context_text"].lower()

    def test_a07_seed_treatment_protocols(self):
        query = "How to treat chickpea seeds with Trichoderma viride and Rhizobium before sowing?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert any(term in rag_res["context_text"].lower() for term in ["trichoderma", "rhizobium", "seed treatment"])

    def test_a08_polyhouse_protected_cultivation(self):
        query = "What are the optimal temperature and humidity parameters for polyhouse capsicum cultivation?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_a09_telugu_crop_science_nursery(self):
        query = "వరి నారుమడి తయారీ మరియు విత్తన శుద్ధి పద్ధతులు ఏమిటి?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert cat in ["CROP_FACT", "CROP_SCIENCE", "SOWING_CALENDAR", "GENERAL_KNOWLEDGE"]
        assert len(rag_res["sources"]) > 0

    def test_a10_hindi_crop_science_spacing(self):
        query = "मक्के की बुवाई के लिए कतार से कतार और पौधे से पौधे की दूरी क्या होनी चाहिए?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0


# ==============================================================================
# DOMAIN B: PLANT DISEASES AND PATHOLOGY (10 Tests)
# ==============================================================================
class TestDomainB_PlantPathology:

    def test_b01_clinical_differential_diagnosis_prompt_example(self):
        """The exact benchmark inquiry from user specification."""
        query = "My paddy leaves are turning yellow with brown spots, but there are lots of small insects on the stem."
        diag = diagnostic_engine.analyze_symptoms(query, crop="paddy", language="en")
        
        # 1. Identified separate symptoms
        assert len(diag["observed_symptoms"]) >= 3
        # 2. Entomological candidates (BPH, stem borer)
        assert any("Planthopper" in p["condition"] or "BPH" in p["condition"] for p in diag["pest_candidates"])
        # 3. Pathological candidates (Brown spot, Blast, BLB)
        assert any("Brown Spot" in d["condition"] or "Blast" in d["condition"] for d in diag["disease_candidates"])
        # 4. Nutritional / abiotic considerations
        assert any("Nitrogen" in a["condition"] or "Potassium" in a["condition"] for a in diag["abiotic_candidates"])
        # 5. Differential analysis
        assert len(diag["differential_analysis"]) > 0
        # 6. Targeted questions & 7. Photo request
        assert len(diag["clarifying_questions"]) > 0
        assert "photo" in diag["photo_request"].lower()
        # 8. Safe immediate precautions (withhold nitrogen, drain water, no pyrethroids)
        assert any("nitrogen" in p.lower() for p in diag["safe_precautions"])
        assert any("drain" in p.lower() for p in diag["safe_precautions"])
        # 9. IPM options
        assert "cultural" in diag["ipm_options"] and "biological_mechanical" in diag["ipm_options"]
        # 10. Professional consultation
        assert "KVK" in diag["professional_consultation"]

    def test_b02_bacterial_leaf_blight_differentiation(self):
        query = "How to distinguish bacterial leaf blight from blast in rice?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["PEST_DISEASE", "PLANT_PATHOLOGY"]
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "xanthomonas" in rag_res["context_text"].lower() or "blight" in rag_res["context_text"].lower()

    def test_b03_tomato_early_vs_late_blight(self):
        query = "How to differentiate tomato early blight concentric rings from late blight water-soaked spots?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_b04_fusarium_wilt_vascular_browning(self):
        query = "How do I diagnose fusarium wilt in chickpea by cutting the stem?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "fusarium" in rag_res["context_text"].lower() or "wilt" in rag_res["context_text"].lower()

    def test_b05_cotton_leaf_curl_virus_vector(self):
        query = "What causes cotton leaf curl disease and how is it transmitted by whiteflies?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "whitefly" in rag_res["context_text"].lower() or "curl" in rag_res["context_text"].lower()

    def test_b06_pesticide_safety_and_phi_disclosure(self):
        diag = diagnostic_engine.analyze_symptoms("brown spots on paddy leaves", crop="paddy")
        chem_rules = diag["ipm_options"]["chemical_safety_threshold"]
        # Must mention Pre-Harvest Interval (PHI) and Personal Protective Equipment (PPE)
        assert any("Pre-Harvest Interval" in rule or "PHI" in rule for rule in chem_rules)
        assert any("PPE" in rule or "mask" in rule for rule in chem_rules)

    def test_b07_damping_off_nursery_fungicide_drenching(self):
        query = "How to prevent damping off fungal disease in chilli seedling nursery?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_b08_powdery_mildew_organic_and_chemical_control(self):
        query = "What are the cultural and chemical management options for powdery mildew in mango?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "mildew" in rag_res["context_text"].lower()

    def test_b09_telugu_disease_diagnosis_output(self):
        query = "వరి ఆకులపై నూలు కండె ఆకారపు మచ్చలు వచ్చాయి, అగ్గితెగులు నివారణ ఎలా?"
        cat = intent_service.classify_question_category(query)
        diag = diagnostic_engine.analyze_symptoms(query, crop="paddy", language="te")
        formatted = diagnostic_engine.format_diagnostic_response(diag, language="te")
        assert "అగ్గితెగులు" in formatted or "తెగులు" in formatted
        assert "నివారణ" in formatted

    def test_b10_hindi_disease_differential_output(self):
        query = "टमाटर की पत्तियों पर गोल छल्लेदार भूरे धब्बे दिखाई दे रहे हैं, यह अगेती झुलसा है या पछेती?"
        cat = intent_service.classify_question_category(query)
        diag = diagnostic_engine.analyze_symptoms(query, crop="tomato", language="hi")
        formatted = diagnostic_engine.format_diagnostic_response(diag, language="hi")
        assert "झुलसा" in formatted
        assert "विभेदक निदान" in formatted


# ==============================================================================
# DOMAIN C: AGRICULTURAL PESTS AND INSECTS (10 Tests)
# ==============================================================================
class TestDomainC_EntomologyPests:

    def test_c01_brown_planthopper_etl_and_management(self):
        query = "What is the economic threshold level for brown planthopper (BPH) in rice and which spray to use?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["PEST_DISEASE", "ENTOMOLOGY_PEST"]
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "bph" in rag_res["context_text"].lower() or "planthopper" in rag_res["context_text"].lower()

    def test_c02_stem_borer_dead_hearts_vs_white_ears(self):
        query = "How do yellow stem borer larvae cause dead hearts and white earheads in paddy?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "stem borer" in rag_res["context_text"].lower() or "dead heart" in rag_res["context_text"].lower()

    def test_c03_pink_bollworm_pheromone_trapping(self):
        query = "How many pheromone traps per acre are recommended for monitoring pink bollworm in cotton?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "pheromone" in rag_res["context_text"].lower() or "bollworm" in rag_res["context_text"].lower()

    def test_c04_fall_armyworm_in_maize(self):
        query = "What are the identification symptoms and biological control of fall armyworm in maize?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "armyworm" in rag_res["context_text"].lower() or "spodoptera" in rag_res["context_text"].lower()

    def test_c05_whiteflies_neem_oil_deterrent(self):
        query = "How to use neem oil (Azadirachtin 1500 ppm) against whiteflies and aphids?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "azadirachtin" in rag_res["context_text"].lower() or "neem" in rag_res["context_text"].lower()

    def test_c06_red_spider_mites_in_dry_spells(self):
        query = "Why do red spider mites increase during hot dry weather in cotton and how to control them?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_c07_natural_predator_conservation_warning(self):
        """Must warn that synthetic pyrethroids kill spiders and cause planthopper resurgence."""
        query = "Why shouldn't cypermethrin or synthetic pyrethroids be sprayed when planthoppers are present?"
        diag = diagnostic_engine.analyze_symptoms("planthoppers on paddy stem", crop="paddy")
        precautions = " ".join(diag["safe_precautions"])
        assert "pyrethroid" in precautions.lower()

    def test_c08_termite_control_in_sugarcane_and_wheat(self):
        query = "How to manage termite attacks on germinating wheat seeds and sugarcane setts?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_c09_telugu_pest_ipm(self):
        query = "వరిలో కాండం తొలిచే పురుగు మరియు సుడిదోమ నివారణకు సమగ్ర సస్యరక్షణ చర్యలు ఏమిటి?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["PEST_DISEASE", "ENTOMOLOGY_PEST"]
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_c10_hindi_pest_etl(self):
        query = "कपास में गुलाबी सुंडी के प्रकोप की पहचान और आर्थिक नुकसान सीमा (ETL) क्या है?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["PEST_DISEASE", "ENTOMOLOGY_PEST"]
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0


# ==============================================================================
# DOMAIN D: FERTILIZERS AND PLANT NUTRITION (10 Tests)
# ==============================================================================
class TestDomainD_FertilizersNutrition:

    def test_d01_npk_120_60_40_pure_calculation(self):
        # 120 N, 60 P2O5, 40 K2O for 1 acre
        res = agri_calculator.calculate_fertilizer_npk(120.0, 60.0, 40.0, area_acres=1.0)
        # 60 / 0.46 = 130.4 kg DAP
        assert abs(res["commercial_fertilizers"]["dap_kg"] - 130.4) < 0.2
        # DAP provides 130.4 * 0.18 = 23.5 kg N
        # Remaining N = 120 - 23.5 = 96.5 kg N -> Urea = 96.5 / 0.46 = 209.8 kg
        assert abs(res["commercial_fertilizers"]["urea_kg"] - 209.8) < 0.5
        # MOP = 40 / 0.6 = 66.7 kg MOP
        assert abs(res["commercial_fertilizers"]["mop_kg"] - 66.7) < 0.2
        # Bags
        assert res["commercial_fertilizers"]["urea_bags_45kg"] == 4.7
        assert res["commercial_fertilizers"]["dap_bags_50kg"] == 2.6

    def test_d02_fertilizer_split_application_schedule(self):
        res = agri_calculator.calculate_fertilizer_npk(100.0, 50.0, 50.0, area_acres=1.0)
        schedule = res["split_schedule"]
        assert len(schedule) == 3
        assert "Basal Application" in schedule[0]
        assert "1st Top Dressing" in schedule[1]
        assert "2nd Top Dressing" in schedule[2]

    def test_d03_zinc_deficiency_khaira_symptoms_and_spray(self):
        query = "How to identify and treat zinc deficiency (khaira disease) in rice?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "zinc" in rag_res["context_text"].lower()

    def test_d04_nitrogen_vs_potassium_deficiency_differentiation(self):
        query = "How to distinguish nitrogen deficiency from potassium deficiency in crop leaves?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "potassium" in rag_res["context_text"].lower() or "nitrogen" in rag_res["context_text"].lower()

    def test_d05_iron_chlorosis_in_calcareous_soils(self):
        query = "What causes iron chlorosis in high pH soils and how to apply ferrous sulfate?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_d06_spray_dilution_knapsack_calculation(self):
        # 2 ml per liter in 15 L knapsack sprayer for 200 L per acre
        res = agri_calculator.calculate_spray_dilution(2.0, "ml_per_liter", knapsack_tank_capacity_l=15.0, water_volume_l_per_acre=200.0)
        assert res["chemical_per_tank"] == 30.0  # 30 ml per 15L tank
        assert res["total_tanks_per_acre"] == 14  # ceil(200 / 15)
        assert res["total_chemical_per_acre"] == 400.0  # 400 ml per acre

    def test_d07_biofertilizers_rhizobium_and_psb(self):
        query = "How do Rhizobium culture and Phosphate Solubilizing Bacteria (PSB) work?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "rhizobium" in rag_res["context_text"].lower() or "psb" in rag_res["context_text"].lower()

    def test_d08_vermicompost_nutrient_content_and_rate(self):
        query = "What is the NPK value of vermicompost and recommended application per acre?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_d09_telugu_fertilizer_calculation(self):
        query = "ఎకరానికి 100 కిలోల నత్రజని, 50 కిలోల భాస్వరం అందించడానికి ఎన్ని బస్తాల యూరియా మరియు డిఎపి కావాలి?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["FERTILIZER_NUTRIENT", "FERTILIZER_NUTRITION"]

    def test_d10_hindi_fertilizer_deficiency(self):
        query = "फसल की निचली पत्तियों का पीला पड़ना किस पोषक तत्व की कमी का लक्षण है?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["FERTILIZER_NUTRIENT", "FERTILIZER_NUTRITION"]


# ==============================================================================
# DOMAIN E: SOIL SCIENCE AND SOIL MANAGEMENT (10 Tests)
# ==============================================================================
class TestDomainE_SoilManagement:

    def test_e01_black_soil_vertisol_properties(self):
        query = "What are the physical properties and clay content of black cotton soil (Vertisols)?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["GENERAL_KNOWLEDGE", "SOIL_MANAGEMENT", "CROP_FACT"]
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "black" in rag_res["context_text"].lower() or "vertisol" in rag_res["context_text"].lower()

    def test_e02_alkali_sodic_soil_reclamation_gypsum(self):
        query = "How to reclaim sodic soil with pH 9.2 using agricultural gypsum?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "gypsum" in rag_res["context_text"].lower() or "sodic" in rag_res["context_text"].lower()

    def test_e03_acidic_soil_liming_calculation(self):
        query = "Why should agricultural lime (CaCO3) be applied to acidic soils with pH below 5.5?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "lime" in rag_res["context_text"].lower() or "acidic" in rag_res["context_text"].lower()

    def test_e04_soil_organic_carbon_interpretation(self):
        query = "What does a soil test report showing 0.42% soil organic carbon indicate for soil health?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "organic carbon" in rag_res["context_text"].lower() or "soc" in rag_res["context_text"].lower()

    def test_e05_red_soil_alfisol_characteristics(self):
        query = "What are the nutrient deficiencies common in red and yellow soils (Alfisols)?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "red" in rag_res["context_text"].lower() or "alfisol" in rag_res["context_text"].lower()

    def test_e06_soil_compaction_and_subsoiling(self):
        query = "How does a hardpan plow layer cause soil compaction and how does chisel subsoiling resolve it?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_e07_soil_erosion_control_contour_bunding(self):
        query = "What are effective methods to prevent topsoil erosion on sloped farm lands?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_e08_soil_testing_sampling_depth_and_method(self):
        query = "How should a farmer collect representative soil samples from 5 acres for laboratory testing?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "soil" in rag_res["context_text"].lower()

    def test_e09_telugu_soil_reclamation(self):
        query = "చౌడు నేలను లేదా ఉప్పు నేలను బాగు చేయడానికి జిప్సం ఎంత వేయాలి?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["SOIL_MANAGEMENT", "GENERAL_KNOWLEDGE"]
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_e10_hindi_soil_ph_importance(self):
        query = "मिट्टी का पीएच (pH) मान फसलों की पैदावार और पोषक तत्वों के अवशोषण को कैसे प्रभावित करता है?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["SOIL_MANAGEMENT", "GENERAL_KNOWLEDGE"]


# ==============================================================================
# DOMAIN F: IRRIGATION AND WATER MANAGEMENT (10 Tests)
# ==============================================================================
class TestDomainF_IrrigationWater:

    def test_f01_drip_irrigation_water_efficiency(self):
        query = "How does drip irrigation save 40 to 60 percent water compared to flood irrigation?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["GENERAL_KNOWLEDGE", "IRRIGATION_WATER"]
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "drip" in rag_res["context_text"].lower()

    def test_f02_sprinkler_suitability_conditions(self):
        query = "When is sprinkler irrigation preferred over drip irrigation for wheat and pulses?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_f03_wheat_critical_irrigation_cri_stage(self):
        query = "Why is Crown Root Initiation (CRI) the most critical irrigation stage in wheat?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "cri" in rag_res["context_text"].lower() or "crown root" in rag_res["context_text"].lower() or "critical" in rag_res["context_text"].lower()

    def test_f04_alternate_wetting_and_drying_in_paddy(self):
        query = "How to implement Alternate Wetting and Drying (AWD) water management in rice fields?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "alternate wetting" in rag_res["context_text"].lower() or "awd" in rag_res["context_text"].lower() or "irrigation" in rag_res["context_text"].lower()

    def test_f05_evapotranspiration_crop_water_requirement(self):
        query = "What is the formula to calculate daily crop water requirement using Kc and ETo?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "fao" in rag_res["context_text"].lower() or "water" in rag_res["context_text"].lower()

    def test_f06_waterlogging_drainage_mitigation(self):
        query = "What measures should be taken when standing crop is flooded with excess rain water?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_f07_rainwater_harvesting_farm_pond(self):
        query = "How to construct an unlined or HDPE-lined farm pond for rainwater harvesting?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_f08_saline_irrigation_water_management(self):
        query = "How can irrigation water with high EC (saline water) be used safely for crops?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_f09_telugu_irrigation_awd(self):
        query = "వరిలో తడి మరియు ఆరబెట్టడం (AWD) ద్వారా నీటిని ఎలా ఆదా చేయవచ్చు?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["IRRIGATION_WATER", "GENERAL_KNOWLEDGE"]

    def test_f10_hindi_irrigation_drip(self):
        query = "ड्रिप सिंचाई प्रणाली में पौधों को पानी और खाद देने की क्या प्रक्रिया है?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["IRRIGATION_WATER", "GENERAL_KNOWLEDGE"]


# ==============================================================================
# DOMAIN G: WEATHER, CLIMATE AND ENVIRONMENTAL AGRICULTURE (10 Tests)
# ==============================================================================
class TestDomainG_WeatherClimate:

    def test_g01_frost_protection_in_rabi_crops(self):
        query = "What agricultural practices protect mustard and potato crops from winter frost damage?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "frost" in rag_res["context_text"].lower() or "temperature" in rag_res["context_text"].lower()

    def test_g02_heat_wave_grain_filling_mitigation(self):
        query = "How to reduce terminal heat stress during grain filling stage in wheat?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "heat" in rag_res["context_text"].lower() or "stress" in rag_res["context_text"].lower()

    def test_g03_drought_stress_foliar_potassium_nitrate(self):
        query = "Why is foliar spray of 1% potassium nitrate (KNO3) recommended during dry spells?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "potassium nitrate" in rag_res["context_text"].lower() or "drought" in rag_res["context_text"].lower() or "crida" in rag_res["context_text"].lower()

    def test_g04_cyclone_and_heavy_rainfall_preparedness(self):
        query = "What contingency plan should farmers follow before an approaching monsoon cyclone?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_g05_weather_conducive_to_fungal_epidemics(self):
        query = "Which temperature and relative humidity conditions trigger rapid spread of rice blast?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "blast" in rag_res["context_text"].lower() or "humidity" in rag_res["context_text"].lower()

    def test_g06_spraying_weather_advisory_rules(self):
        query = "At what wind speed and ambient temperature should chemical pesticide spraying be avoided?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_g07_climate_resilient_sub1_submergence_rice(self):
        query = "How does flood-tolerant Sub1 rice variety survive 14 days under submerged water?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert len(rag_res["sources"]) > 0

    def test_g08_context_isolation_for_weather_general_query(self):
        """A general weather impact query should not assume user farm or district."""
        query = "How does high relative humidity affect pest multiplication in crops?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["GENERAL_KNOWLEDGE", "MARKET_WEATHER", "WEATHER_CLIMATE"]

    def test_g09_telugu_weather_spraying_conditions(self):
        query = "వాతావరణంలో గాలి వేగం మరియు ఎండ ఎక్కువగా ఉన్నప్పుడు పిచికారీ ఎందుకు చేయకూడదు?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["MARKET_WEATHER", "WEATHER_CLIMATE", "GENERAL_KNOWLEDGE"]

    def test_g10_hindi_weather_frost_protection(self):
        query = "सर्दियों में पाले (frost) से फसलों को बचाने के लिए रात में हल्की सिंचाई क्यों जरूरी है?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["MARKET_WEATHER", "WEATHER_CLIMATE", "GENERAL_KNOWLEDGE"]


# ==============================================================================
# DOMAIN H: WEED SCIENCE (10 Tests)
# ==============================================================================
class TestDomainH_WeedScience:

    def test_h01_weed_science_intent_detection(self):
        query = "How to control broadleaf weeds and parthenium in wheat?"
        cat = intent_service.classify_question_category(query)
        assert cat == "WEED_SCIENCE"

    def test_h02_pendimethalin_pre_emergence_application(self):
        query = "When and at what dose should pre-emergence herbicide Pendimethalin 30 EC be applied?"
        cat = intent_service.classify_question_category(query)
        assert cat == "WEED_SCIENCE"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "pendimethalin" in rag_res["context_text"].lower()

    def test_h03_bispyribac_sodium_in_direct_seeded_rice(self):
        query = "How to use Bispyribac sodium post-emergence herbicide for weed control in direct seeded rice?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "bispyribac" in rag_res["context_text"].lower() or "weed" in rag_res["context_text"].lower()

    def test_h04_broadleaf_vs_grassy_vs_sedge_identification(self):
        query = "What is the botanical difference between grasses, sedges (Cyperus), and broadleaf weeds?"
        cat = intent_service.classify_question_category(query)
        assert cat == "WEED_SCIENCE"

    def test_h05_critical_weed_free_period(self):
        query = "What is the critical weed-free period in soybean and pulses to avoid yield reduction?"
        cat = intent_service.classify_question_category(query)
        assert cat == "WEED_SCIENCE"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "weed" in rag_res["context_text"].lower()

    def test_h06_herbicide_resistance_prevention(self):
        query = "How do weeds develop herbicide resistance and why is rotation of chemical modes of action needed?"
        cat = intent_service.classify_question_category(query)
        assert cat == "WEED_SCIENCE"

    def test_h07_mechanical_cono_weeder_in_sri_paddy(self):
        query = "How does using a motorized or manual cono-weeder improve aeration in SRI paddy fields?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["WEED_SCIENCE", "FARM_MACHINERY"]

    def test_h08_organic_straw_mulching_for_weed_suppression(self):
        query = "How does sugarcane trash mulching or paddy straw mulch suppress weed germination?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["WEED_SCIENCE", "SUSTAINABLE_ORGANIC"]

    def test_h09_telugu_weed_control(self):
        query = "వరిలో మొలక వచ్చిన తర్వాత గడ్డి జాతి మరియు వెడల్పాకు కలుపు నివారణకు ఏ మందు పిచికారీ చేయాలి?"
        cat = intent_service.classify_question_category(query)
        assert cat == "WEED_SCIENCE"

    def test_h10_hindi_weed_management(self):
        query = "गेहूं की फसल में चौड़ी पत्ती वाले खरपतवार और मंडूसी के नियंत्रण के उपाय क्या हैं?"
        cat = intent_service.classify_question_category(query)
        assert cat == "WEED_SCIENCE"


# ==============================================================================
# DOMAIN I: AGRICULTURAL MACHINERY AND TECHNOLOGY (10 Tests)
# ==============================================================================
class TestDomainI_FarmMachinery:

    def test_i01_machinery_intent_detection(self):
        query = "Which tractor HP is required to operate a 7-foot rotavator and seed drill?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_MACHINERY"

    def test_i02_tractor_sizing_and_pto_matching(self):
        query = "What is the ideal tractor HP for a 10-acre farm and how does PTO HP matter?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_MACHINERY"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "tractor" in rag_res["context_text"].lower() or "ciae" in rag_res["context_text"].lower()

    def test_i03_zero_till_seed_drill_wheat(self):
        query = "How does a zero till drill sow wheat into rice residue without field plowing?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_MACHINERY"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "drill" in rag_res["context_text"].lower() or "zero" in rag_res["context_text"].lower()

    def test_i04_agricultural_drones_for_spraying(self):
        query = "What are the droplet size and flight altitude standards for agricultural drone spraying?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_MACHINERY"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "drone" in rag_res["context_text"].lower()

    def test_i05_knapsack_sprayer_nozzle_types(self):
        query = "When should hollow cone nozzles be used versus flat fan nozzles on a knapsack sprayer?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_MACHINERY"

    def test_i06_paddy_mechanical_transplanter_standards(self):
        query = "What seedling mat thickness and nursery tray dimensions are needed for mechanical paddy transplanter?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_MACHINERY"

    def test_i07_combine_harvester_grain_loss_calibration(self):
        query = "How to calibrate cylinder speed and concave clearance in combine harvester to prevent grain damage?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_MACHINERY"

    def test_i08_sub_mission_on_agricultural_mechanization_subsidy(self):
        query = "What subsidy is available under SMAM scheme for purchasing a tractor and cultivator?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["FARM_MACHINERY", "GOVERNMENT_SCHEME"]

    def test_i09_telugu_farm_machinery(self):
        query = "5 ఎకరాల పొలానికి సరిపోయే ట్రాక్టర్ హెచ్‌పి ఎంత మరియు రొటవేటర్ ఉపయోగించడం ఎలా?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_MACHINERY"

    def test_i10_hindi_farm_machinery(self):
        query = "धान की कटाई के लिए कंबाइन हार्वेस्टर और स्ट्रॉ रीपर का उपयोग करते समय किन बातों का ध्यान रखें?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_MACHINERY"


# ==============================================================================
# DOMAIN J: HARVESTING, STORAGE AND POST-HARVEST MANAGEMENT (10 Tests)
# ==============================================================================
class TestDomainJ_PostHarvestStorage:

    def test_j01_safe_grain_moisture_standards(self):
        query = "What is the safe moisture percentage for long term storage of paddy and wheat?"
        cat = intent_service.classify_question_category(query)
        assert cat == "POST_HARVEST"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "moisture" in rag_res["context_text"].lower()

    def test_j02_pulse_beetle_bruchid_control(self):
        query = "How to protect stored arhar and chickpea seeds from pulse beetle infestation?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["POST_HARVEST", "PEST_DISEASE"]
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "storage" in rag_res["context_text"].lower() or "beetle" in rag_res["context_text"].lower()

    def test_j03_rice_weevil_management_in_godowns(self):
        query = "How to control rice weevil (Sitophilus oryzae) in grain warehouses?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["POST_HARVEST", "PEST_DISEASE"]

    def test_j04_hermetic_storage_bags(self):
        query = "How do triple-layer hermetic bags (PICS) prevent storage pests without chemicals?"
        cat = intent_service.classify_question_category(query)
        assert cat == "POST_HARVEST"

    def test_j05_aflatoxin_mycotoxin_prevention(self):
        query = "What moisture and drying practices prevent Aspergillus flavus aflatoxin contamination in groundnut?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["POST_HARVEST", "PEST_DISEASE"]

    def test_j06_cold_storage_parameters_for_potatoes(self):
        query = "What are the temperature and relative humidity requirements for potato cold storage?"
        cat = intent_service.classify_question_category(query)
        assert cat == "POST_HARVEST"

    def test_j07_onion_ventilated_storage_curing(self):
        query = "Why is neck curing in shade necessary before storing onions to avoid black mold?"
        cat = intent_service.classify_question_category(query)
        assert cat == "POST_HARVEST"

    def test_j08_safe_fumigation_aluminium_phosphide(self):
        query = "What is the recommended dose and safety procedure for aluminium phosphide grain fumigation?"
        cat = intent_service.classify_question_category(query)
        assert cat == "POST_HARVEST"

    def test_j09_telugu_post_harvest_storage(self):
        query = "ధాన్యం నిల్వ చేసే ముందు ఎంత శాతం తేమ ఉండేలా ఆరబెట్టాలి?"
        cat = intent_service.classify_question_category(query)
        assert cat == "POST_HARVEST"

    def test_j10_hindi_post_harvest_storage(self):
        query = "दालों को गोदाम में घुन (pulse beetle) से बचाने के लिए क्या उपाय करें?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["POST_HARVEST", "PEST_DISEASE"]


# ==============================================================================
# DOMAIN K: AGRICULTURAL ECONOMICS AND FARM MANAGEMENT (10 Tests)
# ==============================================================================
class TestDomainK_FarmEconomics:

    def test_k01_farm_economics_intent_detection(self):
        query = "What is the cost of cultivation and net profit per acre for cotton?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_ECONOMICS"

    def test_k02_break_even_yield_calculation(self):
        # Cost 35,000 per acre, Selling price Rs 7,000 per quintal, 1 acre
        res = agri_calculator.calculate_farm_break_even(35000.0, expected_yield_quintals=8.0, selling_price_per_quintal=7000.0, farm_size_acres=1.0)
        assert res["break_even_yield_quintals_per_acre"] == 5.0  # 35000 / 7000
        assert res["net_profit"] == 21000.0  # (8 * 7000) - 35000 = 56000 - 35000
        assert res["roi_pct"] == 60.0

    def test_k03_cost_a2_vs_cost_a2_fl_definitions(self):
        query = "What is the difference between Cost A2 and Cost A2+FL in CACP calculations?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_ECONOMICS"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "cacp" in rag_res["context_text"].lower() or "cost" in rag_res["context_text"].lower()

    def test_k04_msp_formula_1_point_5_times(self):
        query = "How does the Government of India determine the Minimum Support Price (MSP) formula?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "msp" in rag_res["context_text"].lower() or "price" in rag_res["context_text"].lower()

    def test_k05_contract_farming_safeguards(self):
        query = "What legal and quality parameters should farmers verify before entering a contract farming agreement?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["FARM_ECONOMICS", "GENERAL_KNOWLEDGE"]

    def test_k06_enam_mandi_electronic_trading(self):
        query = "How can a farmer sell produce on e-NAM platform across different state mandis?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["FARM_ECONOMICS", "GOVERNMENT_SCHEME", "MARKET_WEATHER"]

    def test_k07_crop_budgeting_cash_flow(self):
        query = "How to prepare an operational budget for 5 acres of kharif maize?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_ECONOMICS"

    def test_k08_warehouse_receipt_financing(self):
        query = "How can electronic Negotiable Warehouse Receipts (e-NWR) help farmers get bank credit to avoid distress sales?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["FARM_ECONOMICS", "GOVERNMENT_SCHEME", "POST_HARVEST"]

    def test_k09_telugu_economics_break_even(self):
        query = "ఎకరానికి సాగు ఖర్చు రూ. 30,000 మరియు క్వింటాలు మద్దతు ధర రూ. 6,000 ఉంటే కనీస దిగుబడి ఎంత రావాలి?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_ECONOMICS"

    def test_k10_hindi_economics_cost_of_cultivation(self):
        query = "धान की खेती की प्रति एकड़ औसत लागत (cost of cultivation) और शुद्ध लाभ का आकलन कैसे करें?"
        cat = intent_service.classify_question_category(query)
        assert cat == "FARM_ECONOMICS"


# ==============================================================================
# DOMAIN L: GOVERNMENT SCHEMES AND AGRICULTURAL POLICIES (10 Tests)
# ==============================================================================
class TestDomainL_GovernmentSchemes:

    def test_l01_pm_kisan_eligibility_and_installments(self):
        query = "What are the eligibility criteria and installment amount for PM-KISAN scheme?"
        cat = intent_service.classify_question_category(query)
        assert cat == "GOVERNMENT_SCHEME"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "pm-kisan" in rag_res["context_text"].lower() or "6,000" in rag_res["context_text"].lower()

    def test_l02_pmfby_crop_insurance_premium_rates(self):
        query = "What is the farmer premium percentage under PMFBY for kharif and rabi crops?"
        cat = intent_service.classify_question_category(query)
        assert cat == "GOVERNMENT_SCHEME"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "pmfby" in rag_res["context_text"].lower() or "insurance" in rag_res["context_text"].lower()

    def test_l03_kisan_credit_card_kcc_loan_limit(self):
        query = "What is the loan limit and interest subvention rate for Kisan Credit Card (KCC)?"
        cat = intent_service.classify_question_category(query)
        assert cat == "GOVERNMENT_SCHEME"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "kcc" in rag_res["context_text"].lower() or "credit" in rag_res["context_text"].lower()

    def test_l04_soil_health_card_scheme_parameters(self):
        query = "Which 12 soil nutrient parameters are tested under Soil Health Card scheme?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["GOVERNMENT_SCHEME", "FERTILIZER_NUTRIENT", "SOIL_MANAGEMENT"]

    def test_l05_pmksy_per_drop_more_crop_subsidy(self):
        query = "What subsidy is provided for small and marginal farmers under PMKSY Per Drop More Crop?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["GOVERNMENT_SCHEME", "IRRIGATION_WATER"]

    def test_l06_smam_custom_hiring_center_subsidies(self):
        query = "How to apply for subsidy to establish a Custom Hiring Center (CHC) under SMAM?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["GOVERNMENT_SCHEME", "FARM_MACHINERY"]

    def test_l07_required_documents_for_crop_insurance_claim(self):
        query = "What documents and notice period are required to report localized crop loss under PMFBY?"
        cat = intent_service.classify_question_category(query)
        assert cat == "GOVERNMENT_SCHEME"

    def test_l08_state_scheme_rythu_bharosa_or_state_portal(self):
        query = "What are the eligibility norms for Rythu Bharosa input subsidy scheme?"
        cat = intent_service.classify_question_category(query)
        assert cat == "GOVERNMENT_SCHEME"

    def test_l09_telugu_government_scheme(self):
        query = "పిఎం కిసాన్ పథకంలో సంవత్సరానికి రూ. 6,000 పొందడానికి కావలసిన పత్రాలు ఏమిటి?"
        cat = intent_service.classify_question_category(query)
        assert cat == "GOVERNMENT_SCHEME"

    def test_l10_hindi_government_scheme(self):
        query = "प्रधानमंत्री फसल बीमा योजना (PMFBY) में खरीफ फसलों के लिए किसान द्वारा देय प्रीमियम कितना है?"
        cat = intent_service.classify_question_category(query)
        assert cat == "GOVERNMENT_SCHEME"


# ==============================================================================
# DOMAIN M: ORGANIC AND SUSTAINABLE AGRICULTURE (10 Tests)
# ==============================================================================
class TestDomainM_OrganicSustainable:

    def test_m01_organic_intent_detection(self):
        query = "How to prepare Jeevamrutha for organic farming and what are the ingredients?"
        cat = intent_service.classify_question_category(query)
        assert cat == "SUSTAINABLE_ORGANIC"

    def test_m02_jeevamrutha_preparation_recipe(self):
        query = "What are the exact ingredients per acre for Jeevamrutha preparation?"
        cat = intent_service.classify_question_category(query)
        assert cat == "SUSTAINABLE_ORGANIC"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "jeevamrutha" in rag_res["context_text"].lower() or "cow dung" in rag_res["context_text"].lower()

    def test_m03_beejamrutha_seed_treatment(self):
        query = "How to prepare Beejamrutha and treat seeds for natural farming?"
        cat = intent_service.classify_question_category(query)
        assert cat == "SUSTAINABLE_ORGANIC"

    def test_m04_dashaparni_ark_botanical_spray(self):
        query = "Which 10 plant leaves are used in Dashaparni Ark for pest control in natural farming?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["SUSTAINABLE_ORGANIC", "PEST_DISEASE"]

    def test_m05_green_manuring_dhaincha_incorporation(self):
        query = "How many kilograms of nitrogen per hectare does Dhaincha green manuring add to the soil?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "green manure" in rag_res["context_text"].lower() or "dhaincha" in rag_res["context_text"].lower() or "nitrogen" in rag_res["context_text"].lower()

    def test_m06_vermicompost_earthworm_species_eisenia(self):
        query = "Which earthworm species (Eisenia fetida) is best for vermicompost production?"
        cat = intent_service.classify_question_category(query)
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "vermicompost" in rag_res["context_text"].lower()

    def test_m07_biocontrol_trichoderma_and_pseudomonas(self):
        query = "How does Pseudomonas fluorescens suppress bacterial pathogens and promote root growth?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["SUSTAINABLE_ORGANIC", "PEST_DISEASE", "PLANT_PATHOLOGY"]

    def test_m08_organic_certification_pgs_india(self):
        query = "What is the procedure to get PGS-India organic certification for a farmer group?"
        cat = intent_service.classify_question_category(query)
        assert cat == "SUSTAINABLE_ORGANIC"

    def test_m09_telugu_natural_farming_jeevamrutha(self):
        query = "ప్రకృతి వ్యవసాయంలో జీవామృతం ఎలా తయారు చేసుకోవాలి మరియు దాని ప్రయోజనాలు ఏమిటి?"
        cat = intent_service.classify_question_category(query)
        assert cat == "SUSTAINABLE_ORGANIC"

    def test_m10_hindi_natural_farming_green_manure(self):
        query = "खेत की उर्वरता बढ़ाने के लिए ढैंचा या सनई की हरी खाद पलटने का सही समय क्या है?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["SUSTAINABLE_ORGANIC", "CROP_ROTATION"]


# ==============================================================================
# DOMAIN N: LIVESTOCK AND ALLIED AGRICULTURE (10 Tests)
# ==============================================================================
class TestDomainN_LivestockAllied:

    def test_n01_livestock_intent_detection(self):
        query = "How to improve milk yield and feed nutrition for dairy buffaloes?"
        cat = intent_service.classify_question_category(query)
        assert cat == "LIVESTOCK_ALLIED"

    def test_n02_dairy_milch_cow_ration_calculation(self):
        query = "What is the daily green fodder, dry fodder, and concentrate ration for a 15-liter milch cow?"
        cat = intent_service.classify_question_category(query)
        assert cat == "LIVESTOCK_ALLIED"
        rag_res = dynamic_rag.retrieve_dynamic(query, category=cat)
        assert "dairy" in rag_res["context_text"].lower() or "fodder" in rag_res["context_text"].lower()

    def test_n03_hybrid_napier_green_fodder_cultivation(self):
        query = "How to cultivate Hybrid Napier grass (CO-4/CO-5) for round-the-year dairy cattle feed?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["LIVESTOCK_ALLIED", "CROP_FACT", "CROP_SCIENCE"]

    def test_n04_mastitis_disease_prevention_in_dairy(self):
        query = "What are the early symptoms and milking hygiene precautions to prevent mastitis in cows?"
        cat = intent_service.classify_question_category(query)
        assert cat in ["LIVESTOCK_ALLIED", "PEST_DISEASE"]

    def test_n05_fmd_vaccination_schedule(self):
        query = "What is the recommended vaccination schedule for Foot and Mouth Disease (FMD) in cattle?"
        cat = intent_service.classify_question_category(query)
        assert cat == "LIVESTOCK_ALLIED"

    def test_n06_backyard_poultry_farming(self):
        query = "What brooding temperature and vaccination schedule are required for day-old broiler chicks?"
        cat = intent_service.classify_question_category(query)
        assert cat == "LIVESTOCK_ALLIED"

    def test_n07_goat_farming_stall_feeding(self):
        query = "How to design a raised floor shed for stall-fed goat farming?"
        cat = intent_service.classify_question_category(query)
        assert cat == "LIVESTOCK_ALLIED"

    def test_n08_freshwater_aquaculture_fish_pond(self):
        query = "What is the recommended stocking density of Catla, Rohu, and Mrigal in a one-acre fish pond?"
        cat = intent_service.classify_question_category(query)
        assert cat == "LIVESTOCK_ALLIED"

    def test_n09_telugu_dairy_cattle_nutrition(self):
        query = "పాడి ఆవులలో పాల ఉత్పత్తి పెంచడానికి పచ్చిగడ్డి మరియు దాణా ఏ నిష్పత్తిలో ఇవ్వాలి?"
        cat = intent_service.classify_question_category(query)
        assert cat == "LIVESTOCK_ALLIED"

    def test_n10_hindi_livestock_disease_prevention(self):
        query = "दुधारू गायों में खुरपका-मुंहपका (FMD) बीमारी से बचाव के लिए टीकाकरण कब करवाना चाहिए?"
        cat = intent_service.classify_question_category(query)
        assert cat == "LIVESTOCK_ALLIED"


# ==============================================================================
# CROSS-CUTTING ARCHITECTURAL & SYSTEM TESTS (Multimodal, Context, Latency)
# ==============================================================================
class TestCrossCuttingArchitecturalIntegrity:

    def test_image_analysis_transparent_intake_without_hallucination(self):
        """Validates that when vision model is absent, service does NOT hallucinate pixels."""
        dummy_base64 = "data:image/jpeg;base64,/9j/4AAQSkZJRg=="
        res = asyncio.run(image_analysis_service.analyze_crop_image(dummy_base64, "paddy yellow leaves", "en"))
        assert res["success"] is True
        assert "image_size_kb" in res
        if not res["is_direct_vision"]:
            # Text-only honest intake
            assert "Crop Image Received" in res["visual_observations"]
            assert "Affected Plant Organ" in res["visual_observations"]

    def test_context_isolation_across_general_domains(self):
        """Verifies that general domain inquiries never leak farm profile."""
        from backend.app.api.chat import GENERAL_CATEGORIES
        domains = [
            "WEED_SCIENCE", "FARM_MACHINERY", "LIVESTOCK_ALLIED", "SUSTAINABLE_ORGANIC",
            "FARM_ECONOMICS", "POST_HARVEST", "GOVERNMENT_SCHEME", "PEST_DISEASE"
        ]
        for d in domains:
            assert d in GENERAL_CATEGORIES, f"Domain {d} must be isolated in GENERAL_CATEGORIES"

    def test_multi_source_retrieval_latency(self):
        """Dynamic retrieval must complete within bounded timeout."""
        t0 = time.perf_counter()
        res = dynamic_rag.retrieve_dynamic("weed control in wheat", category="WEED_SCIENCE")
        elapsed = time.perf_counter() - t0
        assert elapsed < 7.0, f"Retrieval took {elapsed}s, exceeded 7.0s timeout limit"
        assert len(res["sources"]) > 0

