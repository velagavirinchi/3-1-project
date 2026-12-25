import re

with open(r'backend\app\api\chat.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add imports if not present
imports_to_add = """from backend.app.services.image_analysis_service import image_analysis_service
from backend.app.services.diagnostic_engine import diagnostic_engine
from backend.app.services.agri_calculator import agri_calculator
from backend.app.services.agricultural_domains import AgriDomain
"""

if "image_analysis_service" not in content:
    content = content.replace("from backend.app.services.dynamic_rag_service import dynamic_rag",
                              "from backend.app.services.dynamic_rag_service import dynamic_rag\n" + imports_to_add)

# 2. Define GENERAL_CATEGORIES
gen_cat_def = """GENERAL_CATEGORIES = {
    "CROP_FACT", "GENERAL_KNOWLEDGE", "PEST_DISEASE", "PLANT_PATHOLOGY", "ENTOMOLOGY_PEST",
    "FERTILIZER_NUTRIENT", "FERTILIZER_NUTRITION", "SOIL_MANAGEMENT", "IRRIGATION_WATER",
    "WEATHER_CLIMATE", "WEED_SCIENCE", "FARM_MACHINERY", "POST_HARVEST", "POST_HARVEST_STORAGE",
    "FARM_ECONOMICS", "GOVERNMENT_SCHEME", "GOVERNMENT_SCHEMES", "SUSTAINABLE_ORGANIC",
    "LIVESTOCK_ALLIED", "CROP_SCIENCE", "OUT_OF_SCOPE", "SOWING_CALENDAR", "CROP_ROTATION"
}
"""
if "GENERAL_CATEGORIES" not in content:
    content = content.replace("router = APIRouter(prefix=\"/chat\", tags=[\"Chat\"])",
                              "router = APIRouter(prefix=\"/chat\", tags=[\"Chat\"])\n\n" + gen_cat_def)

# Write back
with open(r'backend\app\api\chat.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("chat.py imports and constants updated successfully!")

