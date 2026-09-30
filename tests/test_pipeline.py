"""
Unit and Integration Test Suite for Political Ad Intel Engine.
"""

import unittest
import json
from political_ad_intel import (
    DirectMailParser,
    SyntheticCampaignArtifactDetector,
    CampaignFinanceResolver,
    SemanticContradictionEngine,
    VoterFileScoringSimulator,
    PoliticalAdIntelPipeline,
    Entity,
    EntityType,
    FinancialTransaction,
    MessagingVector,
    MailItem,
    PolicyTopic,
    AssertionPolarity,
    AffectiveTone,
    VoterRecord,
)

class TestPoliticalAdIntelSuite(unittest.TestCase):

    def setUp(self):
        self.westminster_afp_raw = """
        IF IT SEEMS TOO GOOD TO BE TRUE... IT PROBABLY IS.
        MAKE MONEY FAST! HYDRAULIC PRESS
        789 Sherman Street, Suite 550, Denver, CO 80203
        8800 NON-PROFIT ORG US POSTAGE PAID AMERICANS FOR PROSPERITY
        0134014 T90 P1 ***********AUTO**SCH 5-DIGIT 80234
        MARIA FERNANDEZ
        OR CURRENT RESIDENT
        1234 W 100TH AVE
        WESTMINSTER CO 80234-3558
        Amendment 87 asks you to believe it only affects millionaires.
        VOTE NO ON AMENDMENT 87
        Paid for by Americans for Prosperity Colorado Issue Committee. Registered Agent: Margee Clancy.
        """

    def test_parser_and_indicium(self):
        dossier = DirectMailParser.ingest_mailer(self.westminster_afp_raw)
        self.assertIsNotNone(dossier.presort)
        self.assertEqual(dossier.presort.destination_zip, "80234")
        self.assertEqual(dossier.permit.permit_number, "8800")
        self.assertTrue(dossier.permit.is_non_profit)
        self.assertEqual(dossier.address.recipient_name, "Maria Fernandez")
        self.assertEqual(dossier.disclaimer.registered_agent, "Margee Clancy")

    def test_synthetic_detector(self):
        detector = SyntheticCampaignArtifactDetector()
        report = detector.analyze_ad_panel(
            artifact_id="AFP_AMENDMENT87_PANEL",
            text_segments=["Make money fast from home with a hydraulic press", "Doctors agree easy pill diet transform your life"]
        )
        self.assertGreaterEqual(report.synthetic_probability, 0.40)
        self.assertIn("hydraulic press", report.flagged_tokens)

    def test_campaign_finance_resolver(self):
        resolver = CampaignFinanceResolver()
        e1 = Entity("DONOR_1", "Christopher Wright", EntityType.INDIVIDUAL_DONOR, "PRIVATE")
        e2 = Entity("AFP_CO", "Americans for Prosperity Colorado Issue Committee", EntityType.STATE_ISSUE_COMMITTEE, "COLORADO_TRACER", treasurer_or_agent="Margee Clancy")
        resolver.register_entity(e1)
        resolver.register_entity(e2)
        resolver.record_transaction(FinancialTransaction("TX_1", "DONOR_1", "AFP_CO", 25000.0, "2026-08-01", "Ballot measure support"))
        resolver.attach_messaging_vector(MessagingVector("V_1", "AFP_CO", "Manny Rutinel", "ENERGY", "Anti-fracking policy hikes utility costs", ["meat", "eggs"]))
        
        paths = resolver.trace_donor_to_vectors("DONOR_1")
        self.assertEqual(len(paths), 1)
        self.assertEqual(paths[0]["contribution_amount"], 25000.0)

    def test_semantic_contradiction_engine(self):
        engine = SemanticContradictionEngine()
        batch = [
            MailItem("M1", "Evans", "Gabe Evans", PolicyTopic.GROCERY_FOOD_PRICES, "Lowers Food Prices", AssertionPolarity.REDUCES_COST_OR_PROTECTS, AffectiveTone.CIVIC_REASSURANCE, cited_authority="H.R. 1"),
            MailItem("M2", "AFP Action", "Manny Rutinel", PolicyTopic.GROCERY_FOOD_PRICES, "Rutinel Raises Food Prices", AssertionPolarity.INCREASES_COST_OR_THREATENS, AffectiveTone.PANIC_ALARM, cited_authority="HB 26-1296")
        ]
        collisions, metrics = engine.analyze_batch(batch)
        self.assertEqual(len(collisions), 1)
        self.assertEqual(metrics.contradiction_count, 1)
        self.assertTrue(collisions[0].authority_conflict)
        self.assertGreater(metrics.composite_signal_jamming_index, 0.0)

    def test_voter_simulator(self):
        simulator = VoterFileScoringSimulator()
        voter = VoterRecord("V1", "Ortega", "Maria", "1234 W 100th Ave", "80234", True, [68, 32], True, "U")
        scorecard = simulator.score_voter(voter)
        self.assertEqual(scorecard.spanish_surname_probability, 0.94)
        self.assertEqual(scorecard.primary_targeting_tier, "TIER_1_SATURATION_TARGET")

    def test_end_to_end_pipeline(self):
        pipeline = PoliticalAdIntelPipeline()
        voter = VoterRecord("V1", "Ortega", "Maria", "1234 W 100th Ave", "80234", True, [68, 32], True, "U")
        batch = [
            MailItem("M1", "Evans", "Gabe Evans", PolicyTopic.GROCERY_FOOD_PRICES, "Lowers Food Prices", AssertionPolarity.REDUCES_COST_OR_PROTECTS, AffectiveTone.CIVIC_REASSURANCE),
            MailItem("M2", "AFP Action", "Manny Rutinel", PolicyTopic.GROCERY_FOOD_PRICES, "Raises Food Prices", AssertionPolarity.INCREASES_COST_OR_THREATENS, AffectiveTone.PANIC_ALARM)
        ]
        report = pipeline.run_comprehensive_audit(
            raw_ocr_text=self.westminster_afp_raw,
            text_segments=["Make money fast from home with a hydraulic press"],
            voter_record=voter,
            mail_batch=batch,
        )
        self.assertEqual(report.dossier.address.recipient_name, "Maria Fernandez")
        self.assertEqual(report.contradiction_count, 1)
        json_str = report.to_json()
        data = json.loads(json_str)
        self.assertIn("dossier", data)
        self.assertIn("synthetic_report", data)


if __name__ == "__main__":
    unittest.main()
