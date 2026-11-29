"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  Bot,
  CheckCircle2,
  AlertTriangle,
  Search,
  MessageSquareQuote,
  ShieldCheck,
  Loader2,
  Cpu,
} from "lucide-react";
import type {
  AgentReasoningAudit,
  AgentStageStatus,
  OutfitProposal,
  PeerReviewEntry,
} from "@/types/simulator";

// Model IDs mirror the backend council (app/llm_clients.py) exactly, including
// each provider's own slug convention: OpenRouter/Groq use vendor-prefixed IDs,
// TokenHarbor/Google use bare IDs.
const AGENTS_META = [
  { id: "agent_1", name: "InclusionAI Stylist", short: "InclusionAI", model: "inclusionai/ling-3.2-flash (OpenRouter)" },
  { id: "agent_2", name: "DeepSeek Reasoner", short: "DeepSeek", model: "deepseek-v4.1-flash:free (TokenHarbor)" },
  { id: "agent_3", name: "Gemini Multimodal Stylist", short: "Gemini", model: "gemini-3.8-flash (Google)" },
  { id: "agent_4", name: "Groq Pragmatist", short: "Groq", model: "openai/gpt-oss-120b (Groq)" },
];

interface SimulatorArenaProps {
  agentStatuses: Record<string, AgentStageStatus>;
  agentFailures: Record<string, string>;
  proposals: Record<string, OutfitProposal>;
  audits: Record<string, AgentReasoningAudit>;
  peerReviews: PeerReviewEntry[];
  totalReviews: number;
  culturalRegion: string | null;
  activePhaseLabel: string;
}

export default function SimulatorArena({
  agentStatuses,
  agentFailures,
  proposals,
  audits,
  peerReviews,
  totalReviews,
  culturalRegion,
  activePhaseLabel,
}: SimulatorArenaProps) {
  const [selectedAgentId, setSelectedAgentId] = useState<string>("agent_1");
  const [selectedReview, setSelectedReview] = useState<PeerReviewEntry | null>(null);

  const activeProposal = proposals[selectedAgentId];
  const activeAudit = audits[selectedAgentId];

  const getStatusBadge = (status: AgentStageStatus | undefined) => {
    switch (status) {
      case "generating":
        return (
          <span className="inline-flex items-center gap-1 rounded-full bg-amber-500/15 px-2.5 py-0.5 font-mono text-[10px] text-amber-300">
            <Loader2 className="h-3 w-3 animate-spin" /> Generating
          </span>
        );
      case "reasoning":
        return (
          <span className="inline-flex items-center gap-1 rounded-full bg-sky-500/15 px-2.5 py-0.5 font-mono text-[10px] text-sky-300">
            <Loader2 className="h-3 w-3 animate-spin" /> Symbolic &amp; Price Audit
          </span>
        );
      case "peer_reviewing":
        return (
          <span className="inline-flex items-center gap-1 rounded-full bg-purple-500/15 px-2.5 py-0.5 font-mono text-[10px] text-purple-300">
            <Loader2 className="h-3 w-3 animate-spin" /> Peer Reviewing
          </span>
        );
      case "completed":
        return (
          <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/15 px-2.5 py-0.5 font-mono text-[10px] text-emerald-300">
            <CheckCircle2 className="h-3 w-3" /> Verified
          </span>
        );
      case "failed":
        return (
          <span className="inline-flex items-center gap-1 rounded-full bg-red-500/15 px-2.5 py-0.5 font-mono text-[10px] text-red-300">
            <AlertTriangle className="h-3 w-3" /> Failed
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 rounded-full bg-zinc-800 px-2.5 py-0.5 font-mono text-[10px] text-zinc-400">
            Standby
          </span>
        );
    }
  };

  const findReview = (reviewerId: string, targetId: string) =>
    peerReviews.find((r) => r.reviewer_id === reviewerId && r.target_id === targetId);

  return (
    <motion.section
      initial={{ opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45 }}
      className="glass-panel rounded-2xl p-6 md:p-8"
    >
      {/* Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3 border-b border-white/10 pb-4">
        <div>
          <span className="font-mono text-[11px] uppercase tracking-[0.25em] text-[#D4AF37]">
            Steps 02–04 · Live Multi-Agent Arena
          </span>
          <h2 className="font-serif text-2xl font-semibold tracking-wide text-white md:text-3xl">
            Council Deliberation, Symbolic Audit &amp; Peer Matrix
          </h2>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {culturalRegion && (
            <span className="rounded-full border border-[#D4AF37]/30 bg-[#D4AF37]/10 px-3 py-1 font-mono text-xs text-[#F3E5AB]">
              Symbolic Region: {culturalRegion}
            </span>
          )}
          <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 font-mono text-xs text-zinc-300">
            {activePhaseLabel}
          </span>
        </div>
      </div>

      {/* Agent Status Cards */}
      <div className="mb-6 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {AGENTS_META.map((agent) => {
          const prop = proposals[agent.id];
          const status = agentStatuses[agent.id] || "idle";
          const isSelected = selectedAgentId === agent.id;
          const failure = agentFailures[agent.id];
          return (
            <button
              key={agent.id}
              type="button"
              onClick={() => setSelectedAgentId(agent.id)}
              title={failure ? `Agent failed: ${failure}` : undefined}
              className={`glass-card flex flex-col justify-between rounded-xl p-4 text-left transition-all ${
                isSelected
                  ? "border-[#D4AF37]/70 bg-[#D4AF37]/10 shadow-lg shadow-[#D4AF37]/10"
                  : "hover:border-white/20"
              }`}
            >
              <div className="mb-2 flex items-start justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Bot className="h-4 w-4 text-[#D4AF37]" />
                  <span className="text-sm font-semibold text-white">{agent.name}</span>
                </div>
              </div>
              <div className="mb-3 flex flex-wrap items-center gap-1.5">
                {getStatusBadge(status)}
                {prop?.fallback_used && (
                  <span className="rounded bg-amber-500/10 px-1.5 py-0.5 font-mono text-[9px] text-amber-300">
                    fallback
                  </span>
                )}
              </div>
              <div className="flex items-center justify-between border-t border-white/5 pt-2 font-mono text-[10px] text-zinc-400">
                <span className="truncate">{prop?.model_used || agent.model}</span>
                {prop && (
                  <span className="font-semibold text-[#F3E5AB]">
                    {prop.total_estimated_cost.toLocaleString()} {prop.currency}
                  </span>
                )}
              </div>
            </button>
          );
        })}
      </div>

      {/* Main Split: Selected Agent Proposal/Reasoning + All-to-All Peer Matrix */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Left 7 cols: Agent Proposal, Symbolic Checks & Price Grounding */}
        <div className="glass-card rounded-xl p-5 lg:col-span-7">
          <div className="mb-4 flex items-center justify-between border-b border-white/10 pb-3">
            <div>
              <span className="font-mono text-[10px] uppercase tracking-wider text-[#D4AF37]">
                Agent Inspector
              </span>
              <h3 className="font-serif text-xl font-semibold text-white">
                {activeProposal?.title ||
                  AGENTS_META.find((a) => a.id === selectedAgentId)?.name}
              </h3>
            </div>
            {activeAudit && (
              <span className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 font-mono text-xs text-emerald-300">
                Audited: {activeAudit.revised_total_cost.toLocaleString()}{" "}
                {activeAudit.adjusted_proposal.currency}
              </span>
            )}
          </div>

          {!activeProposal ? (
            <div className="flex h-52 flex-col items-center justify-center text-center text-sm text-zinc-500">
              <Cpu className="mb-2 h-6 w-6 text-zinc-600" />
              <p>
                {agentStatuses[selectedAgentId] === "failed"
                  ? "This agent failed before producing a proposal. Hover its card for the error."
                  : "Waiting for this agent's initial couture proposal..."}
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {/* 3 Items */}
              <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-3">
                {[
                  { label: "Main Garment", item: (activeAudit?.adjusted_proposal || activeProposal).main_garment },
                  { label: "Bottoms & Footwear", item: (activeAudit?.adjusted_proposal || activeProposal).bottoms_footwear },
                  { label: "Jewelry & Accents", item: (activeAudit?.adjusted_proposal || activeProposal).jewelry_accessories },
                ].map(({ label, item }) => (
                  <div
                    key={label}
                    className="rounded-lg border border-white/10 bg-black/40 p-3 text-xs"
                  >
                    <div className="font-mono text-[10px] uppercase text-[#D4AF37]">{label}</div>
                    <div className="mt-1 font-semibold text-white">{item.name}</div>
                    <div className="mt-1 text-[11px] text-zinc-400 line-clamp-2">
                      {item.description}
                    </div>
                    <div className="mt-2 flex items-center justify-between border-t border-white/5 pt-1.5 font-mono text-[11px]">
                      <span className="truncate text-zinc-400">{item.local_brand_or_store}</span>
                      <span className="font-semibold text-[#F3E5AB]">
                        {item.estimated_price.toLocaleString()}
                      </span>
                    </div>
                  </div>
                ))}
              </div>

              {/* Symbolic Validation & Local Price Evidence */}
              {activeAudit && (
                <div className="space-y-3 border-t border-white/10 pt-3">
                  <div>
                    <div className="mb-1.5 flex items-center gap-1.5 font-mono text-[11px] uppercase tracking-wider text-zinc-300">
                      <ShieldCheck className="h-3.5 w-3.5 text-[#D4AF37]" />
                      <span>Symbolic Hard Constraints</span>
                    </div>
                    <div className="grid grid-cols-1 gap-1.5 sm:grid-cols-2">
                      {activeAudit.symbolic_validation.checks.map((chk, idx) => (
                        <div
                          key={idx}
                          className="flex items-start gap-2 rounded-lg bg-black/40 px-2.5 py-2 text-[11px]"
                        >
                          {chk.status === "pass" ? (
                            <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-400" />
                          ) : (
                            <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-400" />
                          )}
                          <div>
                            <span className="font-medium text-zinc-200">{chk.rule_name}: </span>
                            <span className="text-zinc-400">{chk.detail}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div>
                    <div className="mb-1.5 flex items-center gap-1.5 font-mono text-[11px] uppercase tracking-wider text-zinc-300">
                      <Search className="h-3.5 w-3.5 text-[#D4AF37]" />
                      <span>Real-Time Local Pricing Grounding</span>
                    </div>
                    <div className="space-y-1.5">
                      {activeAudit.price_evidence.map((ev, i) => (
                        <div
                          key={i}
                          className="rounded-lg border border-white/5 bg-black/35 px-3 py-2 font-mono text-[11px]"
                        >
                          <div className="flex flex-wrap items-center justify-between gap-2 text-zinc-300">
                            <span className="truncate text-[#F3E5AB]">{ev.query}</span>
                            <span className="text-emerald-300">
                              {ev.estimated_range_min.toLocaleString()}–
                              {ev.estimated_range_max.toLocaleString()} {ev.currency}
                            </span>
                          </div>
                          <div className="mt-1 text-[10px] text-zinc-500">
                            Stores: {ev.suggested_stores.join(", ")} ({ev.source_type})
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="rounded-lg border border-[#D4AF37]/20 bg-[#D4AF37]/5 p-3 text-xs text-zinc-200">
                    <span className="font-mono text-[10px] uppercase tracking-wider text-[#D4AF37]">
                      Self-Audit Log:{" "}
                    </span>
                    {activeAudit.self_audit_log}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Right 5 cols: All-to-All Peer Review Matrix */}
        <div className="glass-card flex flex-col justify-between rounded-xl p-5 lg:col-span-5">
          <div>
            <div className="mb-3 border-b border-white/10 pb-3">
              <span className="font-mono text-[10px] uppercase tracking-wider text-[#D4AF37]">
                Full-Mesh Consensus ({peerReviews.length}/{totalReviews} Reviews)
              </span>
              <h3 className="font-serif text-xl font-semibold text-white">
                All-to-All Peer Review Matrix
              </h3>
              <p className="mt-0.5 text-xs text-zinc-400">
                Row critiques Column. Click any score cell to inspect the debate.
              </p>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-center font-mono text-xs">
                <thead>
                  <tr>
                    <th className="p-1.5 text-left text-[10px] text-zinc-500">Reviewer \ Target</th>
                    {AGENTS_META.map((a) => (
                      <th key={a.id} className="p-1.5 text-[10px] text-zinc-300">
                        {a.short}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {AGENTS_META.map((reviewer) => {
                    const reviewerFailed = agentStatuses[reviewer.id] === "failed";
                    return (
                      <tr key={reviewer.id} className="border-t border-white/5">
                        <td className="p-1.5 text-left text-[11px] font-medium text-zinc-300">
                          {reviewer.short}
                        </td>
                        {AGENTS_META.map((target) => {
                          const targetFailed = agentStatuses[target.id] === "failed";
                          if (reviewer.id === target.id) {
                            return (
                              <td key={target.id} className="p-1.5">
                                <span className="inline-block w-full rounded bg-zinc-900/80 py-2 text-[10px] text-zinc-600">
                                  —
                                </span>
                              </td>
                            );
                          }
                          if (reviewerFailed || targetFailed) {
                            return (
                              <td key={target.id} className="p-1.5">
                                <span
                                  className="inline-block w-full rounded bg-red-950/40 py-2 text-[10px] text-red-400/70"
                                  title={reviewerFailed ? `${reviewer.short} failed` : `${target.short} failed`}
                                >
                                  ×
                                </span>
                              </td>
                            );
                          }
                          const rev = findReview(reviewer.id, target.id);
                          const isChosen =
                            selectedReview?.reviewer_id === reviewer.id &&
                            selectedReview?.target_id === target.id;
                          return (
                            <td key={target.id} className="p-1.5">
                              <button
                                type="button"
                                disabled={!rev}
                                onClick={() => rev && setSelectedReview(rev)}
                                className={`w-full rounded-lg py-2 font-semibold transition ${
                                  !rev
                                    ? "bg-white/5 text-zinc-600"
                                    : isChosen
                                    ? "border border-[#D4AF37] bg-[#D4AF37]/25 text-[#F3E5AB]"
                                    : rev.overall_score >= 8.5
                                    ? "bg-emerald-500/15 text-emerald-300 hover:bg-emerald-500/25"
                                    : "bg-amber-500/15 text-amber-300 hover:bg-amber-500/25"
                                }`}
                              >
                                {rev ? rev.overall_score.toFixed(1) : "…"}
                              </button>
                            </td>
                          );
                        })}
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>

          {/* Debate Quote Inspector */}
          <div className="mt-4 rounded-xl border border-white/10 bg-black/50 p-4">
            {selectedReview ? (
              <div className="space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <span className="flex items-center gap-1.5 font-mono text-[11px] text-[#D4AF37]">
                    <MessageSquareQuote className="h-3.5 w-3.5" />
                    {selectedReview.reviewer_name} → {selectedReview.target_name}
                  </span>
                  <span className="font-mono font-bold text-white">
                    {selectedReview.overall_score}/10
                  </span>
                </div>
                <p className="italic text-zinc-200">&ldquo;{selectedReview.critique_quote}&rdquo;</p>
                <div className="grid grid-cols-3 gap-2 pt-1 font-mono text-[10px] text-zinc-400">
                  <div className="rounded bg-white/5 p-1.5 text-center">
                    Culture: <strong className="text-white">{selectedReview.scores.cultural_authenticity}</strong>
                  </div>
                  <div className="rounded bg-white/5 p-1.5 text-center">
                    Flattery: <strong className="text-white">{selectedReview.scores.silhouette_undertone}</strong>
                  </div>
                  <div className="rounded bg-white/5 p-1.5 text-center">
                    Price: <strong className="text-white">{selectedReview.scores.price_feasibility}</strong>
                  </div>
                </div>
              </div>
            ) : (
              <p className="text-center text-xs text-zinc-500">
                {peerReviews.length > 0
                  ? "Click any score in the 4×4 matrix above to read the cross-examination."
                  : "Peer review cross-examination will populate here after symbolic reasoning."}
              </p>
            )}
          </div>
        </div>
      </div>
    </motion.section>
  );
}
