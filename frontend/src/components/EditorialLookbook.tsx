"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  Award,
  Check,
  Copy,
  Crown,
  Download,
  Image as ImageIcon,
  Palette,
  ShoppingBag,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import type { ConsensusLookbook } from "@/types/simulator";

interface EditorialLookbookProps {
  lookbook: ConsensusLookbook;
}

export default function EditorialLookbook({ lookbook }: EditorialLookbookProps) {
  const [copiedHex, setCopiedHex] = useState<string | null>(null);

  const copySwatch = (hex: string) => {
    navigator.clipboard?.writeText(hex);
    setCopiedHex(hex);
    setTimeout(() => setCopiedHex(null), 1500);
  };

  const remaining = Math.max(0, lookbook.budget - lookbook.total_estimated_cost);
  const clampedPct = Math.min(100, Math.max(0, lookbook.budget_utilization_pct));

  const categoryLabel = (cat: string) => {
    if (cat === "main_garment") return "Signature Garment";
    if (cat === "bottoms_footwear") return "Bottoms & Footwear";
    return "Jewelry & Accessories";
  };

  return (
    <motion.section
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="glass-panel relative overflow-hidden rounded-2xl p-6 md:p-10"
    >
      {/* Subtle gold ambient accent */}
      <div className="pointer-events-none absolute -right-24 -top-24 h-64 w-64 rounded-full bg-[#D4AF37]/10 blur-3xl" />

      {/* Header */}
      <div className="mb-8 flex flex-wrap items-start justify-between gap-4 border-b border-[#D4AF37]/20 pb-6">
        <div>
          <div className="mb-1.5 flex items-center gap-2 font-mono text-[11px] uppercase tracking-[0.25em] text-[#D4AF37]">
            <Crown className="h-4 w-4" />
            <span>Step 05 · Master Consensus Lookbook</span>
          </div>
          <h2 className="gold-gradient-text font-serif text-3xl font-bold tracking-wide md:text-4xl">
            {lookbook.look_title}
          </h2>
        </div>

        <div className="flex items-center gap-3">
          <div className="rounded-xl border border-[#D4AF37]/40 bg-[#D4AF37]/10 px-4 py-2 text-center">
            <div className="font-mono text-[10px] uppercase tracking-wider text-[#F3E5AB]">
              Council Consensus
            </div>
            <div className="font-serif text-2xl font-bold text-white">
              {lookbook.consensus_score.toFixed(1)}
              <span className="text-sm font-normal text-zinc-400"> / 10</span>
            </div>
          </div>
        </div>
      </div>

      {/* Generated Styled Look Preview */}
      {lookbook.generated_look_image && (
        <div className="mb-8 grid grid-cols-1 gap-6 rounded-2xl border border-[#D4AF37]/30 bg-black/50 p-5 md:grid-cols-12">
          <div className="relative overflow-hidden rounded-xl border border-white/10 md:col-span-5">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={lookbook.generated_look_image}
              alt={lookbook.look_title}
              className="h-96 w-full object-cover"
            />
            <a
              href={lookbook.generated_look_image}
              download="master-signature-look.jpg"
              className="absolute bottom-3 right-3 inline-flex items-center gap-1.5 rounded-full border border-[#D4AF37]/40 bg-black/80 px-3 py-1.5 font-mono text-[11px] text-[#F3E5AB] backdrop-blur-md transition hover:bg-[#D4AF37] hover:text-zinc-950"
            >
              <Download className="h-3.5 w-3.5" /> Save Look
            </a>
          </div>
          <div className="flex flex-col justify-center space-y-3 md:col-span-7">
            <div className="inline-flex w-fit items-center gap-2 rounded-full border border-[#D4AF37]/30 bg-[#D4AF37]/10 px-3 py-1 font-mono text-[10px] uppercase tracking-wider text-[#F3E5AB]">
              <ImageIcon className="h-3.5 w-3.5 text-[#D4AF37]" />
              <span>{lookbook.image_generation_note || "AI Styled Look Preview"}</span>
            </div>
            <h3 className="font-serif text-2xl font-semibold text-white">
              Visualized Master Silhouette
            </h3>
            <p className="text-sm leading-relaxed text-zinc-300">
              {lookbook.why_this_look_works}
            </p>
          </div>
        </div>
      )}

      {/* Itemized Garment Cards */}
      <div className="mb-8 grid grid-cols-1 gap-4 md:grid-cols-3">
        {lookbook.items.map((item) => (
          <div
            key={item.category}
            className="glass-card flex flex-col justify-between rounded-xl p-5 transition hover:border-[#D4AF37]/40"
          >
            <div>
              <div className="mb-2 flex items-center justify-between gap-2">
                <span className="font-mono text-[10px] uppercase tracking-widest text-[#D4AF37]">
                  {categoryLabel(item.category)}
                </span>
                <span className="rounded-full bg-emerald-500/15 px-2 py-0.5 font-mono text-[10px] text-emerald-300">
                  {item.selected_from_agent}
                </span>
              </div>
              <h3 className="font-serif text-xl font-semibold text-white">{item.name}</h3>
              <p className="mt-2 text-xs leading-relaxed text-zinc-300">{item.description}</p>
              <p className="mt-2 font-mono text-[11px] text-zinc-400">
                Material: <span className="text-zinc-200">{item.fabric_or_material}</span>
              </p>
            </div>

            <div className="mt-4 border-t border-white/10 pt-3">
              <div className="flex items-center justify-between">
                <span className="flex items-center gap-1.5 text-xs text-zinc-300">
                  <ShoppingBag className="h-3.5 w-3.5 text-[#D4AF37]" />
                  {item.local_brand_or_store}
                </span>
                <span className="font-mono text-sm font-bold text-[#F3E5AB]">
                  {item.estimated_price.toLocaleString()} {lookbook.currency}
                </span>
              </div>
              <div className="mt-1 font-mono text-[10px] text-zinc-500">{item.vote_confidence}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Middle Row: Color Swatches + Budget Breakdown */}
      <div className="mb-8 grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Color Swatch Palette */}
        <div className="glass-card rounded-xl p-5 lg:col-span-5">
          <div className="mb-3 flex items-center gap-2 font-mono text-xs uppercase tracking-wider text-[#D4AF37]">
            <Palette className="h-4 w-4" />
            <span>Curated Color Swatches</span>
          </div>
          <div className="space-y-2.5">
            {lookbook.color_palette.map((swatch, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => copySwatch(swatch.hex)}
                className="flex w-full items-center justify-between rounded-lg border border-white/10 bg-black/40 p-2.5 text-left transition hover:border-[#D4AF37]/40"
              >
                <div className="flex items-center gap-3">
                  <span
                    className="h-8 w-8 rounded-lg border border-white/20 shadow-inner"
                    style={{ backgroundColor: swatch.hex }}
                  />
                  <div>
                    <div className="text-xs font-semibold text-white">{swatch.name}</div>
                    <div className="font-mono text-[10px] text-zinc-400">
                      {swatch.hex} · RGB({swatch.rgb})
                    </div>
                  </div>
                </div>
                <span className="text-zinc-400">
                  {copiedHex === swatch.hex ? (
                    <Check className="h-3.5 w-3.5 text-emerald-400" />
                  ) : (
                    <Copy className="h-3.5 w-3.5" />
                  )}
                </span>
              </button>
            ))}
          </div>
        </div>

        {/* Budget vs Actual Local Cost Bar */}
        <div className="glass-card flex flex-col justify-between rounded-xl p-5 lg:col-span-7">
          <div>
            <div className="mb-3 flex items-center justify-between">
              <span className="flex items-center gap-2 font-mono text-xs uppercase tracking-wider text-[#D4AF37]">
                <TrendingUp className="h-4 w-4" />
                <span>Budget vs. Verified Local Cost</span>
              </span>
              <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 font-mono text-xs text-emerald-300">
                {clampedPct}% Utilized
              </span>
            </div>

            <div className="mb-2 flex items-baseline justify-between">
              <div>
                <span className="font-serif text-3xl font-bold text-white">
                  {lookbook.total_estimated_cost.toLocaleString()} {lookbook.currency}
                </span>
                <span className="ml-2 text-xs text-zinc-400">
                  of {lookbook.budget.toLocaleString()} {lookbook.currency} budget
                </span>
              </div>
              <span className="font-mono text-xs text-emerald-300">
                Buffer: {remaining.toLocaleString()} {lookbook.currency}
              </span>
            </div>

            {/* Progress Bar */}
            <div className="my-4 h-3.5 w-full overflow-hidden rounded-full bg-zinc-900 p-0.5 ring-1 ring-white/10">
              <div
                className="h-full rounded-full bg-gradient-to-r from-[#AA8220] via-[#D4AF37] to-[#F3E5AB] transition-all duration-700"
                style={{ width: `${clampedPct}%` }}
              />
            </div>

            {/* Local Brands */}
            <div className="mt-4">
              <div className="mb-2 font-mono text-[10px] uppercase tracking-wider text-zinc-400">
                Recommended Local Stores &amp; Ateliers
              </div>
              <div className="flex flex-wrap gap-2">
                {lookbook.local_brand_suggestions.map((brand) => (
                  <span
                    key={brand}
                    className="rounded-lg border border-[#D4AF37]/30 bg-[#D4AF37]/10 px-3 py-1 text-xs font-medium text-[#F3E5AB]"
                  >
                    {brand}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {/* Agent Rankings Mini Leaderboard */}
          <div className="mt-5 border-t border-white/10 pt-3">
            <div className="mb-2 flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-wider text-zinc-400">
              <Award className="h-3.5 w-3.5 text-[#D4AF37]" />
              <span>Final Council Standings</span>
            </div>
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
              {lookbook.agent_rankings.map((rank, i) => (
                <div
                  key={rank.agent_id}
                  className="rounded-lg border border-white/5 bg-black/40 px-2.5 py-2 font-mono text-[10px]"
                >
                  <div className="text-zinc-400">#{i + 1} {rank.agent_name.split(" ")[0]}</div>
                  <div className="mt-0.5 text-xs font-bold text-[#F3E5AB]">
                    {rank.average_peer_score}/10
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Editorial Summary */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <div className="rounded-xl border border-[#D4AF37]/25 bg-[#D4AF37]/5 p-5">
          <div className="mb-2 flex items-center gap-2 font-mono text-xs uppercase tracking-wider text-[#D4AF37]">
            <Sparkles className="h-4 w-4" />
            <span>Why This Look Works For You</span>
          </div>
          <p className="text-sm leading-relaxed text-zinc-200">{lookbook.why_this_look_works}</p>
        </div>

        <div className="rounded-xl border border-white/10 bg-black/40 p-5">
          <div className="mb-2 font-mono text-xs uppercase tracking-wider text-zinc-400">
            Multi-Agent Consensus Rationale
          </div>
          <p className="text-sm leading-relaxed text-zinc-300">{lookbook.consensus_rationale}</p>
        </div>
      </div>
    </motion.section>
  );
}
