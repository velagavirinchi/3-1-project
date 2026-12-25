"""
Agricultural Mathematical Calculation Engine for KrishiMitra AI.
Calculates fertilizer commercial grade requirements (Urea, DAP, MOP), split schedules,
seed rates, plant population densities, spray dilution tank volumes, and break-even economics.
"""

import math
from typing import Dict, Any, List, Optional

class AgriCalculator:
    """Accurate agronomic calculations for Indian and global farming operations."""

    @staticmethod
    def calculate_fertilizer_npk(
        n_kg: float,
        p_kg: float,
        k_kg: float,
        area_acres: float = 1.0,
        unit_is_per_hectare: bool = False
    ) -> Dict[str, Any]:
        """
        Calculates commercial fertilizer quantities (DAP, Urea, MOP) from pure N-P-K recommendations.
        Accounts for 18% Nitrogen contained within DAP (18-46-0).
        """
        # Conversion if given in kg/ha
        factor = area_acres if not unit_is_per_hectare else (area_acres / 2.471)
        req_n = n_kg * factor
        req_p = p_kg * factor
        req_k = k_kg * factor

        # 1. Phosphorus from DAP (46% P2O5)
        dap_kg = (req_p / 0.46) if req_p > 0 else 0.0

        # 2. Nitrogen supplied by DAP (18% N)
        n_from_dap = dap_kg * 0.18

        # 3. Remaining Nitrogen needed from Urea (46% N)
        remaining_n = max(0.0, req_n - n_from_dap)
        urea_kg = (remaining_n / 0.46) if remaining_n > 0 else 0.0

        # 4. Potassium from Muriate of Potash / MOP (60% K2O)
        mop_kg = (req_k / 0.60) if req_k > 0 else 0.0

        # Bags calculation (assuming standard 45 kg bag for Urea, 50 kg for DAP & MOP)
        urea_bags = round(urea_kg / 45.0, 1)
        dap_bags = round(dap_kg / 50.0, 1)
        mop_bags = round(mop_kg / 50.0, 1)

        # Split Schedule
        # Basal: All DAP (P + part N) + 50% MOP + 25% Urea (if extra N required)
        # Top-dress 1: 50% of remaining Urea at active tillering / 30 DAS
        # Top-dress 2: 50% of remaining Urea + 50% MOP at panicle initiation / flowering
        schedule = [
            f"Basal Application (at sowing/transplanting): Entire DAP ({round(dap_kg, 1)} kg) + {round(mop_kg * 0.5, 1)} kg MOP + {round(urea_kg * 0.25, 1)} kg Urea.",
            f"1st Top Dressing (Active vegetative stage / 25-30 days): {round(urea_kg * 0.375, 1)} kg Urea.",
            f"2nd Top Dressing (Panicle initiation / flowering stage / 55-60 days): {round(urea_kg * 0.375, 1)} kg Urea + {round(mop_kg * 0.5, 1)} kg MOP."
        ]

        return {
            "area_acres": area_acres,
            "target_npk_pure": {"N": round(req_n, 1), "P": round(req_p, 1), "K": round(req_k, 1)},
            "commercial_fertilizers": {
                "dap_kg": round(dap_kg, 1),
                "dap_bags_50kg": dap_bags,
                "urea_kg": round(urea_kg, 1),
                "urea_bags_45kg": urea_bags,
                "mop_kg": round(mop_kg, 1),
                "mop_bags_50kg": mop_bags
            },
            "nitrogen_balance": {
                "total_n_required": round(req_n, 1),
                "n_from_dap": round(n_from_dap, 1),
                "n_from_urea": round(remaining_n, 1)
            },
            "split_schedule": schedule
        }

    @staticmethod
    def calculate_plant_population(
        row_spacing_cm: float,
        plant_spacing_cm: float,
        area_acres: float = 1.0
    ) -> Dict[str, Any]:
        """Calculates optimal plant population per acre based on geometry spacing."""
        area_sq_meters = area_acres * 4046.86
        row_m = row_spacing_cm / 100.0
        plant_m = plant_spacing_cm / 100.0
        area_per_plant = row_m * plant_m

        total_plants = int(area_sq_meters / area_per_plant) if area_per_plant > 0 else 0
        return {
            "area_acres": area_acres,
            "row_spacing_cm": row_spacing_cm,
            "plant_spacing_cm": plant_spacing_cm,
            "area_per_plant_sqm": round(area_per_plant, 4),
            "total_plant_population": total_plants,
            "plants_per_hectare": int(total_plants * 2.471)
        }

    @staticmethod
    def calculate_seed_rate(
        plant_population_target: int,
        test_weight_1000_grains_g: float,
        germination_pct: float = 85.0,
        purity_pct: float = 98.0
    ) -> Dict[str, Any]:
        """Calculates seed requirement in kg/acre considering purity, germination, and seed size."""
        real_value = (germination_pct * purity_pct) / 100.0
        weight_per_seed_g = test_weight_1000_grains_g / 1000.0
        seeds_needed = plant_population_target / (real_value / 100.0)
        seed_weight_kg = (seeds_needed * weight_per_seed_g) / 1000.0

        return {
            "target_plants": plant_population_target,
            "test_weight_g": test_weight_1000_grains_g,
            "germination_pct": germination_pct,
            "purity_pct": purity_pct,
            "real_value_pct": round(real_value, 2),
            "seed_required_kg_per_acre": round(seed_weight_kg, 2)
        }

    @staticmethod
    def calculate_spray_dilution(
        dosage_rate: float,
        unit: str = "ml_per_liter",
        knapsack_tank_capacity_l: float = 15.0,
        water_volume_l_per_acre: float = 200.0
    ) -> Dict[str, Any]:
        """Calculates chemical required per knapsack sprayer tank and total chemical per acre."""
        amount_per_tank = dosage_rate * knapsack_tank_capacity_l
        tanks_per_acre = math.ceil(water_volume_l_per_acre / knapsack_tank_capacity_l)
        total_chemical_per_acre = dosage_rate * water_volume_l_per_acre

        return {
            "water_volume_per_acre_l": water_volume_l_per_acre,
            "tank_capacity_l": knapsack_tank_capacity_l,
            "chemical_per_tank": round(amount_per_tank, 2),
            "unit": "ml" if "ml" in unit else "g",
            "total_tanks_per_acre": tanks_per_acre,
            "total_chemical_per_acre": round(total_chemical_per_acre, 2)
        }

    @staticmethod
    def calculate_farm_break_even(
        total_cultivation_cost_per_acre: float,
        expected_yield_quintals: float,
        selling_price_per_quintal: float,
        farm_size_acres: float = 1.0
    ) -> Dict[str, Any]:
        """Calculates gross revenue, net margin, and break-even yield per acre."""
        total_cost = total_cultivation_cost_per_acre * farm_size_acres
        gross_return = expected_yield_quintals * selling_price_per_quintal * farm_size_acres
        net_profit = gross_return - total_cost
        break_even_yield_q = total_cultivation_cost_per_acre / selling_price_per_quintal if selling_price_per_quintal > 0 else 0.0
        roi_pct = (net_profit / total_cost * 100.0) if total_cost > 0 else 0.0

        return {
            "farm_size_acres": farm_size_acres,
            "total_cost": round(total_cost, 2),
            "gross_return": round(gross_return, 2),
            "net_profit": round(net_profit, 2),
            "break_even_yield_quintals_per_acre": round(break_even_yield_q, 2),
            "roi_pct": round(roi_pct, 1)
        }


agri_calculator = AgriCalculator()

