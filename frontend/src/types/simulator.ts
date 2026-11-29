export interface ColorSwatch {
  name: string;
  hex: string;
  rgb: string;
}

export interface OutfitItem {
  category: "main_garment" | "bottoms_footwear" | "jewelry_accessories";
  name: string;
  description: string;
  fabric_or_material: string;
  estimated_price: number;
  local_brand_or_store: string;
  rationale: string;
}

export interface OutfitProposal {
  agent_id: string;
  agent_name: string;
  model_used: string;
  fallback_used: boolean;
  title: string;
  main_garment: OutfitItem;
  bottoms_footwear: OutfitItem;
  jewelry_accessories: OutfitItem;
  color_palette: ColorSwatch[];
  total_estimated_cost: number;
  currency: string;
  styling_notes: string;
}

export interface SymbolicConstraintCheck {
  rule_name: string;
  status: "pass" | "warning" | "adjusted";
  detail: string;
}

export interface SymbolicValidationResult {
  cultural_region: string;
  enforced_currency: string;
  allowed_archetypes: string[];
  budget_compliant: boolean;
  checks: SymbolicConstraintCheck[];
}

export interface PriceEvidence {
  query: string;
  source_type: "live_web_search" | "market_baseline";
  snippets: string[];
  suggested_stores: string[];
  estimated_range_min: number;
  estimated_range_max: number;
  currency: string;
}

export interface AgentReasoningAudit {
  agent_id: string;
  agent_name: string;
  symbolic_validation: SymbolicValidationResult;
  price_evidence: PriceEvidence[];
  revised_total_cost: number;
  self_audit_log: string;
  adjusted_proposal: OutfitProposal;
}

export interface RubricScores {
  cultural_authenticity: number;
  silhouette_undertone: number;
  price_feasibility: number;
}

export interface PeerReviewEntry {
  reviewer_id: string;
  reviewer_name: string;
  target_id: string;
  target_name: string;
  scores: RubricScores;
  overall_score: number;
  critique_quote: string;
  strengths: string[];
  improvements: string[];
}

export interface ConsensusItem {
  category: "main_garment" | "bottoms_footwear" | "jewelry_accessories";
  name: string;
  description: string;
  fabric_or_material: string;
  estimated_price: number;
  local_brand_or_store: string;
  selected_from_agent: string;
  vote_confidence: string;
}

export interface AgentRanking {
  agent_id: string;
  agent_name: string;
  average_peer_score: number;
  total_cost: number;
  title: string;
}

export interface ConsensusLookbook {
  look_title: string;
  consensus_score: number;
  currency: string;
  budget: number;
  total_estimated_cost: number;
  budget_utilization_pct: number;
  items: ConsensusItem[];
  color_palette: ColorSwatch[];
  local_brand_suggestions: string[];
  why_this_look_works: string;
  consensus_rationale: string;
  agent_rankings: AgentRanking[];
  generated_look_image?: string | null;
  image_generation_note?: string | null;
}

export interface VisionProfile {
  source: "gemini_vision" | "text_inferred" | "vision_fallback";
  skin_undertone: string;
  silhouette_build: string;
  general_aesthetics: string;
  raw_summary: string;
}

export type AgentStageStatus =
  | "idle"
  | "generating"
  | "reasoning"
  | "peer_reviewing"
  | "completed"
  | "failed";


export interface LocationPreset {
  label: string;
  currency: string;
  default_budget: number;
  max_budget: number;
}
