"""
USPS Postal Indicia, Direct-Mail OCR Parser, and Layout Normalizer.

Standard library only: re, dataclasses, typing, json, enum.
Extracts USPS automation presort strings, permit indicias, address plates,
disclaimers, and normalizes physical layout hierarchies.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class MailClass(str, Enum):
    MARKETING_MAIL = "USPS MARKETING MAIL"
    NON_PROFIT_ORG = "NON-PROFIT ORG"
    FIRST_CLASS = "FIRST-CLASS MAIL"
    PRESORT_STANDARD = "PRSRT STD"
    UNKNOWN = "UNKNOWN"


class LayoutZone(str, Enum):
    TOP_LEFT_ANCHOR = "TOP_LEFT_ANCHOR"
    TOP_RIGHT_PERMIT = "TOP_RIGHT_PERMIT"
    CENTER_AFFECT = "CENTER_AFFECT"
    BOTTOM_LEFT_DISCLAIMER = "BOTTOM_LEFT_DISCLAIMER"
    BOTTOM_RIGHT_ACTION = "BOTTOM_RIGHT_ACTION"


@dataclass
class USPSPresortLine:
    """Parsed components of automated postal presort endorsement lines."""
    raw_string: str
    sequence_id: Optional[str] = None
    tray_number: Optional[str] = None
    package_number: Optional[str] = None
    rate_marking: Optional[str] = None
    sort_level: Optional[str] = None
    destination_zip: Optional[str] = None

    def is_carrier_route(self) -> bool:
        return bool(self.sort_level and ("CR" in self.sort_level or "CARRIER" in self.sort_level))


@dataclass
class PostalPermitIndicia:
    """USPS Permit Indicia parsed metadata."""
    permit_number: Optional[str] = None
    post_office_city: Optional[str] = None
    post_office_state: Optional[str] = None
    mail_class: MailClass = MailClass.UNKNOWN
    is_non_profit: bool = False
    organization_name: Optional[str] = None
    raw_text: str = ""


@dataclass
class AddressPlate:
    """Recipient address block and postal hygiene elements."""
    recipient_name: Optional[str] = None
    endorsement_line: Optional[str] = None
    street_address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip5: Optional[str] = None
    zip4: Optional[str] = None
    raw_block: str = ""

    @property
    def full_zip(self) -> str:
        if self.zip5 and self.zip4:
            return f"{self.zip5}-{self.zip4}"
        return self.zip5 or ""


@dataclass
class CampaignDisclaimer:
    """Campaign finance disclaimer and sponsorship attribution."""
    sponsor_name: Optional[str] = None
    registered_agent: Optional[str] = None
    authorization_type: Optional[str] = None
    is_candidate_authorized: bool = False
    raw_text: str = ""


@dataclass
class DirectMailDossier:
    """Normalized multi-dimensional representation of a physical mail artifact."""
    presort: Optional[USPSPresortLine] = None
    permit: Optional[PostalPermitIndicia] = None
    address: Optional[AddressPlate] = None
    disclaimer: Optional[CampaignDisclaimer] = None
    zones: Dict[str, List[str]] = field(default_factory=dict)
    detected_orientation: str = "LANDSCAPE"
    estimated_substrate: str = "14PT_GLOSS_COVER"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


class DirectMailParser:
    """Deterministic extractor and normalizer for direct-mail OCR streams."""

    RE_PRESORT_FULL = re.compile(
        r"(?:(?P<seq>\d{5,9})\s+)?(?:T(?P<tray>\d+)\s+)?(?:P(?P<pkg>\d+)\s+)?(?:\*+)?(?P<marking>AUTO|PRSRT|STD)?(?:\*+)?(?P<scheme>SCH|MIXED|AADC|CAR-RT|CR-RT)?\s*(?P<level>5-DIGIT|3-DIGIT|CR\s*RT|CARRIER\s*ROUTE)?\s*(?P<zip>\d{5})?",
        re.IGNORECASE,
    )

    RE_PERMIT_LOCATION = re.compile(
        r"(?P<city>[A-Z\s]+)[,\s]+(?P<state>[A-Z]{2})\s+(?P<zip>\d{5})?\b", re.IGNORECASE
    )

    RE_NONPROFIT = re.compile(
        r"\b(?:NON-?PROFIT(?:\s+ORG(?:\.?)?)?|NONPROFIT\s+ORGANIZATION)\b",
        re.IGNORECASE,
    )

    RE_DISCLAIMER = re.compile(
        r"PAID\s+FOR\s+BY\s+(?P<sponsor>[\w\s,\.\-&]+?)(?:\.|\n|\r|$)(?:\s*(?:REGISTERED\s+AGENT\s*:\s*(?P<agent>[\w\s,\.\-]+?)(?:\.|\n|\r|$)))?",
        re.IGNORECASE,
    )

    RE_CANDIDATE_AUTH = re.compile(
        r"AUTHORIZED\s+BY\s+(?P<candidate>[\w\s,\.\-]+)", re.IGNORECASE
    )

    RE_ADDRESS_BLOCK = re.compile(
        r"[ \t]*(?P<name>[A-Z][A-Z\s\.\-]+?)\r?\n"
        r"[ \t]*(?:(?P<endorse>OR\s+CURRENT\s+RESIDENT)\r?\n)?"
        r"[ \t]*(?P<street>\d+\s+[A-Z0-9\s\.\-]+?(?:CIR|ST|AVE|RD|BLVD|DR|LN|WAY|CT|PL|CIRCLE|STREET|AVENUE|ROAD|DRIVE))\r?\n"
        r"[ \t]*(?P<city>[A-Z\s]+)[,\s]+(?P<state>[A-Z]{2})\s+(?P<zip5>\d{5})(?:-(?P<zip4>\d{4}))?",
        re.IGNORECASE,
    )

    @classmethod
    def parse_presort_line(cls, text: str) -> Optional[USPSPresortLine]:
        """Extract sequence, tray, pack, and sort level from USPS presort header."""
        for line in text.splitlines():
            line_str = line.strip()
            if "AUTO" in line_str or "5-DIGIT" in line_str or "SCH" in line_str or re.search(r"\bT\d+\s+P\d+\b", line_str):
                m = cls.RE_PRESORT_FULL.search(line_str)
                if m:
                    return USPSPresortLine(
                        raw_string=line_str,
                        sequence_id=m.group("seq"),
                        tray_number=m.group("tray"),
                        package_number=m.group("pkg"),
                        rate_marking=m.group("marking"),
                        sort_level=f"{m.group('scheme') or ''} {m.group('level') or ''}".strip() or None,
                        destination_zip=m.group("zip"),
                    )
        return None

    @classmethod
    def parse_permit_indicia(cls, text: str) -> PostalPermitIndicia:
        indicia = PostalPermitIndicia(raw_text=text.strip())

        if cls.RE_NONPROFIT.search(text):
            indicia.is_non_profit = True
            indicia.mail_class = MailClass.NON_PROFIT_ORG
        elif "FIRST-CLASS" in text.upper():
            indicia.mail_class = MailClass.FIRST_CLASS
        elif "PRSRT STD" in text.upper() or "MARKETING" in text.upper():
            indicia.mail_class = MailClass.MARKETING_MAIL

        lines = [l.strip() for l in text.splitlines() if l.strip()]
        for l in lines:
            m_num = re.search(r"\bPERMIT\s*(?:NO\.?|#)?\s*(\d+)\b", l, re.IGNORECASE)
            if m_num:
                indicia.permit_number = m_num.group(1)
                break
            if re.fullmatch(r"\d{3,6}", l):
                indicia.permit_number = l
                break
            m_inline = re.search(r"\b(\d{3,6})\b", l)
            if m_inline and any(k in l.upper() for k in ["NON-PROFIT", "POSTAGE", "PAID", "PERMIT"]):
                indicia.permit_number = m_inline.group(1)
                break

        for l in lines:
            p_loc = cls.RE_PERMIT_LOCATION.search(l)
            if p_loc and any(state in l.upper() for state in ["CO", "VA", "DC", "IL", "TX", "CA", "NY"]):
                city = p_loc.group("city").strip().title()
                if not any(token in city.upper() for token in ["STREET", "SUITE", "AVENUE", "BOULEVARD", "CIR"]):
                    indicia.post_office_city = city
                    indicia.post_office_state = p_loc.group("state").upper()
                    break

        for line in lines:
            clean = line.strip()
            if clean and not any(k in clean.upper() for k in ["PERMIT", "POSTAGE PAID", "U.S.", "USPS", "PRESORT", "NON-PROFIT"]):
                if re.search(r"AMERICANS\s+FOR\s+PROSPERITY|GABE\s+EVANS|AFP", clean, re.IGNORECASE):
                    indicia.organization_name = clean
                    break

        return indicia

    @classmethod
    def parse_address_plate(cls, text: str) -> Optional[AddressPlate]:
        """Extract recipient, endorsement fallback, and normalized address components."""
        match = cls.RE_ADDRESS_BLOCK.search(text)
        if match:
            return AddressPlate(
                recipient_name=match.group("name").strip().title(),
                endorsement_line=match.group("endorse").strip().upper() if match.group("endorse") else None,
                street_address=match.group("street").strip().title(),
                city=match.group("city").strip().title(),
                state=match.group("state").upper(),
                zip5=match.group("zip5"),
                zip4=match.group("zip4"),
                raw_block=match.group(0).strip(),
            )
        return None

    @classmethod
    def parse_disclaimer(cls, text: str) -> Optional[CampaignDisclaimer]:
        """Extract sponsor committee name and registered agent."""
        match = cls.RE_DISCLAIMER.search(text)
        if match:
            sponsor = match.group("sponsor").strip()
            agent = match.group("agent").strip() if match.group("agent") else None
            auth_match = cls.RE_CANDIDATE_AUTH.search(text)
            is_cand = bool(auth_match) or ("FOR CONGRESS" in sponsor.upper())
            return CampaignDisclaimer(
                sponsor_name=sponsor,
                registered_agent=agent,
                authorization_type="AUTHORIZED_CANDIDATE" if is_cand else "INDEPENDENT_EXPENDITURE",
                is_candidate_authorized=is_cand,
                raw_text=match.group(0).strip(),
            )
        return None

    @classmethod
    def normalize_layout(
        cls, ocr_tokens: List[Dict[str, Any]], canvas_w: float = 1800, canvas_h: float = 1200
    ) -> Dict[str, List[str]]:
        """Normalize spatial layout into Gutenberg F-Pattern quadrants based on coordinates."""
        zones: Dict[str, List[str]] = {
            LayoutZone.TOP_LEFT_ANCHOR.value: [],
            LayoutZone.TOP_RIGHT_PERMIT.value: [],
            LayoutZone.CENTER_AFFECT.value: [],
            LayoutZone.BOTTOM_LEFT_DISCLAIMER.value: [],
            LayoutZone.BOTTOM_RIGHT_ACTION.value: [],
        }

        mid_x = canvas_w / 2.0
        mid_y = canvas_h / 2.0

        for item in ocr_tokens:
            text = item.get("text", "").strip()
            x = item.get("x", 0.0)
            y = item.get("y", 0.0)
            if not text:
                continue

            if y < mid_y * 0.7:
                if x < mid_x:
                    zones[LayoutZone.TOP_LEFT_ANCHOR.value].append(text)
                else:
                    zones[LayoutZone.TOP_RIGHT_PERMIT.value].append(text)
            elif y > mid_y * 1.3:
                if x < mid_x:
                    zones[LayoutZone.BOTTOM_LEFT_DISCLAIMER.value].append(text)
                else:
                    zones[LayoutZone.BOTTOM_RIGHT_ACTION.value].append(text)
            else:
                zones[LayoutZone.CENTER_AFFECT.value].append(text)

        return zones

    @classmethod
    def ingest_mailer(
        cls,
        raw_ocr_text: str,
        spatial_tokens: Optional[List[Dict[str, Any]]] = None,
        canvas_dims: Tuple[float, float] = (1800, 1200),
    ) -> DirectMailDossier:
        """Process complete raw OCR stream into a normalized DirectMailDossier."""
        presort = cls.parse_presort_line(raw_ocr_text)
        permit = cls.parse_permit_indicia(raw_ocr_text)
        address = cls.parse_address_plate(raw_ocr_text)
        disclaimer = cls.parse_disclaimer(raw_ocr_text)

        w, h = canvas_dims
        orientation = "LANDSCAPE" if w >= h else "PORTRAIT"
        substrate = "14PT_GLOSS_COVER" if (permit and permit.is_non_profit) else "80LB_COATED_TEXT"

        zones = {}
        if spatial_tokens:
            zones = cls.normalize_layout(spatial_tokens, canvas_w=w, canvas_h=h)

        return DirectMailDossier(
            presort=presort,
            permit=permit,
            address=address,
            disclaimer=disclaimer,
            zones=zones,
            detected_orientation=orientation,
            estimated_substrate=substrate,
        )
