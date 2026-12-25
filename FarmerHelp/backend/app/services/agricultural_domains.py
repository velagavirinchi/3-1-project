"""
Agricultural Domains Taxonomy and Institutional Knowledge Registry for KrishiMitra AI.
Defines 14 comprehensive agricultural domains (A through N) with domain-specific keywords,
authoritative institutions, diagnostic keys, and evidence extraction templates.
"""

from typing import Dict, List, Any, Optional

class AgriDomain:
    CROP_SCIENCE = "CROP_SCIENCE"                  # Domain 1
    PLANT_PATHOLOGY = "PLANT_PATHOLOGY"            # Domain 2
    ENTOMOLOGY_PEST = "ENTOMOLOGY_PEST"            # Domain 3
    FERTILIZER_NUTRITION = "FERTILIZER_NUTRITION"  # Domain 4
    SOIL_MANAGEMENT = "SOIL_MANAGEMENT"            # Domain 5
    IRRIGATION_WATER = "IRRIGATION_WATER"          # Domain 6
    WEATHER_CLIMATE = "WEATHER_CLIMATE"            # Domain 7
    WEED_SCIENCE = "WEED_SCIENCE"                  # Domain 8
    FARM_MACHINERY = "FARM_MACHINERY"              # Domain 9
    POST_HARVEST_STORAGE = "POST_HARVEST_STORAGE"  # Domain 10
    FARM_ECONOMICS = "FARM_ECONOMICS"              # Domain 11
    GOVERNMENT_SCHEMES = "GOVERNMENT_SCHEMES"      # Domain 12
    SUSTAINABLE_ORGANIC = "SUSTAINABLE_ORGANIC"    # Domain 13
    LIVESTOCK_ALLIED = "LIVESTOCK_ALLIED"          # Domain 14
    PRECISION_FARMING = "PRECISION_FARMING"        # Domain 15
    SMART_AG_IOT = "SMART_AG_IOT"                  # Domain 16
    SATELLITE_REMOTE_SENSING = "SATELLITE_REMOTE_SENSING" # Domain 17
    HORTICULTURE = "HORTICULTURE"                  # Domain 18
    PROTECTED_CULTIVATION = "PROTECTED_CULTIVATION"# Domain 19
    AGRI_BIOTECH = "AGRI_BIOTECH"                  # Domain 20
    SEED_SCIENCE = "SEED_SCIENCE"                  # Domain 21
    SOWING_CALENDARS = "SOWING_CALENDARS"          # Domain 22
    CROP_VARIETIES = "CROP_VARIETIES"              # Domain 23
    FUNGAL_DISEASES = "FUNGAL_DISEASES"            # Domain 24
    BACTERIAL_DISEASES = "BACTERIAL_DISEASES"      # Domain 25
    VIRAL_DISEASES = "VIRAL_DISEASES"              # Domain 26
    IPM = "IPM"                                    # Domain 27
    SOIL_RECLAMATION = "SOIL_RECLAMATION"          # Domain 28
    CROP_HARVESTING = "CROP_HARVESTING"            # Domain 29
    STORAGE_PRESERVATION = "STORAGE_PRESERVATION"  # Domain 30
    MANDI_MSP = "MANDI_MSP"                        # Domain 31
    RESEARCH_INNOVATION = "RESEARCH_INNOVATION"    # Domain 32


DOMAIN_METADATA: Dict[str, Dict[str, Any]] = {
    AgriDomain.CROP_SCIENCE: {
        "title": "Crop Science and Cultivation",
        "description": "Agronomy, seed quality, nursery, spacing, intercropping, rotation, phenology, and yield optimization.",
        "authoritative_institutions": [
            {"name": "ICAR - Indian Agricultural Research Institute (IARI)", "url": "https://www.iari.res.in"},
            {"name": "ICAR - Indian Institute of Pulses Research (IIPR)", "url": "https://iipr.icar.gov.in"},
            {"name": "International Crops Research Institute for the Semi-Arid Tropics (ICRISAT)", "url": "https://www.icrisat.org"},
            {"name": "International Rice Research Institute (IRRI)", "url": "https://www.irri.org"},
            {"name": "State Agricultural Universities (PJTSAU, ANGRAU, TNAU, PAU)", "url": "https://icar.org.in"}
        ],
        "keywords_en": [
            "sowing", "seed rate", "seed treatment", "germination", "nursery", "transplanting",
            "spacing", "plant population", "crop rotation", "intercropping", "mixed cropping",
            "growth stage", "tillering", "flowering", "pod filling", "panicle", "varieties",
            "hybrids", "greenhouse", "polyhouse", "hydroponics", "pruning", "yield per acre"
        ],
        "keywords_te": [
            "విత్తే సమయం", "విత్తన మోతాదు", "విత్తన శుద్ధి", "మొలక శాతం", "నారుమడి", "నాట్లు",
            "ఎడం", "మొక్కల సాంద్రత", "పంట మార్పిడి", "అంతర పంట", "మిశ్రమ పంట", "పూత దశ", "కాత దశ",
            "దిగుబడి", "రకాలు", "హైబ్రిడ్లు", "పాలీహౌస్"
        ],
        "keywords_hi": [
            "बुवाई", "बीज दर", "बीज उपचार", "अंकुरण", "नर्सरी", "रोपाई", "दूरी", "पौध संख्या",
            "फसल चक्र", "अंतरफसल", "मिश्रित खेती", "वानस्पतिक अवस्था", "फूल आने की अवस्था",
            "पैदावार", "किस्में", "हाइब्रिड", "पॉलीहाउस"
        ]
    },
    AgriDomain.PLANT_PATHOLOGY: {
        "title": "Plant Diseases and Pathology",
        "description": "Fungal, bacterial, viral, and nematode disease diagnosis, symptom differentiation, epidemiology, and integrated disease management.",
        "authoritative_institutions": [
            {"name": "ICAR - National Research Centre for Integrated Pest Management (NCIPM)", "url": "https://ncipm.icar.gov.in"},
            {"name": "CABI Plantwise Knowledge Bank", "url": "https://www.plantwise.org"},
            {"name": "ICAR - Directorate of Plant Protection, Quarantine & Storage (DPPQS)", "url": "https://ppqs.gov.in"},
            {"name": "State Agricultural Universities Plant Pathology Divisions", "url": "https://icar.org.in"}
        ],
        "keywords_en": [
            "disease", "fungal", "fungus", "bacterial", "virus", "viral", "nematode",
            "blight", "blast", "rust", "wilt", "rot", "canker", "powdery mildew",
            "downy mildew", "leaf spot", "leaf curl", "sheath blight", "damping off",
            "yellow mosaic", "anthracnose", "scab", "black rot", "smut", "chlorosis",
            "fungicide", "bactericide", "copper oxychloride", "mancozeb", "carbendazim"
        ],
        "keywords_te": [
            "తెగులు", "రోగం", "శిలీంధ్రం", "బాక్టీరియా", "వైరస్", "నెమటోడ్", "ఎండిపోవడం",
            "మచ్చల తెగులు", "తుప్పు తెగులు", "కుళ్ళు తెగులు", "బూడిద తెగులు", "ఆకు ముడత",
            "ఆకు పసుపు", "శిలీంధ్ర నాశిని", "కాపర్ ఆక్సిక్లోరైడ్", "మాంకోజెబ్"
        ],
        "keywords_hi": [
            "रोग", "बीमारी", "फफूंद", "फंगल", "जीवाणु", "बैक्टीरिया", "विषाणु", "वायरस",
            "झुलसा", "ब्लाइट", "रस्ट", "उकठा", "गलन", "सड़न", "चूर्णिल आसिता",
            "पत्ती धब्बा", "पत्ती मुड़ना", "पीला मोज़ेक", "फफूंदनाशक", "कॉपर ऑक्सीक्लोराइड"
        ]
    },
    AgriDomain.ENTOMOLOGY_PEST: {
        "title": "Agricultural Pests and Insects",
        "description": "Insect identification, life stages, damage symptoms, economic threshold levels (ETL), natural predators, and integrated pest management.",
        "authoritative_institutions": [
            {"name": "ICAR - National Bureau of Agricultural Insect Resources (NBAIR)", "url": "https://www.nbair.res.in"},
            {"name": "ICAR - Central Institute for Cotton Research (CICR)", "url": "https://cicr.icar.gov.in"},
            {"name": "FAO Desert Locust & Transboundary Pest Information", "url": "https://www.fao.org/locust-watch"},
            {"name": "KVK Entomology Advisories", "url": "https://kvk.icar.gov.in"}
        ],
        "keywords_en": [
            "pest", "insect", "caterpillar", "borer", "stem borer", "pod borer", "bollworm",
            "pink bollworm", "fall armyworm", "leaf folder", "aphid", "whitefly", "thrips",
            "mealybug", "planthopper", "brown planthopper", "bph", "jassid", "mite", "red spider mite",
            "termite", "grub", "larva", "pupa", "egg mass", "economic threshold", "etl", "pheromone trap",
            "light trap", "neem oil", "azadirachtin", "parasitoid", "trichogramma", "ladybird beetle"
        ],
        "keywords_te": [
            "పురుగు", "కీటకం", "లద్దెపురుగు", "కాండం తొలిచే పురుగు", "కాయ తొలిచే పురుగు",
            "గులాబీ రంగు పురుగు", "పచ్చ పురుగు", "ఆకు చుట్టు పురుగు", "పేనుబంక", "తెల్లదోమ",
            "తామర పురుగులు", "పిండి పురుగు", "సుడి దోమ", "ఎర్ర నల్లి", "చెదలు",
            "ఆర్థిక నష్ట పరిమితి", "లింగాకర్షక బుట్టలు", "వేపనూనె"
        ],
        "keywords_hi": [
            "कीट", "कीड़ा", "इल्ली", "तना छेदक", "फली छेदक", "गुलाबी सुंडी", "फॉल आर्मीवर्म",
            "पत्ती लपेटक", "माहू", "एफिड", "सफेद मक्खी", "थ्रिप्स", "मिलीबग", "भूरा फुदका",
            "माइट", "दीमक", "आर्थिक सीमा स्तर", "फेरोमोन ट्रैप", "नीम का तेल", "परभक्षी कीट"
        ]
    },
    AgriDomain.FERTILIZER_NUTRITION: {
        "title": "Fertilizers and Plant Nutrition",
        "description": "Macro and micronutrient management, deficiency vs disease differentiation, fertilizer calculation, foliar feeding, fertigation, and biofertilizers.",
        "authoritative_institutions": [
            {"name": "ICAR - Indian Institute of Soil Science (IISS Bhopal)", "url": "https://iiss.icar.gov.in"},
            {"name": "Soil Health Card Scheme (Government of India)", "url": "https://soilhealth.dac.gov.in"},
            {"name": "Fertiliser Association of India (FAI)", "url": "https://www.faidelhi.org"},
            {"name": "FAO Soil & Plant Nutrient Bulletins", "url": "https://www.fao.org/soils-portal"}
        ],
        "keywords_en": [
            "fertilizer", "fertiliser", "npk", "nitrogen", "phosphorus", "potash", "potassium",
            "urea", "dap", "mop", "ssp", "zinc", "iron", "boron", "sulfur", "calcium",
            "magnesium", "deficiency", "chlorosis", "necrosis", "interveinal chlorosis",
            "dosage", "fertilizer calculation", "split application", "basal dose", "top dressing",
            "foliar spray", "fertigation", "compost", "vermicompost", "biofertilizer", "rhizobium", "psb"
        ],
        "keywords_te": [
            "ఎరువులు", "ఎరువుల మోతాదు", "నత్రజని", "భాస్వరం", "పొటాష్", "యూరియా", "డిఎపి",
            "ఎంఓపి", "జింక్ లోపం", "బోరాన్", "గంధకం", "సూక్ష్మ పోషకాలు", "పోషక లోపం",
            "మొదటి దఫా", "పైపాటుగా", "పిచికారీ", "సేంద్రీయ ఎరువు", "వర్మీకంపోస్ట్", "రైజోబియం"
        ],
        "keywords_hi": [
            "उर्वरक", "खाद", "एनपीके", "नाइट्रोजन", "फास्फोरस", "पोटाश", "यूरिया", "डीएपी",
            "एमओपी", "जिंक", "बोरॉन", "सल्फर", "सूक्ष्म पोषक तत्व", "पोषक तत्व की कमी",
            "पीलापन", "उर्वरक गणना", "बेसल डोज", "टॉप ड्रेसिंग", "पर्णीय छिड़काव", "कम्पोस्ट", "राइजोबियम"
        ]
    },
    AgriDomain.SOIL_MANAGEMENT: {
        "title": "Soil Science and Soil Management",
        "description": "Soil classification, physical properties, pH amendment, salinity, sodicity, organic carbon, erosion control, and soil testing.",
        "authoritative_institutions": [
            {"name": "ICAR - National Bureau of Soil Survey & Land Use Planning (NBSS&LUP)", "url": "https://nbsslup.icar.gov.in"},
            {"name": "ICAR - Central Soil Salinity Research Institute (CSSRI Karnal)", "url": "https://cssri.icar.gov.in"},
            {"name": "USDA Natural Resources Conservation Service (NRCS)", "url": "https://www.nrcs.usda.gov"}
        ],
        "keywords_en": [
            "soil type", "soil texture", "soil ph", "black soil", "red soil", "alluvial soil",
            "sandy soil", "clay", "loam", "saline soil", "sodic soil", "alkaline soil", "acidic soil",
            "soil testing", "soil organic carbon", "soc", "bulk density", "cation exchange", "cec",
            "gypsum amendment", "lime application", "soil erosion", "compaction", "drainage"
        ],
        "keywords_te": [
            "నేల రకం", "నేల స్వభావం", "నేల ph", "నల్లరేగడి నేల", "ఎర్ర నేల", "ఒండ్రు నేల",
            "ఇసుక నేల", "చౌడు నేల", "ఉప్పు నేల", "ఆమ్ల నేల", "నేల పరీక్ష", "సేంద్రీయ కర్బనం",
            "జిప్సం", "సున్నం", "నేల కోత", "నీటి ఇంకుడు"
        ],
        "keywords_hi": [
            "मिट्टी का प्रकार", "मृदा संरचना", "मृदा पीएच", "काली मिट्टी", "लाल मिट्टी", "जलोढ़ मिट्टी",
            "बलुई मिट्टी", "खारी मिट्टी", "लवणीय मिट्टी", "क्षारीय मिट्टी", "अम्लीय मिट्टी",
            "मिट्टी की जांच", "जैविक कार्बन", "जिप्सम", "चूना", "मृदा अपरदन"
        ]
    },
    AgriDomain.IRRIGATION_WATER: {
        "title": "Irrigation and Water Management",
        "description": "Micro-irrigation, surface irrigation methods, crop water requirement, irrigation scheduling, water quality, and drought/waterlogging management.",
        "authoritative_institutions": [
            {"name": "ICAR - Indian Institute of Water Management (IIWM Bhubaneswar)", "url": "https://iiwm.res.in"},
            {"name": "Pradhan Mantri Krishi Sinchayee Yojana (PMKSY)", "url": "https://pmksy.gov.in"},
            {"name": "FAO Irrigation and Drainage Papers (Paper 56)", "url": "https://www.fao.org/land-water"}
        ],
        "keywords_en": [
            "irrigation", "drip irrigation", "sprinkler", "flood irrigation", "furrow irrigation",
            "water requirement", "crop water need", "evapotranspiration", "irrigation scheduling",
            "soil moisture", "waterlogging", "drought", "rainwater harvesting", "farm pond",
            "borewell recharge", "water quality", "saline irrigation", "critical stages"
        ],
        "keywords_te": [
            "నీటిపారుదల", "బిందు సేద్యం", "డ్రిప్", "స్ప్రింక్లర్", "కాలువ నీరు", "నీటి అవసరం",
            "తడుల సంఖ్య", "తేమ శాతం", "మురుగు నీటి పారుదల", "కరువు యాజమాన్యం", "వర్షపు నీటి నిల్వ",
            "వ్యవసాయ కుంట", "బోరుబావి రీఛార్జ్"
        ],
        "keywords_hi": [
            "सिंचाई", "ड्रिप सिंचाई", "फव्वारा सिंचाई", "स्प्रिंकलर", "बाढ़ सिंचाई", "पानी की आवश्यकता",
            "सिंचाई अंतराल", "नमी मापन", "जलभराव", "सूखा प्रबंधन", "वर्षा जल संचयन", "खेत तालाब"
        ]
    },
    AgriDomain.WEATHER_CLIMATE: {
        "title": "Weather, Climate and Environmental Agriculture",
        "description": "Agro-meteorology, weather-based advisories, temperature and rainfall extremes, frost, heat stress, floods, and climate-resilient farming.",
        "authoritative_institutions": [
            {"name": "India Meteorological Department - Agromet (IMD Gramin Krishi Mausam Sewa)", "url": "https://agromet.imd.gov.in"},
            {"name": "ICAR - Central Research Institute for Dryland Agriculture (CRIDA / NICRA)", "url": "http://www.nicra-icar.in"},
            {"name": "World Meteorological Organization (WMO Agricultural Meteorology)", "url": "https://public.wmo.int"}
        ],
        "keywords_en": [
            "weather", "climate", "rainfall", "forecast", "monsoon", "temperature", "humidity",
            "wind speed", "frost", "cold wave", "heat wave", "drought", "flood", "cyclone",
            "unseasonal rain", "agromet advisory", "spraying window", "evaporation", "climate resilient"
        ],
        "keywords_te": [
            "వాతావరణం", "వర్షపాతం", "వర్ష సూచన", "రుతుపవనాలు", "ఉష్ణోగ్రత", "గాలిలో తేమ",
            "ఎండ తీవ్రత", "చలి తీవ్రత", "తుఫాను", "అకాల వర్షం", "వాతావరణ ఆధారిత సలహా"
        ],
        "keywords_hi": [
            "मौसम", "वर्षा", "मौसम पूर्वानुमान", "मानसून", "तापमान", "आर्द्रता", "हवा की गति",
            "पाला", "शीत लहर", "लू", "सूखा", "बाढ़", "चक्रवात", "बेमौसम बारिश", "कृषि मौसम सलाह"
        ]
    },
    AgriDomain.WEED_SCIENCE: {
        "title": "Weed Science and Weed Management",
        "description": "Weed identification, grass/sedge/broadleaf categories, critical weed-free period, cultural/mechanical control, and selective herbicides.",
        "authoritative_institutions": [
            {"name": "ICAR - Directorate of Weed Research (DWR Jabalpur)", "url": "https://dwr.icar.gov.in"},
            {"name": "Indian Society of Weed Science (ISWS)", "url": "https://isws.org.in"},
            {"name": "Weed Science Society of America (WSSA)", "url": "https://wssa.net"}
        ],
        "keywords_en": [
            "weed", "weeds", "weed control", "herbicide", "weedicide", "broadleaf weed",
            "grassy weed", "sedge", "cyperus", "echinochloa", "parthenium", "amaranthus",
            "critical weed free period", "pre emergence", "post emergence", "pendimethalin",
            "atrazine", "glyphosate", "bispyribac sodium", "mulching", "intercultivation", "weeder"
        ],
        "keywords_te": [
            "కలుపు", "కలుపు మొక్కలు", "కలుపు నివారణ", "కలుపు మందు", "వెడల్పాకు కలుపు",
            "గడ్డి జాతి కలుపు", "తుంగ", "వయ్యారి భామ", "మొలక రాకముందు", "మొలక వచ్చిన తర్వాత",
            "పెండిమిథాలిన్", "మల్చింగ్", "గుంటక తోలడం"
        ],
        "keywords_hi": [
            "खरपतवार", "घास", "खरपतवार नियंत्रण", "शाकनाशी", "खरपतवारनाशी", "चौड़ी पत्ती वाले खरपतवार",
            "सकरी पत्ती", "मोथा", "गाजर घास", "बुवाई पूर्व शाकनाशी", "बुवाई बाद शाकनाशी",
            "पेंडिमिथालिन", "मल्चिंग", "निराई-गुड़ाई"
        ]
    },
    AgriDomain.FARM_MACHINERY: {
        "title": "Agricultural Machinery and Technology",
        "description": "Farm mechanization, tractor implements, seed drills, harvesters, sprayers, agricultural drones, sensors, and precision equipment safety.",
        "authoritative_institutions": [
            {"name": "ICAR - Central Institute of Agricultural Engineering (CIAE Bhopal)", "url": "https://ciae.icar.gov.in"},
            {"name": "Sub-Mission on Agricultural Mechanization (SMAM)", "url": "https://agrimachinery.nic.in"},
            {"name": "Department of Agriculture & Farmers Welfare - Mechanization Division", "url": "https://agricoop.nic.in"}
        ],
        "keywords_en": [
            "machinery", "equipment", "tractor", "power tiller", "seed drill", "zero till drill",
            "transplanter", "combine harvester", "rotavator", "cultivator", "sprayer", "knapsack sprayer",
            "battery sprayer", "agricultural drone", "drone spraying", "soil sensor", "farm mechanization",
            "custom hiring center", "chc", "equipment subsidy", "pto", "tractor hp"
        ],
        "keywords_te": [
            "వ్యవసాయ యంత్రాలు", "ట్రాక్టర్", "పవర్ టిల్లర్", "విత్తన గొర్రు", "నాట్లు వేసే యంత్రం",
            "కోత యంత్రం", "రోటవేటర్", "స్ప్రేయర్", "బ్యాటరీ స్ప్రేయర్", "డ్రోన్ స్ప్రేయింగ్",
            "యంత్రాల సబ్సిడీ", "కస్టమ్ హైరింగ్ సెంటర్"
        ],
        "keywords_hi": [
            "कृषि यंत्र", "मशीनरी", "ट्रैक्टर", "पावर टिलर", "सीड ड्रिल", "जीरो टिल ड्रिल",
            "रोपाई मशीन", "कंबाइन हार्वेस्टर", "रोटावेटर", "स्प्रेयर", "ड्रोन छिड़काव",
            "कृषि यंत्रीकरण", "कस्टम हायरिंग सेंटर", "यंत्र सब्सिडी"
        ]
    },
    AgriDomain.POST_HARVEST_STORAGE: {
        "title": "Harvesting, Storage and Post-Harvest Management",
        "description": "Harvest maturity indicators, threshing, drying, moisture standards, grain warehousing, cold storage, storage pest control, and food losses.",
        "authoritative_institutions": [
            {"name": "ICAR - Central Institute of Post-Harvest Engineering & Technology (CIPHET Ludhiana)", "url": "https://ciphet.icar.gov.in"},
            {"name": "Warehousing Development and Regulatory Authority (WDRA)", "url": "https://wdra.gov.in"},
            {"name": "National Institute of Agricultural Extension Management (MANAGE)", "url": "https://www.manage.gov.in"}
        ],
        "keywords_en": [
            "harvesting", "harvest maturity", "threshing", "drying", "grain moisture",
            "safe moisture content", "storage", "grain storage", "warehouse", "cold storage",
            "godown", "storage pests", "weevil", "rice weevil", "pulse beetle", "bruchid",
            "aluminium phosphide", "hermetic bag", "grading", "sorting", "packaging", "post harvest loss"
        ],
        "keywords_te": [
            "పంట కోత", "కోత దశ", "నూర్పిడి", "ఆరబెట్టడం", "ధాన్యం తేమ శాతం", "నిల్వ",
            "ధాన్యం నిల్వ", "గిడ్డంగి", "శీతల గిడ్డంగి", "నిల్వ పురుగులు", "ముక్కు పురుగు",
            "పప్పు పురుగు", "గ్రేడింగ్", "ప్యాకింగ్", "కోత అనంతర నష్టాలు"
        ],
        "keywords_hi": [
            "कटाई", "फसल परिपक्वता", "गहाई", "सुखाना", "अनाज में नमी", "सुरक्षित नमी",
            "भंडारण", "अनाज भंडारण", "गोदाम", "कोल्ड स्टोरेज", "भंडारण कीट", "घुन",
            "दाल घुन", "ग्रेडिंग", "पैकेजिंग", "कटाई उपरांत नुकसान"
        ]
    },
    AgriDomain.FARM_ECONOMICS: {
        "title": "Agricultural Economics and Farm Management",
        "description": "Cost of cultivation, budgeting, gross and net returns, break-even analysis, mandi prices, MSP, price risk, and market integration.",
        "authoritative_institutions": [
            {"name": "Commission for Agricultural Costs and Prices (CACP)", "url": "https://cacp.dacnet.nic.in"},
            {"name": "Directorate of Economics and Statistics (DES / Agricoop)", "url": "https://eands.dacnet.nic.in"},
            {"name": "National Agricultural Cooperative Marketing Federation of India (NAFED)", "url": "https://www.nafed-india.com"}
        ],
        "keywords_en": [
            "cost of cultivation", "operational cost", "input cost", "gross return", "net profit",
            "profit per acre", "break even", "yield economics", "market price", "mandi price",
            "minimum support price", "msp", "price trend", "agmarknet", "enam", "crop budget",
            "value chain", "contract farming", "farm planning", "risk management"
        ],
        "keywords_te": [
            "సాగు ఖర్చు", "పెట్టుబడి", "నికర లాభం", "ఎకరానికి లాభం", "మార్కెట్ ధర", "మండి ధర",
            "కనీస మద్దతు ధర", "మద్దతు ధర", "లాభదాయకత", "ఆదాయం", "వ్యవసాయ బడ్జెట్"
        ],
        "keywords_hi": [
            "खेती की लागत", "लागत मूल्य", "शुद्ध लाभ", "प्रति एकड़ मुनाफा", "बाजार भाव", "मंडी भाव",
            "न्यूनतम समर्थन मूल्य", "एमएसपी", "ब्रेक ईवन", "कृषि आय", "लाभ-हानि गणना"
        ]
    },
    AgriDomain.GOVERNMENT_SCHEMES: {
        "title": "Government Schemes and Agricultural Policies",
        "description": "Central and state government agricultural subsidies, insurance, credit programs, eligibility criteria, application process, and deadlines.",
        "authoritative_institutions": [
            {"name": "Ministry of Agriculture & Farmers Welfare (MoA&FW)", "url": "https://agricoop.nic.in"},
            {"name": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)", "url": "https://pmkisan.gov.in"},
            {"name": "Pradhan Mantri Fasal Bima Yojana (PMFBY)", "url": "https://pmfby.gov.in"},
            {"name": "Kisan Credit Card (KCC) Portal", "url": "https://myscheme.gov.in"},
            {"name": "State Agriculture Portals (Rythu Bharosa, Mukhyamantri Krishi Yojana)", "url": "https://agricoop.nic.in"}
        ],
        "keywords_en": [
            "government scheme", "subsidy", "subsidies", "pm-kisan", "pm kisan", "pmfby",
            "crop insurance", "kisan credit card", "kcc", "soil health card", "pmksy",
            "per drop more crop", "smam", "subsidy for tractor", "subsidy for drip",
            "eligibility", "application procedure", "required documents", "aadhaar link", "portal"
        ],
        "keywords_te": [
            "ప్రభుత్వ పథకం", "సబ్సిడీ", "రైతు భరోసా", "పిఎం కిసాన్", "పంట భీమా", "పిఎంఎఫ్‌బివై",
            "కిసాన్ క్రెడిట్ కార్డ్", "డ్రిప్ సబ్సిడీ", "ట్రాక్టర్ సబ్సిడీ", "అర్హత", "దరఖాస్తు విధానం",
            "కావలసిన పత్రాలు"
        ],
        "keywords_hi": [
            "सरकारी योजना", "सब्सिडी", "अनुदान", "पीएम किसान", "फसल बीमा", "पीएमएफबीवाई",
            "किसान क्रेडिट कार्ड", "केसीसी", "मृदा स्वास्थ्य कार्ड", "ड्रिप सब्सिडी", "ट्रैक्टर सब्सिडी",
            "पात्रता", "आवेदन प्रक्रिया", "जरूरी दस्तावेज"
        ]
    },
    AgriDomain.SUSTAINABLE_ORGANIC: {
        "title": "Organic and Sustainable Agriculture",
        "description": "Natural farming, zero budget natural farming (ZBNF), permaculture, bio-fertilizers, botanical pest repellents, compost, and regenerative practices.",
        "authoritative_institutions": [
            {"name": "ICAR - National Institute of Organic Farming (NIOF Ghaziabad)", "url": "https://pgsindia-ncof.gov.in"},
            {"name": "Paramparagat Krishi Vikas Yojana (PKVY)", "url": "https://pgsindia-ncof.gov.in"},
            {"name": "FAO Agroecology Knowledge Hub", "url": "https://www.fao.org/agroecology"}
        ],
        "keywords_en": [
            "organic farming", "natural farming", "zbnf", "zero budget natural farming",
            "jeevamrutha", "beejamrutha", "dashaparni ark", "neemastra", "brahmastra",
            "composting", "vermicompost", "green manure", "dhaincha", "sunnhemp",
            "mulching", "crop diversification", "permaculture", "regenerative agriculture",
            "biocontrol", "organic certification", "pgs india"
        ],
        "keywords_te": [
            "సేంద్రీయ వ్యవసాయం", "ప్రకృతి వ్యవసాయం", "జీవామృతం", "బీజామృతం", "దశపర్ణి కషాయం",
            "నీమాస్త్రం", "వర్మీకంపోస్ట్", "పచ్చిరొట్ట ఎరువులు", "జీలుగ", "జనుము", "మల్చింగ్",
            "సేంద్రీయ ధ్రువీకరణ"
        ],
        "keywords_hi": [
            "जैविक खेती", "प्राकृतिक खेती", "जीवामृत", "बीजामृत", "दशपर्णी अर्क", "नीमास्त्र",
            "वर्मीकम्पोस्ट", "हरी खाद", "ढैंचा", "सनई", "मल्चिंग", "जैविक प्रमाणीकरण"
        ]
    },
    AgriDomain.LIVESTOCK_ALLIED: {
        "title": "Livestock and Allied Agriculture",
        "description": "Dairy cattle, buffalo, poultry, sheep, goat, aquaculture, animal feed, disease prevention, and integrated crop-livestock farming.",
        "authoritative_institutions": [
            {"name": "ICAR - National Dairy Research Institute (NDRI Karnal)", "url": "https://ndri.res.in"},
            {"name": "ICAR - Indian Veterinary Research Institute (IVRI Izatnagar)", "url": "https://ivri.nic.in"},
            {"name": "ICAR - Central Institute of Freshwater Aquaculture (CIFA)", "url": "https://cifa.nic.in"},
            {"name": "Department of Animal Husbandry and Dairying (DAHD)", "url": "https://dahd.nic.in"}
        ],
        "keywords_en": [
            "dairy", "cow", "cattle", "buffalo", "milk yield", "poultry", "broiler", "layer",
            "goat", "sheep", "fisheries", "aquaculture", "fish pond", "fodder", "silage",
            "green fodder", "napier grass", "berseem", "mastitis", "foot and mouth disease", "fmd",
            "vaccination", "veterinary", "integrated farming system", "ifs", "cattle feed", "mineral mixture"
        ],
        "keywords_te": [
            "పాడి పరిశ్రమ", "ఆవులు", "గేదెలు", "పాల దిగుబడి", "కోళ్ల పెంపకం", "మేకల పెంపకం",
            "గొర్రెల పెంపకం", "చేపల పెంపకం", "పశుగ్రాసం", "సైలేజ్", "నేపియర్ గడ్డి",
            "పశువుల వ్యాధులు", "గాలికుంటు వ్యాధి", "పశువైద్యుడు", "సమీకృత వ్యవసాయం"
        ],
        "keywords_hi": [
            "डेयरी", "गाय", "भैंस", "दुग्ध उत्पादन", "मुर्गी पालन", "बकरी पालन", "भेड़ पालन",
            "मत्स्य पालन", "मछली पालन", "पशु आहार", "चारा", "साइलेज", "नेपियर घास",
            "खुरपका मुंहपका", "थनहैल", "टीकाकरण", "पशु चिकित्सक", "एकीकृत कृषि प्रणाली"
        ]
    }
}

