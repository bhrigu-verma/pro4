"""Medication tracking and drug interaction checker service."""
from dataclasses import dataclass, field
from datetime import datetime, time
from typing import List, Optional, Dict


# WHO Essential Medicines drug interactions (simplified)
DRUG_INTERACTIONS: Dict[str, Dict[str, str]] = {
    "metformin": {
        "alcohol": "Increased risk of lactic acidosis. Avoid alcohol.",
        "contrast_dye": "May cause kidney injury. Stop 48 hours before procedures.",
        "antacids": "May reduce absorption. Take 2 hours apart.",
    },
    "amlodipine": {
        "simvastatin": "Increased risk of muscle damage. Limit simvastatin dose.",
        "grapefruit": "May increase blood levels. Avoid grapefruit.",
        "cyclosporine": "Increased amlodipine levels. Monitor closely.",
    },
    "atenolol": {
        "verapamil": "Risk of severe bradycardia and heart block.",
        "clonidine": "Risk of rebound hypertension if clonidine stopped.",
        "insulin": "May mask hypoglycemia symptoms. Monitor closely.",
    },
    "aspirin": {
        "warfarin": "Increased bleeding risk. Monitor INR closely.",
        "ibuprofen": "Reduces aspirin's cardioprotective effect.",
        "methotrexate": "Increased methotrexate toxicity.",
    },
    "omeprazole": {
        "clopidogrel": "Reduces clopidogrel effectiveness. Use pantoprazole instead.",
        "methotrexate": "May increase methotrexate levels.",
        "iron": "Reduces iron absorption. Space doses.",
    },
    "warfarin": {
        "aspirin": "Increased bleeding risk. Monitor INR.",
        "vitamin_k": "Reduces warfarin effectiveness.",
        "fluconazole": "Increases warfarin levels. Monitor INR.",
    },
    "paracetamol": {
        "warfarin": "May increase INR with regular use.",
        "alcohol": "Increased risk of liver damage.",
        "isoniazid": "Increased hepatotoxicity risk.",
    },
}

# Common Indian brand name to generic mapping
BRAND_TO_GENERIC: Dict[str, str] = {
    "glycomet": "metformin", "glucophage": "metformin",
    "stamlo": "amlodipine", "amlong": "amlodipine",
    "aten": "atenolol", "tenormin": "atenolol",
    "ecosprin": "aspirin", "disprin": "aspirin",
    "omez": "omeprazole", "prilosec": "omeprazole",
    "crocin": "paracetamol", "dolo": "paracetamol",
    "coumadin": "warfarin",
}


@dataclass
class Medication:
    name: str
    generic_name: str
    dose: str
    frequency: str  # "morning", "evening", "twice_daily", "thrice_daily"
    taken_today: bool = False
    last_taken: Optional[str] = None


@dataclass
class MedicationSchedule:
    patient_id: str
    medications: List[Medication] = field(default_factory=list)
    interactions: List[Dict[str, str]] = field(default_factory=list)
    adherence_percent: float = 0.0
    next_reminder: Optional[str] = None


def normalize_drug_name(name: str) -> str:
    """Convert brand names to generic names."""
    cleaned = name.strip().lower()
    # Remove dosage info
    for suffix in ["mg", "ml", "g", "mcg", "tab", "cap", "tablet", "capsule"]:
        cleaned = cleaned.replace(suffix, "").strip()
    # Remove digits
    cleaned = "".join(c for c in cleaned if not c.isdigit()).strip()
    return BRAND_TO_GENERIC.get(cleaned, cleaned)


def check_interactions(medications: List[str]) -> List[Dict[str, str]]:
    """Check for drug-drug interactions."""
    generics = [normalize_drug_name(m) for m in medications]
    interactions = []

    for i, drug_a in enumerate(generics):
        for j, drug_b in enumerate(generics):
            if i >= j:
                continue
            if drug_a in DRUG_INTERACTIONS and drug_b in DRUG_INTERACTIONS.get(drug_a, {}):
                interactions.append({
                    "drug_a": medications[i],
                    "drug_b": medications[j],
                    "severity": "warning",
                    "message": DRUG_INTERACTIONS[drug_a][drug_b],
                })
            elif drug_b in DRUG_INTERACTIONS and drug_a in DRUG_INTERACTIONS.get(drug_b, {}):
                interactions.append({
                    "drug_a": medications[j],
                    "drug_b": medications[i],
                    "severity": "warning",
                    "message": DRUG_INTERACTIONS[drug_b][drug_a],
                })

    return interactions


def generate_medication_schedule(
    medications: List[Dict[str, str]],
) -> MedicationSchedule:
    """Generate daily medication schedule with reminders."""
    meds = []
    names = []
    for m in medications:
        generic = normalize_drug_name(m.get("name", ""))
        med = Medication(
            name=m.get("name", "Unknown"),
            generic_name=generic,
            dose=m.get("dose", ""),
            frequency=m.get("frequency", "once_daily"),
        )
        meds.append(med)
        names.append(m.get("name", ""))

    interactions = check_interactions(names)

    return MedicationSchedule(
        patient_id=m.get("patient_id", ""),
        medications=meds,
        interactions=interactions,
        adherence_percent=0.0,
        next_reminder="08:00 AM",
    )
