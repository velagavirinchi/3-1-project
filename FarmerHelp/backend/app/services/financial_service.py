"""
KrishiMitra AI -- Advanced Farmer Financial Intelligence Engine (financial_service.py)
Provides comprehensive, scientifically grounded financial analytics for Indian farmers:
  - Input cost breakdowns (Seed, Fertilizer, Irrigation, Labour, Machinery)
  - Cultivation cost per acre (Cost A2, Cost A2+FL)
  - Yield expectations (Conservative, Normal, Optimal) with transparent uncertainty bounds
  - Gross revenue at official MSP benchmarks and prevailing Mandi prices
  - Net profit calculations with explicit non-guarantee disclaimers
  - Break-even point analysis (Break-even yield in quintals/acre & Break-even price in INR/q)
  - Investment & seasonal working capital schedule
  - Kisan Credit Card (KCC) loan eligibility and repayment calculations (with 3% PRI benefit)
  - Three-year financial projections
"""

import math
import logging
from typing import Dict, Any, List, Optional, Tuple
from backend.app.services.economic_service import economic_service

logger = logging.getLogger(__name__)

# Standard agronomic input benchmarks per acre (based on CACP/DES and ICAR Package of Practices)
CROP_FINANCIAL_PROFILES = {
    "Rice": {
        "seed_kg_acre": 20.0,
        "seed_rate_inr_kg": 45.0,
        "fertilizer_cost_acre": 5200.0,
        "irrigation_cost_acre": 3500.0,
        "labour_days_acre": 32.0,
        "labour_rate_inr_day": 380.0,
        "machinery_cost_acre": 5500.0,
        "plant_protection_acre": 2200.0,
        "other_contingency_acre": 1500.0,
        "normal_yield_q_acre": 22.0,
        "conservative_yield_q_acre": 16.0,
        "optimal_yield_q_acre": 28.0,
        "scale_of_finance_acre": 42000.0,
        "msp_inr_q": 2300.0
    },
    "Cotton": {
        "seed_kg_acre": 1.8,  # Bt Cotton hybrid packets (approx 2 packets @ 450g)
        "seed_rate_inr_kg": 1800.0,
        "fertilizer_cost_acre": 6200.0,
        "irrigation_cost_acre": 2500.0,
        "labour_days_acre": 35.0,  # Hand picking is labour intensive
        "labour_rate_inr_day": 380.0,
        "machinery_cost_acre": 4500.0,
        "plant_protection_acre": 4800.0,
        "other_contingency_acre": 1800.0,
        "normal_yield_q_acre": 9.5,
        "conservative_yield_q_acre": 6.0,
        "optimal_yield_q_acre": 13.0,
        "scale_of_finance_acre": 45000.0,
        "msp_inr_q": 7121.0
    },
    "Maize": {
        "seed_kg_acre": 8.0,
        "seed_rate_inr_kg": 250.0,
        "fertilizer_cost_acre": 4800.0,
        "irrigation_cost_acre": 2000.0,
        "labour_days_acre": 20.0,
        "labour_rate_inr_day": 380.0,
        "machinery_cost_acre": 4200.0,
        "plant_protection_acre": 1800.0,
        "other_contingency_acre": 1200.0,
        "normal_yield_q_acre": 26.0,
        "conservative_yield_q_acre": 18.0,
        "optimal_yield_q_acre": 32.0,
        "scale_of_finance_acre": 35000.0,
        "msp_inr_q": 2225.0
    },
    "Chilli": {
        "seed_kg_acre": 0.5,
        "seed_rate_inr_kg": 12000.0,
        "fertilizer_cost_acre": 11000.0,
        "irrigation_cost_acre": 4500.0,
        "labour_days_acre": 55.0,  # Frequent multi-stage manual pickings
        "labour_rate_inr_day": 380.0,
        "machinery_cost_acre": 5000.0,
        "plant_protection_acre": 12500.0,
        "other_contingency_acre": 3500.0,
        "normal_yield_q_acre": 16.0,  # Dry chilli
        "conservative_yield_q_acre": 10.0,
        "optimal_yield_q_acre": 22.0,
        "scale_of_finance_acre": 65000.0,
        "msp_inr_q": 15000.0  # Commercial market modal benchmark
    },
    "Pigeonpea": {
        "seed_kg_acre": 6.0,
        "seed_rate_inr_kg": 180.0,
        "fertilizer_cost_acre": 3200.0,
        "irrigation_cost_acre": 1000.0,
        "labour_days_acre": 16.0,
        "labour_rate_inr_day": 380.0,
        "machinery_cost_acre": 3500.0,
        "plant_protection_acre": 2500.0,
        "other_contingency_acre": 1200.0,
        "normal_yield_q_acre": 6.5,
        "conservative_yield_q_acre": 4.0,
        "optimal_yield_q_acre": 9.0,
        "scale_of_finance_acre": 28000.0,
        "msp_inr_q": 7550.0
    },
    "Pearl Millet": {
        "seed_kg_acre": 2.0,
        "seed_rate_inr_kg": 140.0,
        "fertilizer_cost_acre": 2200.0,
        "irrigation_cost_acre": 500.0,
        "labour_days_acre": 14.0,
        "labour_rate_inr_day": 380.0,
        "machinery_cost_acre": 2800.0,
        "plant_protection_acre": 1000.0,
        "other_contingency_acre": 800.0,
        "normal_yield_q_acre": 12.0,
        "conservative_yield_q_acre": 8.0,
        "optimal_yield_q_acre": 16.0,
        "scale_of_finance_acre": 20000.0,
        "msp_inr_q": 2625.0
    },
    "Soybean": {
        "seed_kg_acre": 30.0,
        "seed_rate_inr_kg": 95.0,
        "fertilizer_cost_acre": 3600.0,
        "irrigation_cost_acre": 1000.0,
        "labour_days_acre": 18.0,
        "labour_rate_inr_day": 380.0,
        "machinery_cost_acre": 3800.0,
        "plant_protection_acre": 2200.0,
        "other_contingency_acre": 1200.0,
        "normal_yield_q_acre": 8.5,
        "conservative_yield_q_acre": 5.5,
        "optimal_yield_q_acre": 11.5,
        "scale_of_finance_acre": 26000.0,
        "msp_inr_q": 4892.0
    },
    "Groundnut": {
        "seed_kg_acre": 45.0,  # Pods/kernels
        "seed_rate_inr_kg": 110.0,
        "fertilizer_cost_acre": 4200.0,
        "irrigation_cost_acre": 2500.0,
        "labour_days_acre": 26.0,  # Digging & pod stripping
        "labour_rate_inr_day": 380.0,
        "machinery_cost_acre": 4000.0,
        "plant_protection_acre": 2200.0,
        "other_contingency_acre": 1500.0,
        "normal_yield_q_acre": 8.0,
        "conservative_yield_q_acre": 5.0,
        "optimal_yield_q_acre": 12.0,
        "scale_of_finance_acre": 32000.0,
        "msp_inr_q": 6783.0
    }
}


class FarmerFinancialService:
    """Rigorous financial analytics and projections for farm planning."""

    def resolve_crop_profile(self, crop_query: str) -> Tuple[str, Dict[str, Any]]:
        """Resolves crop alias to canonical profile, falling back to Rice benchmarks."""
        canonical = economic_service.normalize_crop_name(crop_query) or "Rice"
        # Match against our financial profiles
        for name, prof in CROP_FINANCIAL_PROFILES.items():
            if name.lower() == canonical.lower():
                return name, prof

        # Match substring
        q_low = crop_query.lower()
        for name, prof in CROP_FINANCIAL_PROFILES.items():
            if name.lower() in q_low or q_low in name.lower():
                return name, prof

        return "Rice", CROP_FINANCIAL_PROFILES["Rice"]

    def calculate_full_budget(
        self,
        crop: str,
        farm_size_acres: float = 1.0,
        irrigation_type: str = "irrigated",
        price_per_quintal_override: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Calculates itemized input expenditure, total cultivation cost, yield scenarios,
        gross revenue, net profit, break-even thresholds, KCC loan, and 3-year projections.
        """
        canonical_name, prof = self.resolve_crop_profile(crop)
        acres = max(0.1, float(farm_size_acres))

        # 1. Input Breakdown Per Acre
        seed_exp_acre = prof["seed_kg_acre"] * prof["seed_rate_inr_kg"]
        fert_exp_acre = prof["fertilizer_cost_acre"]
        
        # Adjust irrigation cost if rainfed
        is_rainfed = "rainfed" in irrigation_type.lower() or "dryland" in irrigation_type.lower()
        irrig_exp_acre = 0.0 if is_rainfed else prof["irrigation_cost_acre"]

        labour_exp_acre = prof["labour_days_acre"] * prof["labour_rate_inr_day"]
        mach_exp_acre = prof["machinery_cost_acre"]
        pp_exp_acre = prof["plant_protection_acre"]
        contingency_acre = prof["other_contingency_acre"]

        # Cost A2: Paid out operational expenses
        cost_a2_per_acre = seed_exp_acre + fert_exp_acre + irrig_exp_acre + labour_exp_acre + mach_exp_acre + pp_exp_acre + contingency_acre
        # Cost A2+FL: Cost A2 + Imputed value of family labour (~15% addition)
        cost_a2_fl_per_acre = round(cost_a2_per_acre * 1.15, 2)

        total_cost_farm = round(cost_a2_fl_per_acre * acres, 2)

        # 2. Yield Scenarios (Quintals per Acre)
        # Rainfed drops yield by ~25% for water-needy crops
        yield_factor = 0.75 if (is_rainfed and canonical_name in ["Rice", "Cotton", "Maize"]) else 1.0
        cons_yield = round(prof["conservative_yield_q_acre"] * yield_factor, 1)
        norm_yield = round(prof["normal_yield_q_acre"] * yield_factor, 1)
        opt_yield = round(prof["optimal_yield_q_acre"] * yield_factor, 1)

        # Total yields for farm
        norm_total_yield = round(norm_yield * acres, 1)

        # 3. Price Benchmark
        selling_price = price_per_quintal_override or prof["msp_inr_q"]

        # 4. Gross Revenue Scenarios
        gross_cons = round(cons_yield * acres * selling_price, 2)
        gross_norm = round(norm_yield * acres * selling_price, 2)
        gross_opt = round(opt_yield * acres * selling_price, 2)

        # 5. Net Profit Scenarios (Gross - Total Cost A2+FL)
        net_cons = round(gross_cons - total_cost_farm, 2)
        net_norm = round(gross_norm - total_cost_farm, 2)
        net_opt = round(gross_opt - total_cost_farm, 2)

        # 6. Break-Even Analysis
        # Break-even yield = Total Cost / Price per quintal
        be_yield_per_acre = round(cost_a2_fl_per_acre / selling_price, 2) if selling_price > 0 else 0.0
        # Break-even price = Total Cost per acre / Normal yield per acre
        be_price_per_q = round(cost_a2_fl_per_acre / norm_yield, 2) if norm_yield > 0 else 0.0

        # ROI percentage under normal yield
        roi_pct = round((net_norm / total_cost_farm * 100.0), 1) if total_cost_farm > 0 else 0.0

        # 7. Kisan Credit Card (KCC) Loan Limit Calculation (RBI/NABARD Formula)
        # Limit = (Scale of Finance x Acreage) + 10% (household/consumption) + 20% (farm asset maintenance)
        base_crop_loan = prof["scale_of_finance_acre"] * acres
        household_component = base_crop_loan * 0.10
        maintenance_component = base_crop_loan * 0.20
        total_kcc_limit = round(base_crop_loan + household_component + maintenance_component, 2)

        # Subsidized Interest: 7% p.a., with 3% Prompt Repayment Incentive (PRI) -> Effective 4%
        nominal_interest_7pct = round(base_crop_loan * 0.07, 2)
        effective_interest_4pct_pri = round(base_crop_loan * 0.04, 2)
        pri_interest_savings = round(nominal_interest_7pct - effective_interest_4pct_pri, 2)

        # 8. Three-Year Financial Projections (Accounting for 4.5% input inflation and yield stabilization)
        three_year_projections = []
        for year in [1, 2, 3]:
            inf_mult = (1.0 + 0.045) ** (year - 1)
            y_cost = round(total_cost_farm * inf_mult, 2)
            # Yield stabilizes or improves slightly with good soil management (+3% / year)
            y_yield = round(norm_total_yield * (1.0 + 0.03 * (year - 1)), 1)
            # MSP historically rises ~4-5% annually
            y_price = round(selling_price * (1.0 + 0.04 * (year - 1)), 2)
            y_gross = round(y_yield * y_price, 2)
            y_net = round(y_gross - y_cost, 2)
            three_year_projections.append({
                "year": f"Year {year}",
                "projected_cost_inr": y_cost,
                "projected_yield_q": y_yield,
                "projected_price_inr_q": y_price,
                "projected_gross_inr": y_gross,
                "projected_net_profit_inr": y_net
            })

        return {
            "crop": canonical_name,
            "farm_size_acres": acres,
            "irrigation_regime": "Rainfed" if is_rainfed else "Assured Irrigation",
            "price_benchmark_inr_q": selling_price,
            "cost_breakdown_per_acre": {
                "seed_expenditure": round(seed_exp_acre, 2),
                "fertilizer_nutrients": round(fert_exp_acre, 2),
                "irrigation_power": round(irrig_exp_acre, 2),
                "hired_labour": round(labour_exp_acre, 2),
                "tractor_machinery": round(mach_exp_acre, 2),
                "crop_protection": round(pp_exp_acre, 2),
                "contingency_miscellaneous": round(contingency_acre, 2),
                "cost_a2_operational_per_acre": round(cost_a2_per_acre, 2),
                "cost_a2_fl_comprehensive_per_acre": cost_a2_fl_per_acre
            },
            "total_farm_investment": total_cost_farm,
            "yield_scenarios_quintals_per_acre": {
                "conservative_stress": cons_yield,
                "normal_expected": norm_yield,
                "optimal_management": opt_yield,
                "farm_total_normal_q": norm_total_yield
            },
            "financial_outcomes_farm": {
                "gross_revenue": {
                    "conservative_inr": gross_cons,
                    "normal_inr": gross_norm,
                    "optimal_inr": gross_opt
                },
                "net_profit": {
                    "conservative_inr": net_cons,
                    "normal_inr": net_norm,
                    "optimal_inr": net_opt
                },
                "roi_pct_normal": roi_pct
            },
            "break_even_analysis": {
                "break_even_yield_q_per_acre": be_yield_per_acre,
                "break_even_price_inr_per_q": be_price_per_q,
                "formula_yield": "Total Cost A2+FL per acre / Selling price per quintal",
                "formula_price": "Total Cost A2+FL per acre / Expected yield per acre"
            },
            "kcc_credit_intelligence": {
                "scale_of_finance_per_acre": prof["scale_of_finance_acre"],
                "base_crop_loan_limit": round(base_crop_loan, 2),
                "consumption_allowance_10pct": round(household_component, 2),
                "maintenance_allowance_20pct": round(maintenance_component, 2),
                "total_kcc_credit_limit": total_kcc_limit,
                "annual_interest_nominal_7pct": nominal_interest_7pct,
                "effective_interest_with_3pct_pri": effective_interest_4pct_pri,
                "annual_pri_subsidy_savings": pri_interest_savings
            },
            "three_year_projection": three_year_projections,
            "disclaimer": "All figures are institutional agronomic estimates for farm planning based on CACP/DES benchmarks. Farm returns are subject to climatic factors, pest pressure, and market fluctuations; these projections are not guaranteed profits."
        }

    def format_financial_report(self, budget: Dict[str, Any], lang: str = "en") -> str:
        """Formats the financial budget into an authoritative Markdown report."""
        cb = budget["cost_breakdown_per_acre"]
        fo = budget["financial_outcomes_farm"]
        ys = budget["yield_scenarios_quintals_per_acre"]
        be = budget["break_even_analysis"]
        kcc = budget["kcc_credit_intelligence"]
        crop = budget["crop"]
        acres = budget["farm_size_acres"]
        total_inv = budget["total_farm_investment"]

        if lang == "te":
            return (
                f"📊 **{crop} సమగ్ర వ్యవసాయ ఆర్థిక విశ్లేషణ ({acres} ఎకరం/ఎకరాలు):**\n\n"
                f"**1. ఎకరానికి సాగు వ్యయాల వివరాలు (Cost A2+FL):**\n"
                f"• విత్తనాల ఖర్చు: ₹{cb['seed_expenditure']:,.0f}\n"
                f"• ఎరువులు & సూక్ష్మపోషకాలు: ₹{cb['fertilizer_nutrients']:,.0f}\n"
                f"• సాగునీటి వ్యయం: ₹{cb['irrigation_power']:,.0f}\n"
                f"• కూలీల ఖర్చులు: ₹{cb['hired_labour']:,.0f}\n"
                f"• ట్రాక్టర్ & యంత్రాల అద్దె: ₹{cb['tractor_machinery']:,.0f}\n"
                f"• సస్యరక్షణ మందులు: ₹{cb['crop_protection']:,.0f}\n"
                f"• **మొత్తం ఎకరానికి పెట్టుబడి (A2+FL):** **₹{cb['cost_a2_fl_comprehensive_per_acre']:,.0f}**\n"
                f"• **మొత్తం పొలం విస్తీర్ణానికి పెట్టుబడి ({acres} ఎకరాలు):** **₹{total_inv:,.0f}**\n\n"
                f"**2. ఆశించిన దిగుబడి & ఆదాయ పరిధి (క్వింటాళ్లలో):**\n"
                f"• సాధారణ దిగుబడి: **{ys['normal_expected']} క్వింటాళ్లు/ఎకరానికి** (మొత్తం: {ys['farm_total_normal_q']} క్వింటాళ్లు)\n"
                f"• ప్రతికూల పరిస్థితుల్లో: {ys['conservative_stress']} క్వింటాళ్లు | అనుకూల యాజమాన్యంలో: {ys['optimal_management']} క్వింటాళ్లు\n"
                f"• విక్రయ ధర (MSP/మార్కెట్ బెంచ్‌మార్క్): ₹{budget['price_benchmark_inr_q']:,.0f} / క్వింటాల్\n"
                f"• **స్థూల ఆదాయం (Gross Revenue):** ₹{fo['gross_revenue']['normal_inr']:,.0f}\n"
                f"• **నికర లాభం (Net Profit):** **₹{fo['net_profit']['normal_inr']:,.0f}** (పరిధి: ₹{fo['net_profit']['conservative_inr']:,.0f} నుండి ₹{fo['net_profit']['optimal_inr']:,.0f})\n"
                f"• పెట్టుబడిపై రాబడి (ROI): **{fo['roi_pct_normal']}%**\n\n"
                f"**3. బ్రేక్-ఈవెన్ విశ్లేషణ (నష్ట-లాభ సమాన బిందువు):**\n"
                f"• కనీస బ్రేక్-ఈవెన్ దిగుబడి: **{be['break_even_yield_q_per_acre']} క్వింటాళ్లు/ఎకరం** (పెట్టుబడి సమానమయ్యేందుకు)\n"
                f"• కనీస బ్రేక్-ఈవెన్ ధర: **₹{be['break_even_price_inr_per_q']} / క్వింటాల్**\n\n"
                f"**4. కిసాన్ క్రెడిట్ కార్డ్ (KCC) ఋణ అర్హత:**\n"
                f"• స్కేల్ ఆఫ్ ఫైనాన్స్ ఆధారిత ఋణ పరిమితి: **₹{kcc['total_kcc_credit_limit']:,.0f}**\n"
                f"• సాధారణ వడ్డీ రేటు: 7% p.a. | సకాలంలో చెల్లిస్తే 3% రాయితీతో సమర్థవంతమైన వడ్డీ: **కేవలం 4% p.a.**\n"
                f"• వార్షిక వడ్డీ ఆదా: ₹{kcc['annual_pri_subsidy_savings']:,.0f}\n\n"
                f"⚠️ *గమనిక: ఈ అంచనాలు CACP/DES అధికారిక ప్రమాణాలపై ఆధారపడినవి; వాతావరణ మరియు మార్కెట్ ఒడిదుడుకుల వల్ల వాస్తవ ఫలితాల్లో మార్పులు ఉండవచ్చు.*"
            )

        elif lang == "hi":
            return (
                f"📊 **{crop} व्यापक कृषि वित्तीय विश्लेषण ({acres} एकड़):**\n\n"
                f"**1. प्रति एकड़ लागत विवरण (Cost A2+FL):**\n"
                f"• बीज खर्च: ₹{cb['seed_expenditure']:,.0f}\n"
                f"• उर्वरक एवं पोषण: ₹{cb['fertilizer_nutrients']:,.0f}\n"
                f"• सिंचाई खर्च: ₹{cb['irrigation_power']:,.0f}\n"
                f"• श्रमिक मजदूरी: ₹{cb['hired_labour']:,.0f}\n"
                f"• ट्रैक्टर एवं मशीनरी: ₹{cb['tractor_machinery']:,.0f}\n"
                f"• पादप संरक्षण: ₹{cb['crop_protection']:,.0f}\n"
                f"• **प्रति एकड़ कुल लागत (A2+FL):** **₹{cb['cost_a2_fl_comprehensive_per_acre']:,.0f}**\n"
                f"• **कुल खेत की निवेश आवश्यकता ({acres} एकड़):** **₹{total_inv:,.0f}**\n\n"
                f"**2. अनुमानित पैदावार एवं आय (क्विंटल में):**\n"
                f"• सामान्य पैदावार: **{ys['normal_expected']} क्विंटल/एकड़** (कुल: {ys['farm_total_normal_q']} क्विंटल)\n"
                f"• न्यूनतम पैदावार: {ys['conservative_stress']} क्विंटल | अधिकतम पैदावार: {ys['optimal_management']} क्विंटल\n"
                f"• बेंचमार्क बिक्री मूल्य (MSP): ₹{budget['price_benchmark_inr_q']:,.0f} / क्विंटल\n"
                f"• **सकल राजस्व (Gross Revenue):** ₹{fo['gross_revenue']['normal_inr']:,.0f}\n"
                f"• **शुद्ध लाभ (Net Profit):** **₹{fo['net_profit']['normal_inr']:,.0f}** (दायरा: ₹{fo['net_profit']['conservative_inr']:,.0f} से ₹{fo['net_profit']['optimal_inr']:,.0f})\n"
                f"• निवेश पर प्रतिफल (ROI): **{fo['roi_pct_normal']}%**\n\n"
                f"**3. ब्रेक-ईवन विश्लेषण (लागत वसूली बिंदु):**\n"
                f"• ब्रेक-ईवन पैदावार: **{be['break_even_yield_q_per_acre']} क्विंटल/एकड़** (लागत बराबर करने हेतु)\n"
                f"• ब्रेक-ईवन मूल्य: **₹{be['break_even_price_inr_per_q']} / क्विंटल**\n\n"
                f"**4. किसान क्रेडिट कार्ड (KCC) ऋण सुविधा:**\n"
                f"• स्केल ऑफ फाइनेंस आधारित कुल क्रेडिट सीमा: **₹{kcc['total_kcc_credit_limit']:,.0f}**\n"
                f"• ब्याज दर: 7% p.a. | समय पर भुगतान करने पर 3% छूट के साथ प्रभावी ब्याज: **मात्र 4% p.a.**\n"
                f"• वार्षिक ब्याज बचत: ₹{kcc['annual_pri_subsidy_savings']:,.0f}\n\n"
                f"⚠️ *अस्वीकरण: ये आंकड़े CACP/DES के आधिकारिक मानकों पर आधारित हैं; वास्तविक लाभ मौसम और बाजार की स्थिति पर निर्भर करता है।*"
            )

        return (
            f"📊 **Comprehensive Farm Financial Analysis for {crop} ({acres} Acre(s)):**\n\n"
            f"**1. Itemized Cost of Cultivation per Acre (Cost A2+FL):**\n"
            f"• Seed Cost: ₹{cb['seed_expenditure']:,.0f}\n"
            f"• Fertilizers & Micronutrients: ₹{cb['fertilizer_nutrients']:,.0f}\n"
            f"• Irrigation & Energy: ₹{cb['irrigation_power']:,.0f}\n"
            f"• Labour Expenditure: ₹{cb['hired_labour']:,.0f}\n"
            f"• Machinery & Tillage Rental: ₹{cb['tractor_machinery']:,.0f}\n"
            f"• Crop Protection (Bio/Chemical): ₹{cb['crop_protection']:,.0f}\n"
            f"• **Total Cost of Cultivation per Acre (A2+FL):** **₹{cb['cost_a2_fl_comprehensive_per_acre']:,.0f}**\n"
            f"• **Total Farm Working Capital ({acres} Acre(s)):** **₹{total_inv:,.0f}**\n\n"
            f"**2. Expected Yield & Revenue Range:**\n"
            f"• Normal Expected Yield: **{ys['normal_expected']} Quintals/Acre** (Total: {ys['farm_total_normal_q']} Quintals)\n"
            f"• Yield Range: {ys['conservative_stress']} q (stress) to {ys['optimal_management']} q (optimal management)\n"
            f"• Selling Price Benchmark (MSP): ₹{budget['price_benchmark_inr_q']:,.0f} / Quintal\n"
            f"• **Gross Revenue:** ₹{fo['gross_revenue']['normal_inr']:,.0f}\n"
            f"• **Estimated Net Profit:** **₹{fo['net_profit']['normal_inr']:,.0f}** (Range: ₹{fo['net_profit']['conservative_inr']:,.0f} to ₹{fo['net_profit']['optimal_inr']:,.0f})\n"
            f"• Return on Investment (ROI): **{fo['roi_pct_normal']}%**\n\n"
            f"**3. Break-Even Metrics:**\n"
            f"• Break-Even Yield: **{be['break_even_yield_q_per_acre']} Quintals/Acre** (Formula: Total Cost / Price)\n"
            f"• Break-Even Selling Price: **₹{be['break_even_price_inr_per_q']} / Quintal** (Formula: Total Cost / Expected Yield)\n\n"
            f"**4. Kisan Credit Card (KCC) Crop Loan Eligibility:**\n"
            f"• Total KCC Credit Limit (Scale of Finance + 10% Household + 20% Maintenance): **₹{kcc['total_kcc_credit_limit']:,.0f}**\n"
            f"• Interest Rate: 7% p.a. | Effective rate with 3% Prompt Repayment Incentive (PRI): **4% p.a.**\n"
            f"• Annual Interest Subsidy Savings: ₹{kcc['annual_pri_subsidy_savings']:,.0f}\n\n"
            f"⚠️ *Disclaimer: All figures are institutional planning estimates derived from CACP/DES benchmarks. Actual outcomes vary with weather, disease pressure, and local mandi prices; these are not guaranteed profits.*"
        )


financial_service = FarmerFinancialService()
