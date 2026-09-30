"""
Sovereign Political Direct-Mail Intelligence & OSINT Engine
===========================================================
Modular intelligence pipeline for:
- USPS automation presort and permit indicia normalization.
- Generative AI typography and diffusion artifact detection.
- Cross-jurisdiction campaign finance resolution (FEC / Colorado TRACER).
- Semantic contradiction and cognitive depletion modeling.
- Voter file demographic scoring and carrier-route profiling.
"""

from .ocr_normalizer import DirectMailParser, DirectMailDossier, USPSPresortLine, PostalPermitIndicia, AddressPlate
from .synthetic_detector import SyntheticCampaignArtifactDetector, SyntheticDetectionReport
from .campaign_finance import CampaignFinanceResolver, Entity, EntityType, FinancialTransaction, MessagingVector
from .contradiction_engine import SemanticContradictionEngine, MailItem, PolicyTopic, AssertionPolarity, AffectiveTone
from .voter_profiler import VoterFileScoringSimulator, VoterRecord, TargetingScorecard
from .pipeline import PoliticalAdIntelPipeline

__version__ = "1.0.0"
__all__ = [
    "DirectMailParser",
    "DirectMailDossier",
    "USPSPresortLine",
    "PostalPermitIndicia",
    "AddressPlate",
    "SyntheticCampaignArtifactDetector",
    "SyntheticDetectionReport",
    "CampaignFinanceResolver",
    "Entity",
    "EntityType",
    "FinancialTransaction",
    "MessagingVector",
    "SemanticContradictionEngine",
    "MailItem",
    "PolicyTopic",
    "AssertionPolarity",
    "AffectiveTone",
    "VoterFileScoringSimulator",
    "VoterRecord",
    "TargetingScorecard",
    "PoliticalAdIntelPipeline",
]
