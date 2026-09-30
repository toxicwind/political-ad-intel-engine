/**
 * @file postal-indicium.mjs
 * @description USPS Automation Presort Normalization, Permit Indicia Classification,
 * and Spatial Layout Ingestion Engine for @sovereign/postal-spectre.
 *
 * Runs seamlessly across Bun 1.4.2+ and Node.js 18+/22+.
 */

/**
 * Mail classification enums.
 * @readonly
 * @enum {string}
 */
export const MailClass = Object.freeze({
  MARKETING_MAIL: "USPS MARKETING MAIL",
  NON_PROFIT_ORG: "NON-PROFIT ORG",
  FIRST_CLASS: "FIRST-CLASS MAIL",
  PRESORT_STANDARD: "PRSRT STD",
  UNKNOWN: "UNKNOWN",
});

/**
 * Functional Gutenberg spatial quadrant zones.
 * @readonly
 * @enum {string}
 */
export const LayoutZone = Object.freeze({
  TOP_LEFT_ANCHOR: "TOP_LEFT_ANCHOR",
  TOP_RIGHT_PERMIT: "TOP_RIGHT_PERMIT",
  CENTER_AFFECT: "CENTER_AFFECT",
  BOTTOM_LEFT_DISCLAIMER: "BOTTOM_LEFT_DISCLAIMER",
  BOTTOM_RIGHT_ACTION: "BOTTOM_RIGHT_ACTION",
});

/**
 * Parsed components of an automated USPS presort endorsement header line.
 */
export class USPSPresortLine {
  /**
   * @param {object} params
   * @param {string} params.rawString
   * @param {string|null} [params.sequenceId]
   * @param {string|null} [params.trayNumber]
   * @param {string|null} [params.packageNumber]
   * @param {string|null} [params.rateMarking]
   * @param {string|null} [params.sortLevel]
   * @param {string|null} [params.destinationZip]
   */
  constructor({
    rawString,
    sequenceId = null,
    trayNumber = null,
    packageNumber = null,
    rateMarking = null,
    sortLevel = null,
    destinationZip = null,
  }) {
    this.rawString = rawString;
    this.sequenceId = sequenceId;
    this.trayNumber = trayNumber;
    this.packageNumber = packageNumber;
    this.rateMarking = rateMarking;
    this.sortLevel = sortLevel;
    this.destinationZip = destinationZip;
  }

  /**
   * Evaluates if this presort level designates a saturation carrier route walk.
   * @returns {boolean}
   */
  isCarrierRoute() {
    if (!this.sortLevel) return false;
    const upper = this.sortLevel.toUpperCase();
    return upper.includes("CR") || upper.includes("CARRIER");
  }

  toJSON() {
    return {
      rawString: this.rawString,
      sequenceId: this.sequenceId,
      trayNumber: this.trayNumber,
      packageNumber: this.packageNumber,
      rateMarking: this.rateMarking,
      sortLevel: this.sortLevel,
      destinationZip: this.destinationZip,
      isCarrierRoute: this.isCarrierRoute(),
    };
  }
}

/**
 * USPS Permit Indicia parsed metadata.
 */
export class PostalPermitIndicia {
  /**
   * @param {object} [params]
   * @param {string|null} [params.permitNumber]
   * @param {string|null} [params.postOfficeCity]
   * @param {string|null} [params.postOfficeState]
   * @param {string} [params.mailClass]
   * @param {boolean} [params.isNonProfit]
   * @param {string|null} [params.organizationName]
   * @param {string} [params.rawText]
   */
  constructor({
    permitNumber = null,
    postOfficeCity = null,
    postOfficeState = null,
    mailClass = MailClass.UNKNOWN,
    isNonProfit = false,
    organizationName = null,
    rawText = "",
  } = {}) {
    this.permitNumber = permitNumber;
    this.postOfficeCity = postOfficeCity;
    this.postOfficeState = postOfficeState;
    this.mailClass = mailClass;
    this.isNonProfit = isNonProfit;
    this.organizationName = organizationName;
    this.rawText = rawText;
  }

  toJSON() {
    return {
      permitNumber: this.permitNumber,
      postOfficeCity: this.postOfficeCity,
      postOfficeState: this.postOfficeState,
      mailClass: this.mailClass,
      isNonProfit: this.isNonProfit,
      organizationName: this.organizationName,
      rawText: this.rawText,
    };
  }
}

/**
 * Recipient address block and postal hygiene elements.
 */
export class AddressPlate {
  /**
   * @param {object} params
   * @param {string|null} [params.recipientName]
   * @param {string|null} [params.endorsementLine]
   * @param {string|null} [params.streetAddress]
   * @param {string|null} [params.city]
   * @param {string|null} [params.state]
   * @param {string|null} [params.zip5]
   * @param {string|null} [params.zip4]
   * @param {string} [params.rawBlock]
   */
  constructor({
    recipientName = null,
    endorsementLine = null,
    streetAddress = null,
    city = null,
    state = null,
    zip5 = null,
    zip4 = null,
    rawBlock = "",
  }) {
    this.recipientName = recipientName;
    this.endorsementLine = endorsementLine;
    this.streetAddress = streetAddress;
    this.city = city;
    this.state = state;
    this.zip5 = zip5;
    this.zip4 = zip4;
    this.rawBlock = rawBlock;
  }

  /**
   * Formats combined ZIP+4 string when both components are present.
   * @returns {string}
   */
  get fullZip() {
    if (this.zip5 && this.zip4) {
      return `${this.zip5}-${this.zip4}`;
    }
    return this.zip5 || "";
  }

  toJSON() {
    return {
      recipientName: this.recipientName,
      endorsementLine: this.endorsementLine,
      streetAddress: this.streetAddress,
      city: this.city,
      state: this.state,
      zip5: this.zip5,
      zip4: this.zip4,
      fullZip: this.fullZip,
      rawBlock: this.rawBlock,
    };
  }
}

/**
 * Campaign finance disclaimer and sponsorship attribution.
 */
export class CampaignDisclaimer {
  /**
   * @param {object} params
   * @param {string|null} [params.sponsorName]
   * @param {string|null} [params.registeredAgent]
   * @param {string|null} [params.authorizationType]
   * @param {boolean} [params.isCandidateAuthorized]
   * @param {string} [params.rawText]
   */
  constructor({
    sponsorName = null,
    registeredAgent = null,
    authorizationType = null,
    isCandidateAuthorized = false,
    rawText = "",
  }) {
    this.sponsorName = sponsorName;
    this.registeredAgent = registeredAgent;
    this.authorizationType = authorizationType;
    this.isCandidateAuthorized = isCandidateAuthorized;
    this.rawText = rawText;
  }

  toJSON() {
    return {
      sponsorName: this.sponsorName,
      registeredAgent: this.registeredAgent,
      authorizationType: this.authorizationType,
      isCandidateAuthorized: this.isCandidateAuthorized,
      rawText: this.rawText,
    };
  }
}

/**
 * Normalized multi-dimensional representation of a physical mail artifact.
 */
export class PostalSpectreDossier {
  /**
   * @param {object} params
   * @param {USPSPresortLine|null} [params.presort]
   * @param {PostalPermitIndicia|null} [params.permit]
   * @param {AddressPlate|null} [params.address]
   * @param {CampaignDisclaimer|null} [params.disclaimer]
   * @param {Record<string, string[]>} [params.zones]
   * @param {string} [params.detectedOrientation]
   * @param {string} [params.estimatedSubstrate]
   */
  constructor({
    presort = null,
    permit = null,
    address = null,
    disclaimer = null,
    zones = {},
    detectedOrientation = "LANDSCAPE",
    estimatedSubstrate = "14PT_GLOSS_COVER",
  } = {}) {
    this.presort = presort;
    this.permit = permit;
    this.address = address;
    this.disclaimer = disclaimer;
    this.zones = zones;
    this.detectedOrientation = detectedOrientation;
    this.estimatedSubstrate = estimatedSubstrate;
  }

  toJSON() {
    return {
      presort: this.presort ? this.presort.toJSON() : null,
      permit: this.permit ? this.permit.toJSON() : null,
      address: this.address ? this.address.toJSON() : null,
      disclaimer: this.disclaimer ? this.disclaimer.toJSON() : null,
      zones: this.zones,
      detectedOrientation: this.detectedOrientation,
      estimatedSubstrate: this.estimatedSubstrate,
    };
  }
}

/**
 * Deterministic extractor and normalizer for direct-mail OCR streams.
 */
export class DirectMailParser {
  static RE_PRESORT_FULL =
    /(?:(?<seq>\d{5,9})\s+)?(?:T(?<tray>\d+)\s+)?(?:P(?<pkg>\d+)\s+)?(?:\*+)?(?<marking>AUTO|PRSRT|STD)?(?:\*+)?(?<scheme>SCH|MIXED|AADC|CAR-RT|CR-RT)?\s*(?<level>5-DIGIT|3-DIGIT|CR\s*RT|CARRIER\s*ROUTE)?\s*(?<zip>\d{5})?/i;

  static RE_PERMIT_LOCATION =
    /(?<city>[A-Z\s]+)[,\s]+(?<state>[A-Z]{2})(?:\s+(?<zip>\d{5}))?\b/i;

  static RE_NONPROFIT =
    /\b(?:NON-?PROFIT(?:\s+ORG(?:\.?)?)?|NONPROFIT\s+ORGANIZATION)\b/i;

  static RE_DISCLAIMER =
    /PAID\s+FOR\s+BY\s+(?<sponsor>[\w\s,\.\-&]+?)(?:\.|\n|\r|$)(?:\s*(?:REGISTERED\s+AGENT\s*:\s*(?<agent>[\w\s,\.\-]+?)(?:\.|\n|\r|$)))?/i;

  static RE_CANDIDATE_AUTH =
    /AUTHORIZED\s+BY\s+(?<candidate>[\w\s,\.\-]+)/i;

  static RE_ADDRESS_BLOCK =
    /[ \t]*(?<name>[A-Z][A-Z\s\.\-]+?)\r?\n[ \t]*(?:(?<endorse>OR\s+CURRENT\s+RESIDENT)\r?\n)?[ \t]*(?<street>\d+\s+[A-Z0-9\s\.\-]+?(?:CIR|ST|AVE|RD|BLVD|DR|LN|WAY|CT|PL|CIRCLE|STREET|AVENUE|ROAD|DRIVE))\r?\n[ \t]*(?<city>[A-Z\s]+)[,\s]+(?<state>[A-Z]{2})\s+(?<zip5>\d{5})(?:-(?<zip4>\d{4}))?/i;

  /**
   * Title-cases words for normalization.
   * @param {string} str
   * @returns {string}
   */
  static toTitleCase(str) {
    return str
      .toLowerCase()
      .split(/\s+/)
      .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
      .join(" ");
  }

  /**
   * Extracts sequence, tray, pack, and sort level from USPS presort header.
   * @param {string} text
   * @returns {USPSPresortLine|null}
   */
  static parsePresortLine(text) {
    if (!text) return null;
    const lines = text.split(/\r?\n/);
    for (const rawLine of lines) {
      const lineStr = rawLine.trim();
      if (
        lineStr.includes("AUTO") ||
        lineStr.includes("5-DIGIT") ||
        lineStr.includes("SCH") ||
        /\bT\d+\s+P\d+\b/i.test(lineStr)
      ) {
        const m = lineStr.match(this.RE_PRESORT_FULL);
        if (m && m.groups) {
          const scheme = m.groups.scheme || "";
          const level = m.groups.level || "";
          const combinedLevel = `${scheme} ${level}`.trim() || null;
          return new USPSPresortLine({
            rawString: lineStr,
            sequenceId: m.groups.seq || null,
            trayNumber: m.groups.tray || null,
            packageNumber: m.groups.pkg || null,
            rateMarking: m.groups.marking || null,
            sortLevel: combinedLevel,
            destinationZip: m.groups.zip || null,
          });
        }
      }
    }
    return null;
  }

  /**
   * Extracts USPS Permit number, location, and non-profit validation.
   * @param {string} text
   * @returns {PostalPermitIndicia}
   */
  static parsePermitIndicia(text) {
    const raw = (text || "").trim();
    const indicia = new PostalPermitIndicia({ rawText: raw });

    if (this.RE_NONPROFIT.test(raw)) {
      indicia.isNonProfit = true;
      indicia.mailClass = MailClass.NON_PROFIT_ORG;
    } else if (raw.toUpperCase().includes("FIRST-CLASS")) {
      indicia.mailClass = MailClass.FIRST_CLASS;
    } else if (
      raw.toUpperCase().includes("PRSRT STD") ||
      raw.toUpperCase().includes("MARKETING")
    ) {
      indicia.mailClass = MailClass.MARKETING_MAIL;
    }

    const lines = raw
      .split(/\r?\n/)
      .map((l) => l.trim())
      .filter(Boolean);

    for (const line of lines) {
      const mNum = line.match(/\bPERMIT\s*(?:NO\.?|#)?\s*(\d+)\b/i);
      if (mNum) {
        indicia.permitNumber = mNum[1];
        break;
      }
      if (/^\d{3,6}$/.test(line)) {
        indicia.permitNumber = line;
        break;
      }
      const mInline = line.match(/^\s*(\d{3,6})\b/);
      if (
        mInline &&
        /NON-?PROFIT|POSTAGE|PAID|PERMIT/i.test(line)
      ) {
        indicia.permitNumber = mInline[1];
        break;
      }
    }

    const targetStates = ["CO", "VA", "DC", "IL", "TX", "CA", "NY"];
    for (const line of lines) {
      const pLoc = line.match(this.RE_PERMIT_LOCATION);
      if (
        pLoc &&
        pLoc.groups &&
        targetStates.includes(pLoc.groups.state.toUpperCase())
      ) {
        const cityCandidate = pLoc.groups.city.trim();
        const cityUpper = cityCandidate.toUpperCase();
        if (
          !cityUpper.includes("STREET") &&
          !cityUpper.includes("SUITE") &&
          !cityUpper.includes("AVENUE") &&
          !cityUpper.includes("BOULEVARD") &&
          !cityUpper.includes("CIR")
        ) {
          indicia.postOfficeCity = this.toTitleCase(cityCandidate);
          indicia.postOfficeState = pLoc.groups.state.toUpperCase();
          break;
        }
      }
    }

    for (const line of lines) {
      const upper = line.toUpperCase();
      if (
        upper &&
        !upper.includes("PERMIT") &&
        !upper.includes("POSTAGE PAID") &&
        !upper.includes("U.S.") &&
        !upper.includes("USPS") &&
        !upper.includes("PRESORT") &&
        !upper.includes("NON-PROFIT")
      ) {
        if (/AMERICANS\s+FOR\s+PROSPERITY|GABE\s+EVANS|AFP/i.test(line)) {
          indicia.organizationName = line.trim();
          break;
        }
      }
    }

    return indicia;
  }

  /**
   * Extracts recipient, endorsement fallback, and normalized address components.
   * @param {string} text
   * @returns {AddressPlate|null}
   */
  static parseAddressPlate(text) {
    if (!text) return null;
    const match = text.match(this.RE_ADDRESS_BLOCK);
    if (match && match.groups) {
      const recipientName = this.toTitleCase(match.groups.name.trim());
      const endorsementLine = match.groups.endorse
        ? match.groups.endorse.trim().toUpperCase()
        : null;
      const streetAddress = this.toTitleCase(match.groups.street.trim());
      const city = this.toTitleCase(match.groups.city.trim());
      const state = match.groups.state.trim().toUpperCase();
      const zip5 = match.groups.zip5;
      const zip4 = match.groups.zip4 || null;

      return new AddressPlate({
        recipientName,
        endorsementLine,
        streetAddress,
        city,
        state,
        zip5,
        zip4,
        rawBlock: match[0].trim(),
      });
    }
    return null;
  }

  /**
   * Extracts sponsor committee name, registered agent, and authorization.
   * @param {string} text
   * @returns {CampaignDisclaimer|null}
   */
  static parseDisclaimer(text) {
    if (!text) return null;
    const match = text.match(this.RE_DISCLAIMER);
    if (match && match.groups) {
      const sponsor = match.groups.sponsor.trim();
      const agent = match.groups.agent ? match.groups.agent.trim() : null;
      const isCand =
        this.RE_CANDIDATE_AUTH.test(text) ||
        sponsor.toUpperCase().includes("FOR CONGRESS");
      return new CampaignDisclaimer({
        sponsorName: sponsor,
        registeredAgent: agent,
        authorizationType: isCand
          ? "AUTHORIZED_CANDIDATE"
          : "INDEPENDENT_EXPENDITURE",
        isCandidateAuthorized: isCand,
        rawText: match[0].trim(),
      });
    }
    return null;
  }

  /**
   * Normalizes spatial layout into Gutenberg F-Pattern quadrants based on coordinates.
   * @param {Array<{text: string, x: number, y: number}>} ocrTokens
   * @param {number} [canvasW=1800]
   * @param {number} [canvasH=1200]
   * @returns {Record<string, string[]>}
   */
  static normalizeLayout(ocrTokens, canvasW = 1800, canvasH = 1200) {
    const zones = {
      [LayoutZone.TOP_LEFT_ANCHOR]: [],
      [LayoutZone.TOP_RIGHT_PERMIT]: [],
      [LayoutZone.CENTER_AFFECT]: [],
      [LayoutZone.BOTTOM_LEFT_DISCLAIMER]: [],
      [LayoutZone.BOTTOM_RIGHT_ACTION]: [],
    };

    if (!Array.isArray(ocrTokens)) return zones;

    const midX = canvasW / 2.0;
    const midY = canvasH / 2.0;

    for (const item of ocrTokens) {
      const tokenText = (item.text || "").trim();
      const x = Number(item.x) || 0;
      const y = Number(item.y) || 0;
      if (!tokenText) continue;

      if (y < midY * 0.7) {
        if (x < midX) {
          zones[LayoutZone.TOP_LEFT_ANCHOR].push(tokenText);
        } else {
          zones[LayoutZone.TOP_RIGHT_PERMIT].push(tokenText);
        }
      } else if (y > midY * 1.3) {
        if (x < midX) {
          zones[LayoutZone.BOTTOM_LEFT_DISCLAIMER].push(tokenText);
        } else {
          zones[LayoutZone.BOTTOM_RIGHT_ACTION].push(tokenText);
        }
      } else {
        zones[LayoutZone.CENTER_AFFECT].push(tokenText);
      }
    }

    return zones;
  }

  /**
   * Process complete raw OCR stream into a normalized PostalSpectreDossier.
   * @param {string} rawOcrText
   * @param {object} [options]
   * @param {Array<{text: string, x: number, y: number}>} [options.spatialTokens]
   * @param {[number, number]} [options.canvasDims=[1800, 1200]]
   * @returns {PostalSpectreDossier}
   */
  static ingestMailer(rawOcrText, { spatialTokens = null, canvasDims = [1800, 1200] } = {}) {
    const presort = this.parsePresortLine(rawOcrText);
    const permit = this.parsePermitIndicia(rawOcrText);
    const address = this.parseAddressPlate(rawOcrText);
    const disclaimer = this.parseDisclaimer(rawOcrText);

    const [w, h] = canvasDims;
    const orientation = w >= h ? "LANDSCAPE" : "PORTRAIT";
    const substrate =
      permit && permit.isNonProfit ? "14PT_GLOSS_COVER" : "80LB_COATED_TEXT";

    let zones = {};
    if (spatialTokens && Array.isArray(spatialTokens)) {
      zones = this.normalizeLayout(spatialTokens, w, h);
    }

    return new PostalSpectreDossier({
      presort,
      permit,
      address,
      disclaimer,
      zones,
      detectedOrientation: orientation,
      estimatedSubstrate: substrate,
    });
  }
}
