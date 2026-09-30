/**
 * @file postal-indicium.test.mjs
 * Test suite for @sovereign/postal-spectre core indicia normalization engine.
 * Compatible with Node test runner (node --test) and Bun test runner (bun test).
 */

import { describe, it } from "node:test";
import assert from "node:assert/strict";

import {
  DirectMailParser,
  MailClass,
  LayoutZone,
  USPSPresortLine,
  PostalPermitIndicia,
  AddressPlate,
  CampaignDisclaimer,
  PostalSpectreDossier,
} from "../src/core/postal-indicium.mjs";

describe("USPS Presort Line Parser", () => {
  it("parses automation 5-digit presort headers correctly", () => {
    const rawLine = "0134014 T90 P1 ***********AUTO**SCH 5-DIGIT 80234";
    const presort = DirectMailParser.parsePresortLine(rawLine);

    assert.ok(presort instanceof USPSPresortLine);
    assert.equal(presort.sequenceId, "0134014");
    assert.equal(presort.trayNumber, "90");
    assert.equal(presort.packageNumber, "1");
    assert.equal(presort.rateMarking, "AUTO");
    assert.equal(presort.sortLevel, "SCH 5-DIGIT");
    assert.equal(presort.destinationZip, "80234");
    assert.equal(presort.isCarrierRoute(), false);

    const json = presort.toJSON();
    assert.equal(json.sequenceId, "0134014");
    assert.equal(json.isCarrierRoute, false);
  });

  it("detects saturation carrier-route endorsements", () => {
    const rawLine = "0944122 T14 P2 ***********PRSRT**CAR-RT CARRIER ROUTE 80234";
    const presort = DirectMailParser.parsePresortLine(rawLine);

    assert.ok(presort);
    assert.equal(presort.rateMarking, "PRSRT");
    assert.equal(presort.isCarrierRoute(), true);
  });

  it("returns null on empty or non-presort strings", () => {
    assert.equal(DirectMailParser.parsePresortLine(""), null);
    assert.equal(DirectMailParser.parsePresortLine("Just a random headline"), null);
  });
});

describe("Postal Permit Indicia Classification", () => {
  const westminsterIndiciaBlock = `
    789 Sherman Street, Suite 550
    Denver, CO 80203

    8800
    NON-PROFIT ORG
    US POSTAGE
    PAID
    AMERICANS FOR PROSPERITY
  `;

  it("extracts permit number, non-profit status, and location", () => {
    const permit = DirectMailParser.parsePermitIndicia(westminsterIndiciaBlock);

    assert.ok(permit instanceof PostalPermitIndicia);
    assert.equal(permit.permitNumber, "8800");
    assert.equal(permit.isNonProfit, true);
    assert.equal(permit.mailClass, MailClass.NON_PROFIT_ORG);
    assert.equal(permit.postOfficeCity, "Denver");
    assert.equal(permit.postOfficeState, "CO");
    assert.equal(permit.organizationName, "AMERICANS FOR PROSPERITY");
  });

  it("correctly identifies commercial marketing mail", () => {
    const commercialBlock = `
      PRSRT STD
      US POSTAGE PAID
      PERMIT NO. 4512
      DENVER, CO
    `;
    const permit = DirectMailParser.parsePermitIndicia(commercialBlock);

    assert.equal(permit.permitNumber, "4512");
    assert.equal(permit.isNonProfit, false);
    assert.equal(permit.mailClass, MailClass.MARKETING_MAIL);
    assert.equal(permit.postOfficeCity, "Denver");
    assert.equal(permit.postOfficeState, "CO");
  });
});

describe("Address Plate Extractor & Fallback Endorsement", () => {
  const addressText = `
    0134014 T90 P1 ***********AUTO**SCH 5-DIGIT 80234
    DEBORAH ORTEGA
    OR CURRENT RESIDENT
    2787 W 106TH CIR
    WESTMINSTER CO 80234-3558
  `;

  it("extracts recipient name, current resident fallback, and normalized address", () => {
    const address = DirectMailParser.parseAddressPlate(addressText);

    assert.ok(address instanceof AddressPlate);
    assert.equal(address.recipientName, "Deborah Ortega");
    assert.equal(address.endorsementLine, "OR CURRENT RESIDENT");
    assert.equal(address.streetAddress, "2787 W 106th Cir");
    assert.equal(address.city, "Westminster");
    assert.equal(address.state, "CO");
    assert.equal(address.zip5, "80234");
    assert.equal(address.zip4, "3558");
    assert.equal(address.fullZip, "80234-3558");

    const json = address.toJSON();
    assert.equal(json.fullZip, "80234-3558");
  });

  it("handles standard addresses without fallback endorsements", () => {
    const standardText = `
      JOHN DOE
      1234 MAIN ST
      DENVER CO 80202
    `;
    const address = DirectMailParser.parseAddressPlate(standardText);

    assert.ok(address);
    assert.equal(address.recipientName, "John Doe");
    assert.equal(address.endorsementLine, null);
    assert.equal(address.city, "Denver");
    assert.equal(address.state, "CO");
    assert.equal(address.zip5, "80202");
    assert.equal(address.zip4, null);
    assert.equal(address.fullZip, "80202");
  });
});

describe("Campaign Disclaimer Parser", () => {
  it("extracts issue committee sponsor and registered agent", () => {
    const text = `
      Paid for by Americans for Prosperity Colorado Issue Committee. Registered Agent: Margee Clancy.
    `;
    const disclaimer = DirectMailParser.parseDisclaimer(text);

    assert.ok(disclaimer instanceof CampaignDisclaimer);
    assert.equal(disclaimer.sponsorName, "Americans for Prosperity Colorado Issue Committee");
    assert.equal(disclaimer.registeredAgent, "Margee Clancy");
    assert.equal(disclaimer.isCandidateAuthorized, false);
    assert.equal(disclaimer.authorizationType, "INDEPENDENT_EXPENDITURE");
  });

  it("extracts candidate principal campaign committee attribution", () => {
    const text = `
      Paid for by Gabe Evans for Congress.
    `;
    const disclaimer = DirectMailParser.parseDisclaimer(text);

    assert.ok(disclaimer);
    assert.equal(disclaimer.sponsorName, "Gabe Evans for Congress");
    assert.equal(disclaimer.registeredAgent, null);
    assert.equal(disclaimer.isCandidateAuthorized, true);
    assert.equal(disclaimer.authorizationType, "AUTHORIZED_CANDIDATE");
  });
});

describe("Gutenberg Spatial Layout Normalization", () => {
  it("accurately partitions tokens into functional reading quadrants", () => {
    const tokens = [
      { text: "IF IT SEEMS TOO GOOD TO BE TRUE", x: 200, y: 150 },
      { text: "PERMIT NO 8800", x: 1550, y: 150 },
      { text: "HYDRAULIC PRESS AS SEEN ON TV", x: 900, y: 600 },
      { text: "Paid for by Americans for Prosperity", x: 250, y: 1050 },
      { text: "VOTE NO ON AMENDMENT 87", x: 1500, y: 1050 },
    ];

    const zones = DirectMailParser.normalizeLayout(tokens, 1800, 1200);

    assert.equal(zones[LayoutZone.TOP_LEFT_ANCHOR].length, 1);
    assert.equal(zones[LayoutZone.TOP_LEFT_ANCHOR][0], "IF IT SEEMS TOO GOOD TO BE TRUE");

    assert.equal(zones[LayoutZone.TOP_RIGHT_PERMIT].length, 1);
    assert.equal(zones[LayoutZone.TOP_RIGHT_PERMIT][0], "PERMIT NO 8800");

    assert.equal(zones[LayoutZone.CENTER_AFFECT].length, 1);
    assert.equal(zones[LayoutZone.CENTER_AFFECT][0], "HYDRAULIC PRESS AS SEEN ON TV");

    assert.equal(zones[LayoutZone.BOTTOM_LEFT_DISCLAIMER].length, 1);
    assert.equal(zones[LayoutZone.BOTTOM_LEFT_DISCLAIMER][0], "Paid for by Americans for Prosperity");

    assert.equal(zones[LayoutZone.BOTTOM_RIGHT_ACTION].length, 1);
    assert.equal(zones[LayoutZone.BOTTOM_RIGHT_ACTION][0], "VOTE NO ON AMENDMENT 87");
  });
});

describe("Complete Direct Mail Ingestion Pipeline", () => {
  const fullMailerText = `
    IF IT SEEMS TOO GOOD TO BE TRUE... IT PROBABLY IS.
    We've all seen promises that sounded TOO GOOD TO BE TRUE...
    MAKE MONEY FAST! HYDRAULIC PRESS
    ENLIGHTENMENT IN 7 DAYS!
    LOSE WEIGHT FAST!

    789 Sherman Street, Suite 550
    Denver, CO 80203

    8800
    NON-PROFIT ORG
    US POSTAGE
    PAID
    AMERICANS FOR PROSPERITY

    0134014 T90 P1 ***********AUTO**SCH 5-DIGIT 80234
    DEBORAH ORTEGA
    OR CURRENT RESIDENT
    2787 W 106TH CIR
    WESTMINSTER CO 80234-3558

    Amendment 87 asks you to believe:
    It only affects millionaires.
    You won't feel the impact.
    Government will spend the money wisely.

    DON'T BE FOOLED.
    Protect our state, our communities & our future.
    VOTE NO ON AMENDMENT 87

    Paid for by Americans for Prosperity Colorado Issue Committee. Registered Agent: Margee Clancy.
  `;

  it("ingests comprehensive OCR stream into a typed dossier", () => {
    const dossier = DirectMailParser.ingestMailer(fullMailerText, {
      canvasDims: [1800, 1200],
    });

    assert.ok(dossier instanceof PostalSpectreDossier);
    assert.equal(dossier.detectedOrientation, "LANDSCAPE");
    assert.equal(dossier.estimatedSubstrate, "14PT_GLOSS_COVER");

    assert.equal(dossier.presort?.sequenceId, "0134014");
    assert.equal(dossier.presort?.destinationZip, "80234");

    assert.equal(dossier.permit?.permitNumber, "8800");
    assert.equal(dossier.permit?.isNonProfit, true);

    assert.equal(dossier.address?.recipientName, "Deborah Ortega");
    assert.equal(dossier.address?.fullZip, "80234-3558");

    assert.equal(dossier.disclaimer?.registeredAgent, "Margee Clancy");
    assert.equal(dossier.disclaimer?.sponsorName, "Americans for Prosperity Colorado Issue Committee");

    const json = dossier.toJSON();
    assert.equal(json.address.city, "Westminster");
    assert.equal(json.permit.mailClass, "NON-PROFIT ORG");
  });
});
