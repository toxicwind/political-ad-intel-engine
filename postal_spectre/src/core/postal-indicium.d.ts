export declare const MailClass: {
  readonly MARKETING_MAIL: "USPS MARKETING MAIL";
  readonly NON_PROFIT_ORG: "NON-PROFIT ORG";
  readonly FIRST_CLASS: "FIRST-CLASS MAIL";
  readonly PRESORT_STANDARD: "PRSRT STD";
  readonly UNKNOWN: "UNKNOWN";
};

export type MailClassType = (typeof MailClass)[keyof typeof MailClass];

export declare const LayoutZone: {
  readonly TOP_LEFT_ANCHOR: "TOP_LEFT_ANCHOR";
  readonly TOP_RIGHT_PERMIT: "TOP_RIGHT_PERMIT";
  readonly CENTER_AFFECT: "CENTER_AFFECT";
  readonly BOTTOM_LEFT_DISCLAIMER: "BOTTOM_LEFT_DISCLAIMER";
  readonly BOTTOM_RIGHT_ACTION: "BOTTOM_RIGHT_ACTION";
};

export type LayoutZoneType = (typeof LayoutZone)[keyof typeof LayoutZone];

export declare class USPSPresortLine {
  rawString: string;
  sequenceId: string | null;
  trayNumber: string | null;
  packageNumber: string | null;
  rateMarking: string | null;
  sortLevel: string | null;
  destinationZip: string | null;

  constructor(params: {
    rawString: string;
    sequenceId?: string | null;
    trayNumber?: string | null;
    packageNumber?: string | null;
    rateMarking?: string | null;
    sortLevel?: string | null;
    destinationZip?: string | null;
  });

  isCarrierRoute(): boolean;
  toJSON(): Record<string, unknown>;
}

export declare class PostalPermitIndicia {
  permitNumber: string | null;
  postOfficeCity: string | null;
  postOfficeState: string | null;
  mailClass: string;
  isNonProfit: boolean;
  organizationName: string | null;
  rawText: string;

  constructor(params?: {
    permitNumber?: string | null;
    postOfficeCity?: string | null;
    postOfficeState?: string | null;
    mailClass?: string;
    isNonProfit?: boolean;
    organizationName?: string | null;
    rawText?: string;
  });

  toJSON(): Record<string, unknown>;
}

export declare class AddressPlate {
  recipientName: string | null;
  endorsementLine: string | null;
  streetAddress: string | null;
  city: string | null;
  state: string | null;
  zip5: string | null;
  zip4: string | null;
  rawBlock: string;

  constructor(params: {
    recipientName?: string | null;
    endorsementLine?: string | null;
    streetAddress?: string | null;
    city?: string | null;
    state?: string | null;
    zip5?: string | null;
    zip4?: string | null;
    rawBlock?: string;
  });

  get fullZip(): string;
  toJSON(): Record<string, unknown>;
}

export declare class CampaignDisclaimer {
  sponsorName: string | null;
  registeredAgent: string | null;
  authorizationType: string | null;
  isCandidateAuthorized: boolean;
  rawText: string;

  constructor(params: {
    sponsorName?: string | null;
    registeredAgent?: string | null;
    authorizationType?: string | null;
    isCandidateAuthorized?: boolean;
    rawText?: string;
  });

  toJSON(): Record<string, unknown>;
}

export declare class PostalSpectreDossier {
  presort: USPSPresortLine | null;
  permit: PostalPermitIndicia | null;
  address: AddressPlate | null;
  disclaimer: CampaignDisclaimer | null;
  zones: Record<string, string[]>;
  detectedOrientation: string;
  estimatedSubstrate: string;

  constructor(params?: {
    presort?: USPSPresortLine | null;
    permit?: PostalPermitIndicia | null;
    address?: AddressPlate | null;
    disclaimer?: CampaignDisclaimer | null;
    zones?: Record<string, string[]>;
    detectedOrientation?: string;
    estimatedSubstrate?: string;
  });

  toJSON(): Record<string, unknown>;
}

export declare class DirectMailParser {
  static parsePresortLine(text: string): USPSPresortLine | null;
  static parsePermitIndicia(text: string): PostalPermitIndicia;
  static parseAddressPlate(text: string): AddressPlate | null;
  static parseDisclaimer(text: string): CampaignDisclaimer | null;
  static normalizeLayout(
    ocrTokens: Array<{ text: string; x: number; y: number }>,
    canvasW?: number,
    canvasH?: number
  ): Record<string, string[]>;
  static ingestMailer(
    rawOcrText: string,
    options?: {
      spatialTokens?: Array<{ text: string; x: number; y: number }> | null;
      canvasDims?: [number, number];
    }
  ): PostalSpectreDossier;
}
