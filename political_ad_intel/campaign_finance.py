"""
Campaign Finance Entity Resolver and Capital Pathway Tracer.

Correlates entities across FEC, Colorado TRACER, and corporate networks,
tracing donor capital to downstream policy messaging vectors.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class EntityType(str, Enum):
    CANDIDATE_COMMITTEE = "CANDIDATE_COMMITTEE"
    FEDERAL_SUPER_PAC = "FEDERAL_SUPER_PAC"
    STATE_ISSUE_COMMITTEE = "STATE_ISSUE_COMMITTEE"
    CORPORATE_DONOR = "CORPORATE_DONOR"
    INDIVIDUAL_DONOR = "INDIVIDUAL_DONOR"
    CREATIVE_AGENCY = "CREATIVE_AGENCY"
    DIRECT_MAIL_VENDOR = "DIRECT_MAIL_VENDOR"


@dataclass(frozen=True)
class Entity:
    entity_id: str
    name: str
    entity_type: EntityType
    jurisdiction: str
    registration_id: Optional[str] = None
    address: Optional[str] = None
    treasurer_or_agent: Optional[str] = None


@dataclass
class FinancialTransaction:
    transaction_id: str
    source_entity_id: str
    target_entity_id: str
    amount: float
    date: str
    purpose: str


@dataclass
class MessagingVector:
    vector_id: str
    sponsor_entity_id: str
    target_subject: str
    policy_domain: str
    core_narrative: str
    somatic_triggers: List[str] = field(default_factory=list)


class CampaignFinanceResolver:
    def __init__(self) -> None:
        self.entities: Dict[str, Entity] = {}
        self.transactions: List[FinancialTransaction] = []
        self.messaging_vectors: List[MessagingVector] = []
        self._agent_index: Dict[str, Set[str]] = {}

    def register_entity(self, entity: Entity) -> None:
        self.entities[entity.entity_id] = entity
        if entity.treasurer_or_agent:
            norm_agent = self._normalize_name(entity.treasurer_or_agent)
            self._agent_index.setdefault(norm_agent, set()).add(entity.entity_id)

    def record_transaction(self, transaction: FinancialTransaction) -> None:
        if transaction.source_entity_id not in self.entities:
            raise KeyError(f"Source entity {transaction.source_entity_id} not registered")
        if transaction.target_entity_id not in self.entities:
            raise KeyError(f"Target entity {transaction.target_entity_id} not registered")
        self.transactions.append(transaction)

    def attach_messaging_vector(self, vector: MessagingVector) -> None:
        if vector.sponsor_entity_id not in self.entities:
            raise KeyError(f"Sponsor entity {vector.sponsor_entity_id} not registered")
        self.messaging_vectors.append(vector)

    def find_shared_officers(self) -> Dict[str, List[Entity]]:
        overlaps: Dict[str, List[Entity]] = {}
        for agent_name, entity_ids in self._agent_index.items():
            if len(entity_ids) > 1:
                overlaps[agent_name] = [self.entities[eid] for eid in entity_ids]
        return overlaps

    def trace_donor_to_vectors(self, donor_entity_id: str) -> List[Dict[str, Any]]:
        if donor_entity_id not in self.entities:
            raise KeyError(f"Donor entity {donor_entity_id} not found")

        paths: List[Dict[str, Any]] = []
        direct_txs = [tx for tx in self.transactions if tx.source_entity_id == donor_entity_id]

        for tx in direct_txs:
            recipient = self.entities[tx.target_entity_id]
            recipient_vectors = [
                v for v in self.messaging_vectors if v.sponsor_entity_id == recipient.entity_id
            ]
            for vec in recipient_vectors:
                paths.append({
                    "donor": self.entities[donor_entity_id].name,
                    "contribution_amount": tx.amount,
                    "intermediary_entity": recipient.name,
                    "intermediary_type": recipient.entity_type.value,
                    "target_subject": vec.target_subject,
                    "policy_domain": vec.policy_domain,
                    "narrative": vec.core_narrative,
                    "somatic_triggers": vec.somatic_triggers,
                })

            secondary_txs = [
                stx for stx in self.transactions if stx.source_entity_id == recipient.entity_id
            ]
            for stx in secondary_txs:
                sec_recipient = self.entities[stx.target_entity_id]
                sec_vectors = [
                    v for v in self.messaging_vectors if v.sponsor_entity_id == sec_recipient.entity_id
                ]
                for svec in sec_vectors:
                    paths.append({
                        "donor": self.entities[donor_entity_id].name,
                        "contribution_amount": tx.amount,
                        "downstream_transfer": stx.amount,
                        "intermediary_entity": recipient.name,
                        "secondary_entity": sec_recipient.name,
                        "target_subject": svec.target_subject,
                        "policy_domain": svec.policy_domain,
                        "narrative": svec.core_narrative,
                        "somatic_triggers": svec.somatic_triggers,
                    })

        return paths

    @staticmethod
    def _normalize_name(name: str) -> str:
        return re.sub(r"[^A-Za-z]", "", name).upper()
