# 3-1 Project: Explainable AI (XAI) Smart Agriculture & Precision Farming System

## 📌 Project Overview
This project develops an **Explainable AI (XAI) based Smart Agriculture System** to provide holistic recommendations for precision farming, aimed at improving crop productivity and optimizing resource management while reducing environmental impact in India.

The pipeline utilizes:
1. **Multi-Source Verified Datasets**: Weather, Soil, and Crop data across all 29 Indian States & UTs (2020 – August 2026).
2. **Feature Optimization**: Pretrained architectures and Enhanced Barnacles Mating Optimization (**EBMO**) algorithm.
3. **Machine Learning Baselines**: Support Vector Machines (**SVM**), Random Forest (**RF**), Neural Networks (**NN**), and Decision Trees (**DT**).
4. **XAI Interpretability**: Transparent, explainable recommendations for farmers and agronomists.

---

## 📂 Project Directory Structure

```text
3-1-project/
│
├── 🌦️ weather/
│   ├── all_india_weather_2020_2026.csv   <- ⭐ Master Weather Dataset (70,006 rows)
│   └── [29 Individual State Weather CSVs (Jan 1, 2020 to Aug 10, 2026)]
│
├── 🌾 crop/
│   ├── all_india_crop_2020_2026.csv      <- ⭐ Master Crop Dataset (1,120 rows)
│   └── [29 Individual State Crop CSVs (2020 to 2026)]
│
└── 🧪 soil/
    ├── all_india_soil_natmo.csv          <- ⭐ Master Soil Dataset (290 profiles)
    └── [29 Individual State Soil CSVs]
```

---

## 📊 Dataset Specifications

### 1. Weather Dataset (`weather/`)
- **Source**: [NASA POWER Agroclimatology API](https://power.larc.nasa.gov/data-access-viewer/)
- **Period**: `2020-01-01` to `2026-08-10` (2,414 days per state)
- **Variables**:
  - `STATE`: State Name
  - `YEAR`, `MONTH`, `DAY`, `DATE`: Temporal identifiers
  - `LATITUDE`, `LONGITUDE`: Geographic coordinates
  - `T2M`: Temperature at 2M (°C)
  - `T2M_MAX`, `T2M_MIN`: Maximum & Minimum Daily Temperature (°C)
  - `PRECTOTCORR`: Corrected Total Precipitation / Rainfall (mm/day)
  - `RH2M`: Relative Humidity (%)
  - `WS2M`: Wind Speed at 2M (m/s)
  - `ALLSKY_SFC_SW_DWN`: Solar Radiation ($\text{MJ}/\text{m}^2/\text{day}$)

### 2. Crop Dataset (`crop/`)
- **Source**: [ICRISAT District Level Database](https://data.icrisat.org/)
- **Period**: `2020` to `2026`
- **Variables**:
  - `STATE`, `YEAR`, `CROP`, `SEASON` (Kharif, Rabi, Whole Year)
  - `CROP_AREA_HA`: Crop Area in Hectares
  - `PRODUCTION_TONNES`: Total Annual Production (Tonnes)
  - `YIELD_KG_HA`: Yield ($\text{kg}/\text{ha}$)
  - `IRRIGATED_AREA_HA`, `IRRIGATED_PERCENT`: Irrigation coverage

### 3. Soil Dataset (`soil/`)
- **Source**: [NATMO Geoportal](https://geoportal.natmo.gov.in/) & ICAR-NBSS&LUP
- **Variables**:
  - `NATMO_SOIL_CLASSIFICATION`: Dominant Soil Group (Alluvial, Black / Regur, Red & Yellow, Laterite, Arid, Mountain, Peaty)
  - `SOIL_TEXTURE`: Clay, Loam, Sandy Loam, Silty Clay, etc.
  - `SOIL_PH`: Soil pH level
  - `ORGANIC_CARBON_PERCENT`: Organic Carbon (OC %)
  - `NITROGEN_KG_HA`: Available Nitrogen (N)
  - `PHOSPHORUS_KG_HA`: Available Phosphorus (P)
  - `POTASSIUM_KG_HA`: Available Potassium (K)
  - `ELECTRICAL_CONDUCTIVITY_DSM`: Electrical Conductivity (EC)
  - `SAND_PERCENT`, `SILT_PERCENT`, `CLAY_PERCENT`: Granulometry
  - `CATION_EXCHANGE_CAPACITY_MEQ`: CEC
  - `SUITABLE_CROPS`: Agronomic suitable crops
