"""
End-to-End Political Ad Intelligence and OSINT Execution Pipeline.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional

from .ocr_normalizer import DirectMailParser, DirectMailDossier
from .synthetic_detector import SyntheticCampaignArtifactDetector, SyntheticDetectionReport
from .campaign_finance import CampaignFinanceResolver, Entity, EntityType, FinancialTransaction, MessagingVector
from .contradiction_engine import SemanticContradictionEngine, MailItem, CognitiveDepletionMetrics, ContradictionPair
from .voter_profiler import VoterFileScoringSimulator, VoterRecord, TargetingScorecard


@dataclass
class AuditReport:
    dossier: DirectMailDossier
    synthetic_report: SyntheticDetectionReport
    targeting_scorecard: TargetingScorecard
    depletion_metrics: CognitiveDepletionMetrics
    contradiction_count: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dossier": self.dossier.to_dict(),
            "synthetic_report": asdict(self.synthetic_report),
            "targeting_scorecard": asdict(self.targeting_scorecard),
            "depletion_metrics": asdict(self.depletion_metrics),
            "contradiction_count": self.contradiction_count,
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


class PoliticalAdIntelPipeline:
    def __init__(self) -> None:
        self.mail_parser = DirectMailParser()
        self.synthetic_detector = SyntheticCampaignArtifactDetector()
        self.finance_resolver = CampaignFinanceResolver()
        self.contradiction_engine = SemanticContradictionEngine()
        self.voter_simulator = VoterFileScoringSimulator()

    def run_comprehensive_audit(
        self,
        raw_ocr_text: str,
        text_segments: List[str],
        voter_record: VoterRecord,
        mail_batch: List[MailItem],
        artifact_id: str = "CO_MAILER_80234",
    ) -> AuditReport:
        dossier = self.mail_parser.ingest_mailer(raw_ocr_text)
        synthetic_report = self.synthetic_detector.analyze_ad_panel(
            artifact_id=artifact_id,
            text_segments=text_segments,
        )
        scorecard = self.voter_simulator.score_voter(voter_record)
        contradictions, metrics = self.contradiction_engine.analyze_batch(mail_batch)

        return AuditReport(
            dossier=dossier,
            synthetic_report=synthetic_report,
            targeting_scorecard=scorecard,
            depletion_metrics=metrics,
            contradiction_count=len(contradictions),
        )
