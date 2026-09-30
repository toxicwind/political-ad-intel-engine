"""
Semantic Contradiction and Cognitive Depletion Engine.

Detects topic-level polarity collisions delivered to the same residential address
and models information-theoretic affective divergence entropy and signal jamming.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple


class PolicyTopic(str, Enum):
    GROCERY_FOOD_PRICES = "GROCERY_FOOD_PRICES"
    ENERGY_AND_UTILITIES = "ENERGY_AND_UTILITIES"
    TAX_BURDEN_MIDDLE_CLASS = "TAX_BURDEN_MIDDLE_CLASS"
    RETIREMENT_SECURITY = "RETIREMENT_SECURITY"
    PUBLIC_CORRUPTION = "PUBLIC_CORRUPTION"
    HEALTHCARE_COSTS = "HEALTHCARE_COSTS"


class AssertionPolarity(int, Enum):
    REDUCES_COST_OR_PROTECTS = 1
    INCREASES_COST_OR_THREATENS = -1
    NEUTRAL_OR_STRUCTURAL = 0


class AffectiveTone(str, Enum):
    CIVIC_REASSURANCE = "CIVIC_REASSURANCE"
    PANIC_ALARM = "PANIC_ALARM"
    SATIRICAL_SKEPTICISM = "SATIRICAL_SKEPTICISM"


@dataclass
class MailItem:
    item_id: str
    sponsor_name: str
    beneficiary_or_actor: str
    topic: PolicyTopic
    assertion_text: str
    polarity: AssertionPolarity
    affective_tone: AffectiveTone
    cited_authority: Optional[str] = None
    postal_permit: Optional[str] = None


@dataclass
class ContradictionPair:
    item_a: MailItem
    item_b: MailItem
    topic: PolicyTopic
    description: str
    authority_conflict: bool


@dataclass
class CognitiveDepletionMetrics:
    total_items_in_batch: int
    contradiction_count: int
    topic_collision_density: float
    affective_divergence_entropy: float
    epistemic_authority_conflict_rate: float
    composite_signal_jamming_index: float


class SemanticContradictionEngine:
    def analyze_batch(self, items: List[MailItem]) -> Tuple[List[ContradictionPair], CognitiveDepletionMetrics]:
        if not items:
            return [], CognitiveDepletionMetrics(0, 0, 0.0, 0.0, 0.0, 0.0)

        contradictions: List[ContradictionPair] = []
        n = len(items)

        for i in range(n):
            for j in range(i + 1, n):
                a, b = items[i], items[j]
                if a.topic == b.topic:
                    if (a.polarity == AssertionPolarity.REDUCES_COST_OR_PROTECTS and
                        b.polarity == AssertionPolarity.INCREASES_COST_OR_THREATENS) or \
                       (a.polarity == AssertionPolarity.INCREASES_COST_OR_THREATENS and
                        b.polarity == AssertionPolarity.REDUCES_COST_OR_PROTECTS):

                        has_auth_conflict = bool(a.cited_authority and b.cited_authority)
                        desc = (
                            f"Polarity collision on {a.topic.value}: '{a.sponsor_name}' asserts "
                            f"protection/reduction while '{b.sponsor_name}' asserts threat/inflation."
                        )
                        contradictions.append(ContradictionPair(
                            item_a=a,
                            item_b=b,
                            topic=a.topic,
                            description=desc,
                            authority_conflict=has_auth_conflict
                        ))

        total_pairs = (n * (n - 1)) / 2 if n > 1 else 1.0
        topic_density = len(contradictions) / total_pairs

        tone_counts: Dict[AffectiveTone, int] = {}
        for item in items:
            tone_counts[item.affective_tone] = tone_counts.get(item.affective_tone, 0) + 1

        entropy = 0.0
        for count in tone_counts.values():
            p = count / n
            if p > 0:
                entropy -= p * math.log2(p)
        normalized_entropy = min(1.0, entropy / math.log2(3))

        auth_conflicts = sum(1 for c in contradictions if c.authority_conflict)
        auth_rate = (auth_conflicts / len(contradictions)) if contradictions else 0.0

        signal_jamming = (0.50 * topic_density) + (0.30 * normalized_entropy) + (0.20 * auth_rate)
        signal_jamming = round(min(1.0, max(0.0, signal_jamming)), 4)

        metrics = CognitiveDepletionMetrics(
            total_items_in_batch=n,
            contradiction_count=len(contradictions),
            topic_collision_density=round(topic_density, 4),
            affective_divergence_entropy=round(normalized_entropy, 4),
            epistemic_authority_conflict_rate=round(auth_rate, 4),
            composite_signal_jamming_index=signal_jamming
        )

        return contradictions, metrics
