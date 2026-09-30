"""
Synthetic AI Artifact, Diffusion Typography, and Token Anomaly Detector.

Standard library only: re, dataclasses, typing, math, json.
Detects generative AI artifacts, typographic degeneration, semantic prompt
hallucinations, and simulated halftone anomalies in direct-mail graphics.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Set


@dataclass
class AnomalyFinding:
    category: str
    severity: float
    description: str
    evidence: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ModalityScore:
    dimension: str
    score: float
    weight: float
    confidence: float
    findings: List[AnomalyFinding] = field(default_factory=list)


@dataclass
class SyntheticDetectionReport:
    artifact_id: str
    synthetic_probability: float
    verdict: str
    dimension_scores: Dict[str, ModalityScore] = field(default_factory=dict)
    flagged_tokens: List[str] = field(default_factory=list)
    anomalies: List[AnomalyFinding] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(asdict(self), indent=indent)


class TypographicDegenerationDetector:
    COMMON_VOWELS: Set[str] = set("aeiouyAEIOUY")
    LEXICON_SAMPLE: Set[str] = {
        "the", "be", "to", "of", "and", "a", "in", "that", "have", "i", "it",
        "for", "not", "on", "with", "he", "as", "you", "do", "at", "this", "but",
        "his", "by", "from", "they", "we", "say", "her", "she", "or", "an", "will",
        "my", "one", "all", "would", "there", "their", "what", "so", "up", "out",
        "if", "about", "who", "get", "which", "go", "me", "when", "make", "can",
        "like", "time", "no", "just", "him", "know", "take", "people", "into",
        "year", "your", "good", "some", "could", "them", "see", "other", "than",
        "then", "now", "look", "only", "come", "its", "over", "think", "also",
        "back", "after", "use", "two", "how", "our", "work", "first", "well",
        "way", "even", "new", "want", "because", "any", "these", "give", "day",
        "most", "us", "fast", "money", "free", "easy", "guaranteed", "pill", "diet",
        "peace", "happiness", "success", "transform", "life", "month", "home",
        "doctors", "health", "experts", "thousands", "happy", "users", "agree",
        "miracle", "weight", "loss", "press", "enlightenment", "days"
    }

    def evaluate(self, text_segments: List[str], ocr_confidences: Optional[List[float]] = None) -> ModalityScore:
        findings: List[AnomalyFinding] = []
        if not text_segments:
            return ModalityScore(dimension="typography", score=0.0, weight=0.30, confidence=0.1, findings=[])

        total_words = 0
        unrecognizable_count = 0
        consonant_cluster_violations = 0
        flagged_degraded_tokens = []

        for segment in text_segments:
            tokens = re.findall(r"[A-Za-z0-9\-'\u00C0-\u024F]+", segment)
            for token in tokens:
                total_words += 1
                clean_tok = token.lower()

                consonant_run = max([len(c) for c in re.split(r"[aeiouy0-9\-']+", clean_tok)] or [0])
                if len(clean_tok) > 4 and consonant_run >= 5:
                    consonant_cluster_violations += 1
                    flagged_degraded_tokens.append(token)

                if len(clean_tok) > 3 and clean_tok not in self.LEXICON_SAMPLE:
                    if not re.match(r"^\$?\d+[\,\.]?\d*$", clean_tok):
                        if self._is_pseudo_alphabetic(clean_tok):
                            unrecognizable_count += 1
                            flagged_degraded_tokens.append(token)

        unrec_ratio = (unrecognizable_count / max(1, total_words))
        cluster_ratio = (consonant_cluster_violations / max(1, total_words))

        typo_score = 0.0
        if unrec_ratio > 0.15:
            typo_score += 0.45
            findings.append(AnomalyFinding(
                category="typography",
                severity=min(1.0, unrec_ratio * 2.0),
                description="High ratio of non-lexical pseudo-glyphs detected in body/testimonial copy.",
                evidence={"unrecognizable_ratio": round(unrec_ratio, 3), "samples": flagged_degraded_tokens[:6]}
            ))

        if cluster_ratio > 0.08:
            typo_score += 0.35
            findings.append(AnomalyFinding(
                category="typography",
                severity=min(1.0, cluster_ratio * 3.0),
                description="High frequency of illegal consonant runs typical of diffusion sub-pixel melting.",
                evidence={"consonant_cluster_ratio": round(cluster_ratio, 3), "samples": flagged_degraded_tokens[:4]}
            ))

        if ocr_confidences:
            low_conf_ratio = sum(1 for c in ocr_confidences if c < 0.65) / len(ocr_confidences)
            if low_conf_ratio > 0.20:
                typo_score += 0.20
                findings.append(AnomalyFinding(
                    category="typography",
                    severity=low_conf_ratio,
                    description="Optical character recognizer confidence degradation across body segments.",
                    evidence={"low_confidence_ratio": round(low_conf_ratio, 3)}
                ))

        final_score = min(1.0, typo_score)
        confidence = 0.85 if total_words > 10 else 0.40
        return ModalityScore(dimension="typography", score=final_score, weight=0.30, confidence=confidence, findings=findings)

    def _is_pseudo_alphabetic(self, token: str) -> bool:
        illegal_bigrams = {"qk", "qj", "vj", "xj", "zx", "qx", "wq", "wv", "fz", "zzp", "llx", "jj"}
        return any(bg in token for bg in illegal_bigrams)


class SemanticContextCollisionDetector:
    ERA_VOCABULARY = {
        "1950s_vintage_print": {
            "valid": {"postage", "stamp", "rubber", "envelope", "greeting", "cards", "typewriter", "mail", "order"},
            "anachronisms": {
                "hydraulic press": ("Modern viral content trope collision with 1950s print shop ad", 0.95),
                "as seen on tv": ("1950s pulp ads rarely used 1980s direct-response infomercial syntax", 0.70),
                "transform your life": ("Modern self-help coaching phrasing post-1980", 0.60),
                "miracle diet pill": ("Modern supplement formulation terminology", 0.50),
                "easy pill": ("Contemporary supplement marketing vernacular", 0.55),
                "month from home": ("Modern internet remote work phrasing vs vintage 'spare time earnings'", 0.65)
            }
        }
    }

    DOMAIN_INCOMPATIBILITIES = [
        {
            "primary_domain": "home_based_craft_hobby",
            "incompatible_domain": "heavy_industrial_manufacturing",
            "trigger_pair": (["from home", "spare time", "make $10,000"], ["hydraulic press", "industrial forge", "press machine"]),
            "explanation": "Home-based cottage craft ad hallucinating 10-ton industrial hydraulic equipment."
        }
    ]

    def evaluate(self, full_text: str, declared_era: str = "1950s_vintage_print") -> ModalityScore:
        findings: List[AnomalyFinding] = []
        normalized_text = full_text.lower()
        score = 0.0

        if declared_era in self.ERA_VOCABULARY:
            era_spec = self.ERA_VOCABULARY[declared_era]["anachronisms"]
            for target_token, (explanation, severity) in era_spec.items():
                if target_token in normalized_text:
                    score += severity * 0.5
                    findings.append(AnomalyFinding(
                        category="semantic",
                        severity=severity,
                        description=f"Chronological or context anomaly: '{target_token}'",
                        evidence={"token": target_token, "rationale": explanation}
                    ))

        for rule in self.DOMAIN_INCOMPATIBILITIES:
            prim_match = any(t in normalized_text for t in rule["trigger_pair"][0])
            incomp_match = any(t in normalized_text for t in rule["trigger_pair"][1])
            if prim_match and incomp_match:
                score += 0.55
                findings.append(AnomalyFinding(
                    category="semantic",
                    severity=0.90,
                    description=f"Cross-domain latent space collision: {rule['primary_domain']} + {rule['incompatible_domain']}",
                    evidence={"rule": rule["explanation"]}
                ))

        final_score = min(1.0, score)
        return ModalityScore(dimension="semantic", score=final_score, weight=0.35, confidence=0.90, findings=findings)


@dataclass
class SkinPatchMetrics:
    patch_id: str
    gradient_smoothness: float
    specular_highlight_steepness: float
    color_uniformity: float
    high_freq_detail_power: float


class CutaneousPlasticityDetector:
    def evaluate(self, patches: List[SkinPatchMetrics]) -> ModalityScore:
        findings: List[AnomalyFinding] = []
        if not patches:
            return ModalityScore(dimension="cutaneous", score=0.0, weight=0.15, confidence=0.0, findings=[])

        avg_smoothness = sum(p.gradient_smoothness for p in patches) / len(patches)
        avg_specular = sum(p.specular_highlight_steepness for p in patches) / len(patches)
        avg_high_freq = sum(p.high_freq_detail_power for p in patches) / len(patches)

        score = 0.0
        if avg_smoothness > 0.75:
            score += 0.45
            findings.append(AnomalyFinding(
                category="cutaneous",
                severity=avg_smoothness,
                description="Synthetic cutaneous over-smoothing: skin gradient lacks biological follicular variation.",
                evidence={"average_smoothness": round(avg_smoothness, 3)}
            ))

        if avg_specular > 0.70:
            score += 0.35
            findings.append(AnomalyFinding(
                category="cutaneous",
                severity=avg_specular,
                description="Raytraced plastic specular sheen: highlight transitions mimic polished polymer.",
                evidence={"specular_steepness": round(avg_specular, 3)}
            ))

        if avg_high_freq < 0.25:
            score += 0.25
            findings.append(AnomalyFinding(
                category="cutaneous",
                severity=1.0 - avg_high_freq,
                description="High-frequency dermal detail deficit (missing epidermal micro-relief).",
                evidence={"high_freq_power": round(avg_high_freq, 3)}
            ))

        final_score = min(1.0, score)
        return ModalityScore(dimension="cutaneous", score=final_score, weight=0.15, confidence=0.80, findings=findings)


@dataclass
class HalftoneFrequencyMetrics:
    has_discrete_spatial_peaks: bool
    radial_spectral_energy_spread: float
    dot_gain_regularity: float
    spatial_angle_coherence: float


class HalftoneFrequencyDetector:
    def evaluate(self, metrics: HalftoneFrequencyMetrics) -> ModalityScore:
        findings: List[AnomalyFinding] = []
        score = 0.0

        if not metrics.has_discrete_spatial_peaks:
            score += 0.50
            findings.append(AnomalyFinding(
                category="halftone",
                severity=0.85,
                description="Absence of discrete screen frequency peaks: background noise is isotropic digital simulation.",
                evidence={"has_discrete_peaks": False}
            ))

        if metrics.radial_spectral_energy_spread > 0.65:
            score += 0.35
            findings.append(AnomalyFinding(
                category="halftone",
                severity=metrics.radial_spectral_energy_spread,
                description="High radial spectral dispersion consistent with post-render Gaussian/Perlin noise overlay.",
                evidence={"spectral_spread": round(metrics.radial_spectral_energy_spread, 3)}
            ))

        if metrics.spatial_angle_coherence < 0.30:
            score += 0.25
            findings.append(AnomalyFinding(
                category="halftone",
                severity=1.0 - metrics.spatial_angle_coherence,
                description="Lack of CMYK screen angle alignment (missing standard 15°, 45°, 75° rosette structure).",
                evidence={"angle_coherence": round(metrics.spatial_angle_coherence, 3)}
            ))

        final_score = min(1.0, score)
        return ModalityScore(dimension="halftone", score=final_score, weight=0.20, confidence=0.85, findings=findings)


class SyntheticCampaignArtifactDetector:
    def __init__(self):
        self.typo_detector = TypographicDegenerationDetector()
        self.semantic_detector = SemanticContextCollisionDetector()
        self.cutaneous_detector = CutaneousPlasticityDetector()
        self.halftone_detector = HalftoneFrequencyDetector()

    def analyze_ad_panel(
        self,
        artifact_id: str,
        text_segments: List[str],
        declared_era: str = "1950s_vintage_print",
        ocr_confidences: Optional[List[float]] = None,
        skin_metrics: Optional[List[SkinPatchMetrics]] = None,
        halftone_metrics: Optional[HalftoneFrequencyMetrics] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> SyntheticDetectionReport:

        full_text = " ".join(text_segments)
        m_typo = self.typo_detector.evaluate(text_segments, ocr_confidences)
        m_sem = self.semantic_detector.evaluate(full_text, declared_era)
        m_cut = self.cutaneous_detector.evaluate(skin_metrics or [])
        m_half = self.halftone_detector.evaluate(halftone_metrics or HalftoneFrequencyMetrics(
            has_discrete_spatial_peaks=True,
            radial_spectral_energy_spread=0.2,
            dot_gain_regularity=0.8,
            spatial_angle_coherence=0.9
        ))

        dimension_scores = {
            "typography": m_typo,
            "semantic": m_sem,
            "cutaneous": m_cut,
            "halftone": m_half
        }

        total_weight = sum(m.weight * m.confidence for m in dimension_scores.values())
        if total_weight > 0:
            composite_score = sum(m.score * m.weight * m.confidence for m in dimension_scores.values()) / total_weight
        else:
            composite_score = 0.0

        composite_score = round(min(1.0, max(0.0, composite_score)), 4)

        if composite_score >= 0.70:
            verdict = "DEFINITIVE_AI_SLOP"
        elif composite_score >= 0.50:
            verdict = "PROBABLE_SYNTHETIC"
        elif composite_score >= 0.30:
            verdict = "AMBIGUOUS"
        elif composite_score >= 0.15:
            verdict = "PROBABLE_HUMAN"
        else:
            verdict = "AUTHENTIC_HUMAN"

        all_anomalies: List[AnomalyFinding] = []
        flagged_tokens: List[str] = []
        for m in dimension_scores.values():
            all_anomalies.extend(m.findings)
            for f in m.findings:
                if "samples" in f.evidence:
                    flagged_tokens.extend(f.evidence["samples"])
                if "token" in f.evidence:
                    flagged_tokens.append(f.evidence["token"])

        flagged_tokens = list(dict.fromkeys(flagged_tokens))

        return SyntheticDetectionReport(
            artifact_id=artifact_id,
            synthetic_probability=composite_score,
            verdict=verdict,
            dimension_scores=dimension_scores,
            flagged_tokens=flagged_tokens,
            anomalies=all_anomalies,
            metadata=metadata or {}
        )
