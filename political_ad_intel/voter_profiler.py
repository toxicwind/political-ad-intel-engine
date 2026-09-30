"""
Voter File Demographic Scoring Simulator.

Applies Spanish-Surname Matching (SSM), TABOR fiscal sensitivity,
and multi-generational household income vulnerability heuristics.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Set


@dataclass
class VoterRecord:
    voter_id: str
    surname: str
    first_name: str
    address: str
    zip5: str
    is_homeowner: bool
    resident_ages: List[int]
    has_shift_or_hourly_worker: bool
    party_affiliation: str


@dataclass
class TargetingScorecard:
    voter_id: str
    spanish_surname_probability: float
    tabor_and_flat_tax_sensitivity: float
    multigen_income_split_index: float
    track_a_incumbent_receptivity: float
    track_b_negative_contrast_receptivity: float
    track_c_ballot_measure_receptivity: float
    primary_targeting_tier: str


class VoterFileScoringSimulator:
    TOP_HISPANIC_SURNAMES: Set[str] = {
        "ORTEGA", "GARCIA", "MARTINEZ", "RODRIGUEZ", "HERNANDEZ", "LOPEZ",
        "GONZALEZ", "PEREZ", "SANCHEZ", "RAMIREZ", "TORRES", "FLORES",
        "RIVERA", "GOMEZ", "DIAZ", "REYES", "MORALES", "CRUZ", "ORTIZ",
        "GUTIERREZ", "CHAVEZ", "RAMOS", "VAZQUEZ", "CASTILLO", "SILVA"
    }

    def score_voter(self, voter: VoterRecord) -> TargetingScorecard:
        norm_surname = voter.surname.strip().upper()
        if norm_surname in self.TOP_HISPANIC_SURNAMES:
            ssm_prob = 0.94
        elif any(norm_surname.endswith(suffix) for suffix in ("EZ", "AS", "OS")):
            ssm_prob = 0.65
        else:
            ssm_prob = 0.08

        base_fiscal = 0.35
        if voter.is_homeowner:
            base_fiscal += 0.35
        if voter.party_affiliation in ("U", "REP"):
            base_fiscal += 0.20
        fiscal_sensitivity = min(1.0, base_fiscal)

        has_senior = any(age >= 65 for age in voter.resident_ages)
        has_working_age = any(18 <= age < 65 for age in voter.resident_ages)
        multigen_index = 0.0

        if has_senior and has_working_age:
            multigen_index += 0.50
        elif has_senior:
            multigen_index += 0.30

        if voter.has_shift_or_hourly_worker:
            multigen_index += 0.40

        multigen_index = min(1.0, multigen_index)

        receptivity_a = (0.40 * multigen_index) + (0.35 * ssm_prob) + (0.25 * fiscal_sensitivity)
        receptivity_b = (0.45 * fiscal_sensitivity) + (0.35 * ssm_prob) + (0.20 * (1.0 if voter.party_affiliation == "U" else 0.5))
        receptivity_c = (0.60 * fiscal_sensitivity) + (0.25 * ssm_prob) + (0.15 * (1.0 if voter.is_homeowner else 0.2))

        avg_score = (receptivity_a + receptivity_b + receptivity_c) / 3.0
        if avg_score >= 0.70:
            tier = "TIER_1_SATURATION_TARGET"
        elif avg_score >= 0.50:
            tier = "TIER_2_SECONDARY_PERSUASION"
        else:
            tier = "TIER_3_LOW_EFFORT_TURNOUT"

        return TargetingScorecard(
            voter_id=voter.voter_id,
            spanish_surname_probability=round(ssm_prob, 3),
            tabor_and_flat_tax_sensitivity=round(fiscal_sensitivity, 3),
            multigen_income_split_index=round(multigen_index, 3),
            track_a_incumbent_receptivity=round(receptivity_a, 3),
            track_b_negative_contrast_receptivity=round(receptivity_b, 3),
            track_c_ballot_measure_receptivity=round(receptivity_c, 3),
            primary_targeting_tier=tier
        )
