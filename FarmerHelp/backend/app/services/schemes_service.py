"""
KrishiMitra AI -- Government Agricultural Scheme Intelligence Engine (schemes_service.py)
Provides accurate, verified retrieval and application guidance for Central and State agricultural programmes:
  - PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)
  - PMFBY (Pradhan Mantri Fasal Bima Yojana)
  - KCC (Kisan Credit Card Scheme)
  - MIDH (Mission for Integrated Development of Horticulture)
  - SMAM (Sub-Mission on Agricultural Mechanization)
  - PMKSY (Pradhan Mantri Krishi Sinchayee Yojana - Per Drop More Crop)
  - State Schemes: Telangana (Rythu Bharosa, Rythu Bima), Andhra Pradesh (YSR Rythu Bharosa, Sunna Vaddi),
    Maharashtra (Namo Shetkari), Madhya Pradesh (Mukhyamantri Kisan Kalyan), Karnataka (Krishi Bhagya).
"""

import re
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

OFFICIAL_SCHEMES_DATABASE = [
    {
        "id": "pm_kisan",
        "name": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
        "acronym": "PM-KISAN",
        "level": "Central",
        "ministry": "Ministry of Agriculture & Farmers Welfare, Government of India",
        "official_portal": "https://pmkisan.gov.in",
        "status": "Active / Central Sector Scheme (100% funding by GoI)",
        "benefit": "₹6,000 per year distributed in 3 equal four-monthly installments of ₹2,000 directly into the farmer's Aadhaar-seeded bank account via Direct Benefit Transfer (DBT).",
        "eligibility": [
            "All landholding farmer families who own cultivable land in their names.",
            "Mandatory e-KYC linked with Aadhaar and active bank account.",
            "Exclusions: Institutional landholders, constitutional post holders, serving/retired government officers/employees, pensioners with monthly pension >= ₹10,000, professionals (doctors, engineers, lawyers, CAs), and individuals who paid income tax in last assessment year."
        ],
        "documents_required": [
            "Aadhaar Card (linked to active mobile number for OTP)",
            "Land Ownership Documents (Record of Rights / RoR / 1-B / Patta / Khatauni)",
            "Aadhaar-seeded Bank Account Passbook",
            "Citizenship / Domicile proof"
        ],
        "application_procedure": [
            "Online: Visit official portal (https://pmkisan.gov.in) -> Click 'Farmers Corner' -> 'New Farmer Registration'.",
            "Select Rural or Urban Farmer Registration, enter Aadhaar number and mobile, verify via OTP.",
            "Fill in land survey number, sub-division number, khata number, and upload land record copy.",
            "Offline: Apply via local Common Service Centre (CSC) or Village Revenue Officer / Agriculture Extension Officer."
        ],
        "keywords": ["pm kisan", "pmkisan", "samman nidhi", "6000", "2000 installment", "రైతు సమ్మాన్ నిధి", "పీఎం కిసాన్", "सम्मान निधि", "पीएम किसान"]
    },
    {
        "id": "pmfby",
        "name": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
        "acronym": "PMFBY",
        "level": "Central",
        "ministry": "Ministry of Agriculture & Farmers Welfare, Government of India",
        "official_portal": "https://pmfby.gov.in",
        "status": "Active / Multi-peril Yield and Weather Index Insurance",
        "benefit": "Comprehensive financial protection against non-preventable natural risks (drought, flood, unseasonal rains, pest epidemics, post-harvest cyclonic damage within 14 days of harvest). Highly subsidized farmer premium.",
        "farmer_premium_rates": {
            "Kharif Foodgrains & Oilseeds": "2.0% of Sum Insured",
            "Rabi Foodgrains & Oilseeds": "1.5% of Sum Insured",
            "Annual Commercial & Horticultural Crops": "5.0% of Sum Insured",
            "Government Subsidy": "Balance actuarial premium shared 50:50 between Central and State Governments (90:10 in NE states)."
        },
        "eligibility": [
            "All farmers growing notified crops in notified areas (loanee and non-loanee farmers alike).",
            "Sharecroppers and tenant farmers with valid cultivation certificates are eligible."
        ],
        "documents_required": [
            "Aadhaar Card",
            "Bank Account Passbook / Statement",
            "Land Record (Pahani / Adangal / RoR / 1-B)",
            "Sowing Certificate issued by Patwari / Village Agriculture Extension Officer",
            "Tenant / Lease Agreement (for tenant farmers)"
        ],
        "application_procedure": [
            "Cut-off dates: Typically July 31 for Kharif crops; December 31 for Rabi crops.",
            "Apply via National Crop Insurance Portal (https://pmfby.gov.in), nearest CSC, commercial bank branch, or Crop Insurance App.",
            "Claim Intimation: In case of localized disaster (hailstorm, inundation, landslide), report within 72 hours via Crop Insurance App or Toll-Free number 14447."
        ],
        "keywords": ["pmfby", "crop insurance", "fasal bima", "bima yojana", "పంటల బీమా", "బీమా", "फसल बीमा", "बीमा योजना"]
    },
    {
        "id": "kcc",
        "name": "Kisan Credit Card (KCC) Scheme",
        "acronym": "KCC",
        "level": "Central",
        "ministry": "Ministry of Finance & Ministry of Agriculture & Farmers Welfare / RBI & NABARD",
        "official_portal": "https://agricoop.nic.in",
        "status": "Active / Institutional Concessional Agricultural Credit",
        "benefit": "Adequate and timely short-term credit for crop cultivation, post-harvest expenses, household consumption (10%), and farm asset maintenance (20%). Subsidized interest rate of 7% p.a., reduced to 4% p.a. upon prompt repayment.",
        "interest_subvention_details": [
            "Benchmark Interest: 7.0% p.a. for loans up to ₹3.0 Lakh.",
            "Prompt Repayment Incentive (PRI): 3.0% subsidy provided by GoI for repayment within due date, making net effective interest only 4.0% p.a.",
            "Collateral-free limit: Up to ₹1.60 Lakh without any land mortgage or collateral (extendable to ₹2.0 Lakh for dairy/fisheries allied cards)."
        ],
        "eligibility": [
            "Individual farmers, joint borrowers, tenant farmers, oral lessees, and Self Help Groups (SHGs) / Joint Liability Groups (JLGs) engaged in agriculture or allied activities (dairy, poultry, fisheries)."
        ],
        "documents_required": [
            "Duly completed KCC Application Form",
            "Two Passport size photographs",
            "Identity and Address Proof (Aadhaar Card / Voter ID)",
            "Land title deeds / Pahani / 1-B / Adangal with land map",
            "Crop pattern certificate / Sowing declaration"
        ],
        "application_procedure": [
            "Submit simplified single-page KCC form to any Public Sector Bank, Regional Rural Bank (RRB), or Primary Agricultural Cooperative Society (PACS).",
            "Banks are mandated by RBI to process and sanction KCC applications within 14 days of complete document submission."
        ],
        "keywords": ["kcc", "kisan credit card", "crop loan", "scale of finance", "agriculture loan", "రైతు రుణ పరిమితి", "కిసాన్ క్రెడిట్ కార్డు", "किसान क्रेडिट कार्ड", "फसल ऋण"]
    },
    {
        "id": "pmksy_micro_irrigation",
        "name": "PMKSY - Per Drop More Crop (PDMC) Micro-Irrigation",
        "acronym": "PMKSY-PDMC",
        "level": "Central & State Joint",
        "ministry": "Ministry of Agriculture & Farmers Welfare / Department of Agriculture & Farmers Welfare",
        "official_portal": "https://pmksy.gov.in",
        "status": "Active / Water Use Efficiency Scheme",
        "benefit": "Capital subsidy for installing Drip Irrigation and Micro-Sprinkler systems. Increases water use efficiency by up to 50% and fertilizer use efficiency by 30-40% through fertigation.",
        "subsidy_scale": [
            "Small & Marginal Farmers (up to 5 acres / 2 hectares): 55% of indicative unit cost subsidized (Central 33% + State 22%).",
            "Other Farmers (> 5 acres): 45% of indicative unit cost subsidized (Central 27% + State 18%).",
            "State Top-ups: Several states (e.g. Telangana, Andhra Pradesh, Gujarat, Maharashtra) provide additional state top-up subsidies up to 70-100% for SC/ST and marginal farmers."
        ],
        "eligibility": [
            "All landholding farmers with an assured water source (borewell, open well, farm pond, or canal outlet)."
        ],
        "documents_required": [
            "Aadhaar Card",
            "Land RoR (Record of Rights / 1-B / Pahani / 7/12 extract)",
            "Water source certificate / electricity connection receipt or borewell certificate",
            "Soil & Water testing report (where requested by state horticulture dept)",
            "Bank passbook copy"
        ],
        "application_procedure": [
            "Apply via State Micro Irrigation Project portal (e.g., TSMIP in Telangana, APMIP in Andhra Pradesh, MahaDBT in Maharashtra).",
            "Field survey and GPS mapping by horticulture officer and approved MI vendor.",
            "Sanction order issued, system installed, and post-installation joint physical inspection completed before DBT subsidy release."
        ],
        "keywords": ["pmksy", "drip irrigation", "sprinkler", "micro irrigation", "per drop more crop", "డ్రిప్ సబ్సిడీ", "బిందు సేద్యం", "ड्रिप सिंचाई", "स्प्रिंकलर"]
    },
    {
        "id": "smam_machinery",
        "name": "Sub-Mission on Agricultural Mechanization (SMAM)",
        "acronym": "SMAM",
        "level": "Central & State Joint",
        "ministry": "Ministry of Agriculture & Farmers Welfare, Government of India",
        "official_portal": "https://agrimachinery.nic.in",
        "status": "Active / Farm Mechanization Scheme",
        "benefit": "Direct capital subsidies for individual procurement of farm equipment and establishment of Custom Hiring Centres (CHCs):",
        "subsidy_scale": [
            "Individual Farmers: 40% to 50% subsidy on tractors, power tillers, rotavators, laser levellers, drone sprayers, multi-crop threshers, and combine harvesters.",
            "Women, SC, ST, Small & Marginal Farmers: Preferential 50% subsidy rate.",
            "Custom Hiring Centre (CHC): Up to 40% financial assistance (project cost up to ₹10–25 Lakh) to village entrepreneurs, FPOs, and cooperatives to provide affordable machinery rental."
        ],
        "eligibility": [
            "All Indian farmers holding cultivable agricultural land.",
            "Beneficiary should not have availed machinery subsidy on the same equipment category in the previous 5–7 years."
        ],
        "documents_required": [
            "Aadhaar Card",
            "Land Revenue Documents (RoR / Pahani / 7/12)",
            "Caste Certificate (for SC/ST affirmative benefit)",
            "Aadhaar-linked Bank Passbook",
            "Valid driving license (for tractor procurement)"
        ],
        "application_procedure": [
            "Register on DBT Farm Machinery Portal (https://agrimachinery.nic.in) using Aadhaar and mobile number.",
            "Select implement category, approved manufacturer and local dealer.",
            "Receive administrative approval, purchase from registered dealer, submit invoice and serial number for physical verification."
        ],
        "keywords": ["smam", "machinery subsidy", "tractor subsidy", "rotavator subsidy", "farm equipment", "ట్రాక్టర్ సబ్సిడీ", "వ్యవసాయ యంత్రాలు", "कृषि यंत्र सब्सिडी", "ट्रैक्टर सब्सिडी"]
    },
    {
        "id": "telangana_rythu_bharosa",
        "name": "Telangana Rythu Bharosa / Rythu Bandhu & Rythu Bima",
        "acronym": "Rythu Bharosa / Rythu Bima",
        "level": "State (Telangana)",
        "ministry": "Department of Agriculture, Government of Telangana",
        "official_portal": "https://rythubandhu.telangana.gov.in",
        "status": "Active / State Flagship Investment Support",
        "benefit": "Direct agricultural investment support for seeds, fertilizers, and field preparation, along with free life insurance for farming families:",
        "schemes_details": [
            "Investment Support (Rythu Bharosa): ₹15,000 per acre per year (₹7,500/acre each for Kharif and Rabi seasons) directly transferred via DBT to patta-holder farmers.",
            "Rythu Bima (Farmer Life Insurance): Free ₹5,00,000 term life insurance coverage for all enrolled farmers aged 18–59 years holding land patta passbooks; 100% premium paid by Telangana State Government. Claim paid within 10 days of demise."
        ],
        "eligibility": [
            "Farmers possessing e-Title Deed / Pattadar Passbook issued through Dharani portal in Telangana.",
            "Age 18 to 59 years for Rythu Bima coverage."
        ],
        "documents_required": [
            "Pattadar Passbook / Dharani Khata Number",
            "Aadhaar Card",
            "Aadhaar-seeded Bank Account Passbook",
            "Nominee details and Aadhaar (for Rythu Bima)"
        ],
        "application_procedure": [
            "Passbook holders are mapped automatically by local Agriculture Extension Officers (AEOs) in the Rythu Bandhu / Rythu Bima database.",
            "Farmers can check sanction status at Rythu Bandhu portal using Pattadar Passbook number."
        ],
        "keywords": ["rythu bharosa", "rythu bandhu", "rythu bima", "telangana farmer scheme", "రైతు భరోసా", "రైతు బంధు", "రైతు బీమా"]
    },
    {
        "id": "ap_ysr_rythu_bharosa",
        "name": "Andhra Pradesh YSR Rythu Bharosa & Sunna Vaddi Panta Runalu",
        "acronym": "YSR Rythu Bharosa",
        "level": "State (Andhra Pradesh)",
        "ministry": "Department of Agriculture, Government of Andhra Pradesh",
        "official_portal": "https://ysrrythubharosa.ap.gov.in",
        "status": "Active / State Flagship Farmer Assistance",
        "benefit": "Comprehensive financial support including ₹13,500/year investment assistance, free crop insurance, and zero-interest crop loans:",
        "schemes_details": [
            "Rythu Bharosa: ₹13,500 per farmer family per year (₹7,500 state component + ₹6,000 PM-KISAN) in 3 seasonal installments.",
            "Tenant Farmers Assistance: ₹13,500/year to landless SC, ST, BC, and Minority tenant farmers holding Crop Cultivator Rights Card (CCRC).",
            "YSR Sunna Vaddi Panta Runalu: Zero-interest crop loans up to ₹1,00,000 for farmers who repay their crop loans within the 1-year timeline (100% interest reimbursed by state government).",
            "Free Crop Insurance: Entire farmer share of PMFBY crop insurance premium paid by Andhra Pradesh State Government."
        ],
        "eligibility": [
            "Landowner farmer families and tenant farmers with valid CCRC agreements in Andhra Pradesh."
        ],
        "documents_required": [
            "Aadhaar Card",
            "Pattadar Passbook / 1-B / Webland record",
            "CCRC agreement (for tenant cultivators)",
            "Aadhaar-linked Bank Account"
        ],
        "application_procedure": [
            "Village Agriculture Assistants (VAAs) at Rythu Bharosa Kendras (RBKs) verify land records and publish social audit eligibility lists."
        ],
        "keywords": ["ysr rythu bharosa", "andhra farmer scheme", "sunna vaddi", "ccrc", "వైఎస్సార్ రైతు భరోసా", "సున్నా వడ్డీ"]
    }
]


class SchemeIntelligenceService:
    """Specialized engine for agricultural scheme retrieval and guidance."""

    def search_schemes(self, query: str, state: Optional[str] = None) -> List[Dict[str, Any]]:
        """Matches user query against schemes database, prioritizing state and topic relevance."""
        q_low = query.lower()
        matches = []

        for scheme in OFFICIAL_SCHEMES_DATABASE:
            score = 0
            # Keyword matching
            for kw in scheme["keywords"]:
                if kw in q_low:
                    score += 3
            # Title & ID matching
            if scheme["id"] in q_low or scheme["acronym"].lower() in q_low:
                score += 4
            # General topic matches
            if "loan" in q_low and scheme["id"] == "kcc":
                score += 2
            if ("insurance" in q_low or "bima" in q_low or "బీమా" in q_low or "बीमा" in q_low) and scheme["id"] == "pmfby":
                score += 2
            if ("subsidy" in q_low or "machinery" in q_low or "tractor" in q_low) and scheme["id"] == "smam_machinery":
                score += 2
            if ("drip" in q_low or "sprinkler" in q_low or "water" in q_low) and scheme["id"] == "pmksy_micro_irrigation":
                score += 2
            if ("pm kisan" in q_low or "installment" in q_low or "6000" in q_low) and scheme["id"] == "pm_kisan":
                score += 3

            # State filtering
            if state:
                state_low = state.lower()
                if "telangana" in state_low and "telangana" in scheme.get("level", "").lower():
                    score += 2
                elif "andhra" in state_low and "andhra" in scheme.get("level", "").lower():
                    score += 2

            if score > 0:
                matches.append((score, scheme))

        # Sort by relevance score
        matches.sort(key=lambda x: x[0], reverse=True)
        return [m[1] for m in matches[:3]]

    def format_scheme_report(self, scheme: Dict[str, Any], lang: str = "en") -> str:
        """Formats scheme details into an actionable guide with official portal citations."""
        name = scheme["name"]
        portal = scheme["official_portal"]
        benefit = scheme["benefit"]
        el_list = "\n".join(f"  • {e}" for e in scheme["eligibility"])
        doc_list = "\n".join(f"  • {d}" for d in scheme["documents_required"])
        proc_list = "\n".join(f"  {i+1}. {p}" for i, p in enumerate(scheme["application_procedure"]))

        if lang == "te":
            return (
                f"🏛️ **ప్రభుత్వ పథక సమాచారం: {name}**\n\n"
                f"• **అధికారిక వెబ్‌సైట్ / పోర్టల్:** [{portal}]({portal})\n"
                f"• **పథకం ప్రయోజనాలు:** {benefit}\n\n"
                f"📋 **అర్హత నిబంధనలు:**\n{el_list}\n\n"
                f"📄 **అవసరమైన పత్రాలు (Documents Required):**\n{doc_list}\n\n"
                f"📝 **దరఖాస్తు విధానం (Step-by-Step):**\n{proc_list}\n\n"
                f"💡 *సూచన: మీ గ్రామ వ్యవసాయ సహాయకుడిని (AEO/VAA) లేదా సమీప మీ-సేవ/CSC కేంద్రాన్ని సంప్రదించి ధృవీకరించుకోవచ్చు.*"
            )
        elif lang == "hi":
            return (
                f"🏛️ **सरकारी योजना विवरण: {name}**\n\n"
                f"• **आधिकारिक पोर्टल:** [{portal}]({portal})\n"
                f"• **योजना के लाभ:** {benefit}\n\n"
                f"📋 **पात्रता मानदंड:**\n{el_list}\n\n"
                f"📄 **आवश्यक दस्तावेज:**\n{doc_list}\n\n"
                f"📝 **आवेदन प्रक्रिया:**\n{proc_list}\n\n"
                f"💡 *सलाह: नजदीकी सीएससी केंद्र या कृषि विस्तार अधिकारी से संपर्क करके आवेदन सत्यापन करवाएं।*"
            )

        return (
            f"🏛️ **Official Government Agricultural Scheme: {name}**\n\n"
            f"• **Official Verified Portal:** [{portal}]({portal})\n"
            f"• **Core Financial Benefit:** {benefit}\n\n"
            f"📋 **Eligibility Criteria:**\n{el_list}\n\n"
            f"📄 **Required Documents:**\n{doc_list}\n\n"
            f"📝 **Application Procedure:**\n{proc_list}\n\n"
            f"💡 *Advisory: Ensure your Aadhaar is linked to your bank account and mobile number for seamless DBT subsidy transfers.*"
        )


schemes_service = SchemeIntelligenceService()
