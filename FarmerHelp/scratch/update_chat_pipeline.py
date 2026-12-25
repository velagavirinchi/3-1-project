import re

with open(r'backend\app\api\chat.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update _process_rag_llm_mode signature
old_sig = """async def _process_rag_llm_mode(
    message: str,
    active_lang: str,
    session: Any,
    session_id: str,
    intent: str,
    category: str,
    farm_context: Optional[Dict[str, Any]],
    live_weather: Optional[Dict[str, Any]],
    final_state: Optional[str],
    final_district: Optional[str],
    final_season: Optional[str],
    extracted_entities: Dict[str, Any],
    detail_level: str,
    t_start: float,
    t_resolve_ms: float
) -> ChatProcessResult:"""

new_sig = """async def _process_rag_llm_mode(
    message: str,
    active_lang: str,
    session: Any,
    session_id: str,
    intent: str,
    category: str,
    farm_context: Optional[Dict[str, Any]],
    live_weather: Optional[Dict[str, Any]],
    final_state: Optional[str],
    final_district: Optional[str],
    final_season: Optional[str],
    extracted_entities: Dict[str, Any],
    detail_level: str,
    t_start: float,
    t_resolve_ms: float,
    image_data: Optional[str] = None
) -> ChatProcessResult:"""

code = code.replace(old_sig, new_sig)

# 2. Update process_chat_intent signature
old_pci = """async def process_chat_intent(
    message: str,
    language: str,
    session_id: str,
    req_location: Any = None,
    req_soil_type: Optional[str] = None,
    req_farm_profile: Any = None,
    detail_level: str = "simple"
) -> Tuple[str, List[Dict[str, Any]], Optional[Dict[str, Any]], Optional[Dict[str, Any]], Optional[SimpleFarmerSummary], Optional[DetailedAgronomicAnalysis], Any, str, str, str]:"""

new_pci = """async def process_chat_intent(
    message: str,
    language: str,
    session_id: str,
    req_location: Any = None,
    req_soil_type: Optional[str] = None,
    req_farm_profile: Any = None,
    detail_level: str = "simple",
    image_data: Optional[str] = None
) -> Tuple[str, List[Dict[str, Any]], Optional[Dict[str, Any]], Optional[Dict[str, Any]], Optional[SimpleFarmerSummary], Optional[DetailedAgronomicAnalysis], Any, str, str, str]:"""

code = code.replace(old_pci, new_pci)

# 3. Update call in RAG_LLM_MODE branch
old_call = """    if settings.RAG_LLM_MODE:
        return await _process_rag_llm_mode(
            message=message,
            active_lang=active_lang,
            session=session,
            session_id=session_id,
            intent=intent,
            category=category,
            farm_context=farm_context,
            live_weather=live_weather,
            final_state=final_state,
            final_district=final_district,
            final_season=final_season,
            extracted_entities=extracted_entities,
            detail_level=detail_level,
            t_start=t_start,
            t_resolve_ms=t_resolve_ms
        )"""

new_call = """    if settings.RAG_LLM_MODE:
        return await _process_rag_llm_mode(
            message=message,
            active_lang=active_lang,
            session=session,
            session_id=session_id,
            intent=intent,
            category=category,
            farm_context=farm_context,
            live_weather=live_weather,
            final_state=final_state,
            final_district=final_district,
            final_season=final_season,
            extracted_entities=extracted_entities,
            detail_level=detail_level,
            t_start=t_start,
            t_resolve_ms=t_resolve_ms,
            image_data=image_data
        )"""

code = code.replace(old_call, new_call)

# 4. Update endpoints to pass image_data
code = code.replace("detail_level=req.detail_level or \"simple\"", "detail_level=req.detail_level or \"simple\",\n        image_data=req.image_data")

# 5. Update is_general check in both places to use GENERAL_CATEGORIES
code = re.sub(r'is_general = category in \["CROP_FACT", "GENERAL_KNOWLEDGE"\]',
              'is_general = category in GENERAL_CATEGORIES', code)

code = re.sub(r'is_general = category in \[\s*"CROP_FACT", "GENERAL_KNOWLEDGE", "PEST_DISEASE", "FERTILIZER_NUTRIENT",\s*"SOWING_CALENDAR", "CROP_ROTATION", "POST_HARVEST", "GOVERNMENT_SCHEME", "OUT_OF_SCOPE"\s*\]',
              'is_general = category in GENERAL_CATEGORIES', code)

# 6. Enhance _process_rag_llm_mode body to incorporate diagnostic & calculator & image processing
body_needle = """    # 2. Dynamic RAG retrieval (Context Relevance Gate: Do not filter by farm location for general questions)
    t_rag_start = time.perf_counter()
    crop_filter = primary_crop if primary_crop else None
    
    # Only filter by state/season if question is location/farm specific
    is_general = category in GENERAL_CATEGORIES
    state_filter = None if is_general else final_state
    season_filter = None if is_general else final_season

    rag_res = await asyncio.to_thread(
        dynamic_rag.retrieve_dynamic,
        query=message,
        crop_filter=crop_filter,
        state_filter=state_filter,
        country_filter=extracted_entities.get("country"),
        season_filter=season_filter,
        category=category,
        top_k=settings.RAG_TOP_K
    )
    t_rag_ms = (time.perf_counter() - t_rag_start) * 1000"""

new_body_addition = """    # 2. Multimodal Image Analysis (if image provided)
    visual_findings = None
    if image_data:
        try:
            img_res = await image_analysis_service.analyze_crop_image(image_data, user_query=message, language=active_lang)
            visual_findings = img_res.get("visual_observations")
        except Exception as e:
            logger.warning(f"Image analysis error: {e}")

    # 3. Clinical Diagnostic & Agronomic Calculation Pre-computation
    clinical_evidence = ""
    is_diagnostic = any(w in message.lower() for w in ["yellow", "yellowing", "spot", "spots", "insect", "insects", "blight", "rot", "wilt", "curl", "పసుపు", "మచ్చలు", "పురుగు", "తెగులు", "पीले", "धब्बे", "कीट", "रोग"]) or category in ["PEST_DISEASE", "PLANT_PATHOLOGY", "ENTOMOLOGY_PEST"]
    if is_diagnostic:
        diag = diagnostic_engine.analyze_symptoms(message, crop=primary_crop, language=active_lang)
        clinical_evidence = diagnostic_engine.format_diagnostic_response(diag, language="en")

    # Agronomic calculations pre-computation
    calc_evidence = ""
    q_low = message.lower()
    # Check fertilizer NPK calculation
    npk_match = re.search(r'(\d+)\s*[:,\s]\s*(\d+)\s*[:,\s]\s*(\d+)', message)
    if ("npk" in q_low or "fertilizer" in q_low or "urea" in q_low or "dap" in q_low or "ఎరువు" in message or "उर्वरक" in message) and npk_match:
        try:
            n_val, p_val, k_val = float(npk_match.group(1)), float(npk_match.group(2)), float(npk_match.group(3))
            calc_res = agri_calculator.calculate_fertilizer_npk(n_val, p_val, k_val, area_acres=extracted_entities.get("farm_size_acres") or 1.0)
            calc_evidence = f"ACCURATE FERTILIZER CALCULATION RESULT:\\n{json.dumps(calc_res, indent=2)}"
        except Exception:
            pass

    # Check plant spacing / population calculation
    spacing_match = re.search(r'(\d+)\s*(?:cm)?\s*[xX*]\s*(\d+)\s*(?:cm)?', message)
    if ("spacing" in q_low or "population" in q_low or "plants" in q_low or "ఎడం" in message or "दूरी" in message) and spacing_match:
        try:
            r_sp, p_sp = float(spacing_match.group(1)), float(spacing_match.group(2))
            pop_res = agri_calculator.calculate_plant_population(r_sp, p_sp, area_acres=extracted_entities.get("farm_size_acres") or 1.0)
            calc_evidence += f"\\nPLANT POPULATION CALCULATION:\\n{json.dumps(pop_res, indent=2)}"
        except Exception:
            pass

    # 4. Dynamic RAG retrieval (Context Relevance Gate: Do not filter by farm location for general questions)
    t_rag_start = time.perf_counter()
    crop_filter = primary_crop if primary_crop else None
    
    # Only filter by state/season if question is location/farm specific
    is_general = category in GENERAL_CATEGORIES
    state_filter = None if is_general else final_state
    season_filter = None if is_general else final_season

    rag_res = await asyncio.to_thread(
        dynamic_rag.retrieve_dynamic,
        query=message,
        crop_filter=crop_filter,
        state_filter=state_filter,
        country_filter=extracted_entities.get("country"),
        season_filter=season_filter,
        category=category,
        top_k=settings.RAG_TOP_K
    )
    t_rag_ms = (time.perf_counter() - t_rag_start) * 1000

    # Enrich context text with visual, diagnostic, and calculation evidence
    enriched_context = rag_res.get("context_text", "")
    if visual_findings:
        enriched_context = f"VISUAL INTAKE OBSERVATIONS:\\n{visual_findings}\\n\\n" + enriched_context
    if clinical_evidence:
        enriched_context = f"CLINICAL DIFFERENTIAL PROTOCOL & EVIDENCE:\\n{clinical_evidence}\\n\\n" + enriched_context
    if calc_evidence:
        enriched_context = f"AGRONOMIC MATHEMATICAL CALCULATIONS:\\n{calc_evidence}\\n\\n" + enriched_context"""

code = code.replace(body_needle, new_body_addition)

# In the LLM call, pass enriched_context instead of rag_res.get("context_text", "")
code = code.replace("retrieved_context=rag_res.get(\"context_text\", \"\"),", "retrieved_context=enriched_context,")

with open(r'backend\app\api\chat.py', 'w', encoding='utf-8') as f:
    f.write(code)

print("chat.py pipeline updated successfully!")

