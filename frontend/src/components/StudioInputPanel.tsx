"use client";

import React, { useRef, useState } from "react";
import { motion } from "framer-motion";
import {
  Sparkles,
  UploadCloud,
  X,
  MapPin,
  Calendar,
  Wallet,
  Eye,
  Wand2,
} from "lucide-react";
import type { LocationPreset, VisionProfile } from "@/types/simulator";

interface StudioInputPanelProps {
  locationPresets: LocationPreset[];
  events: string[];
  currencies: string[];
  location: string;
  setLocation: (v: string) => void;
  currency: string;
  setCurrency: (v: string) => void;
  budget: number;
  setBudget: (v: number) => void;
  maxBudget: number;
  setMaxBudget: (v: number) => void;
  eventType: string;
  setEventType: (v: string) => void;
  prompt: string;
  setPrompt: (v: string) => void;
  imagePreview: string | null;
  onImageSelected: (base64: string | null, mime: string, preview: string | null) => void;
  visionProfile: VisionProfile | null;
  isRunning: boolean;
  onLaunch: () => void;
}

const QUICK_PROMPTS = [
  "South Asian Mehndi guest, modern jewel-toned formal",
  "Grand Baraat reception, regal ivory & antique gold",
  "Black Tie Gala, sharp architectural tailoring",
  "Dubai evening Majlis, effortless desert-luxe drape",
];

// Uploaded photos are downscaled before they leave the browser: keeps the JSON
// body (and the vision request) well inside provider limits.
const MAX_IMAGE_EDGE = 1024;
const IMAGE_QUALITY = 0.82;

export default function StudioInputPanel({
  locationPresets,
  events,
  currencies,
  location,
  setLocation,
  currency,
  setCurrency,
  budget,
  setBudget,
  maxBudget,
  setMaxBudget,
  eventType,
  setEventType,
  prompt,
  setPrompt,
  imagePreview,
  onImageSelected,
  visionProfile,
  isRunning,
  onLaunch,
}: StudioInputPanelProps) {
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const locationInputRef = useRef<HTMLInputElement | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [customLocation, setCustomLocation] = useState(false);

  const isPresetLocation = locationPresets.some((p) => p.label === location);
  const locationSelectValue = customLocation || !isPresetLocation ? "custom" : location;

  const handleFile = (file: File) => {
    if (!file.type.startsWith("image/")) return;
    const reader = new FileReader();
    reader.onload = () => {
      const source = reader.result as string;
      const img = new Image();
      img.onload = () => {
        try {
          const scale = Math.min(1, MAX_IMAGE_EDGE / Math.max(img.width, img.height));
          const width = Math.max(1, Math.round(img.width * scale));
          const height = Math.max(1, Math.round(img.height * scale));
          const canvas = document.createElement("canvas");
          canvas.width = width;
          canvas.height = height;
          const ctx = canvas.getContext("2d");
          if (!ctx) {
            onImageSelected(source, file.type, source);
            return;
          }
          ctx.drawImage(img, 0, 0, width, height);
          const dataUrl = canvas.toDataURL("image/jpeg", IMAGE_QUALITY);
          onImageSelected(dataUrl, "image/jpeg", dataUrl);
        } catch {
          // Canvas unavailable (e.g. tainted image) — fall back to the raw file.
          onImageSelected(source, file.type, source);
        }
      };
      img.onerror = () => onImageSelected(source, file.type, source);
      img.src = source;
    };
    reader.readAsDataURL(file);
  };

  const handleLocationPresetChange = (label: string) => {
    setLocation(label);
    const preset = locationPresets.find((p) => p.label === label);
    if (preset) {
      setCurrency(preset.currency);
      setBudget(preset.default_budget);
      setMaxBudget(preset.max_budget);
    }
  };

  const clampBudget = (value: number) =>
    Math.min(maxBudget, Math.max(10, Number.isFinite(value) ? value : 0));

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45 }}
      className="glass-panel rounded-2xl p-6 md:p-8"
    >
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3 border-b border-white/10 pb-4">
        <div>
          <span className="font-mono text-[11px] uppercase tracking-[0.25em] text-[#D4AF37]">
            Step 01 · Atelier Intake
          </span>
          <h2 className="font-serif text-2xl font-semibold tracking-wide text-white md:text-3xl">
            Studio Input &amp; Cultural Parameters
          </h2>
        </div>
        <div className="flex items-center gap-2 rounded-full border border-[#D4AF37]/30 bg-[#D4AF37]/10 px-3 py-1 text-xs text-[#F3E5AB]">
          <Sparkles className="h-3.5 w-3.5 text-[#D4AF37]" />
          <span>Vision + Symbolic Grounding</span>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Left: Image Dropzone + Vision Profile */}
        <div className="flex flex-col gap-4 lg:col-span-5">
          <label className="text-xs font-medium uppercase tracking-wider text-zinc-400">
            Client Portrait / Silhouette Reference (Optional)
          </label>
          <div
            onDragOver={(e) => {
              e.preventDefault();
              setDragActive(true);
            }}
            onDragLeave={() => setDragActive(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDragActive(false);
              if (e.dataTransfer.files?.[0]) handleFile(e.dataTransfer.files[0]);
            }}
            onClick={() => fileInputRef.current?.click()}
            className={`group relative flex min-h-[220px] cursor-pointer flex-col items-center justify-center overflow-hidden rounded-xl border border-dashed transition-all ${
              dragActive
                ? "border-[#D4AF37] bg-[#D4AF37]/10"
                : "border-white/15 bg-black/40 hover:border-[#D4AF37]/50 hover:bg-black/60"
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              className="hidden"
              onChange={(e) => {
                const file = e.target.files?.[0];
                // Reset so re-picking the same file after removal still fires.
                e.target.value = "";
                if (file) handleFile(file);
              }}
            />

            {imagePreview ? (
              <>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={imagePreview}
                  alt="Client reference"
                  className="h-56 w-full object-cover opacity-90"
                />
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    onImageSelected(null, "image/jpeg", null);
                  }}
                  className="absolute right-3 top-3 rounded-full bg-black/75 p-1.5 text-zinc-300 transition hover:bg-red-500/80 hover:text-white"
                  title="Remove image"
                >
                  <X className="h-4 w-4" />
                </button>
              </>
            ) : (
              <div className="flex flex-col items-center px-6 text-center">
                <div className="mb-3 rounded-full border border-[#D4AF37]/30 bg-[#D4AF37]/10 p-3 text-[#D4AF37] transition group-hover:scale-105">
                  <UploadCloud className="h-6 w-6" />
                </div>
                <p className="text-sm font-medium text-zinc-200">
                  Drop portrait photo or click to browse
                </p>
                <p className="mt-1 text-xs text-zinc-500">
                  Gemini Vision extracts skin undertone, silhouette &amp; aesthetic
                </p>
              </div>
            )}
          </div>

          {visionProfile && (
            <div className="glass-card rounded-xl p-3.5 text-xs">
              <div className="mb-2 flex items-center gap-2 font-mono text-[11px] uppercase tracking-wider text-[#D4AF37]">
                <Eye className="h-3.5 w-3.5" />
                <span>
                  {visionProfile.source === "gemini_vision"
                    ? "Gemini Vision Intake Extracted"
                    : visionProfile.source === "vision_fallback"
                    ? "Vision Unavailable · Generic Fallback Profile"
                    : "Text-Inferred Client Profile"}
                </span>
              </div>
              <div className="space-y-1 text-zinc-300">
                <p>
                  <span className="text-zinc-500">Undertone:</span>{" "}
                  <span className="text-white">{visionProfile.skin_undertone}</span>
                </p>
                <p>
                  <span className="text-zinc-500">Silhouette:</span>{" "}
                  <span className="text-white">{visionProfile.silhouette_build}</span>
                </p>
                <p>
                  <span className="text-zinc-500">Aesthetic:</span>{" "}
                  <span className="text-white">{visionProfile.general_aesthetics}</span>
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Right: Location, Currency, Budget, Event, Prompt */}
        <div className="flex flex-col justify-between gap-4 lg:col-span-7">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            {/* Location */}
            <div>
              <label className="mb-1.5 flex items-center gap-1.5 text-xs font-medium uppercase tracking-wider text-zinc-400">
                <MapPin className="h-3.5 w-3.5 text-[#D4AF37]" /> Location / City
              </label>
              <select
                value={locationSelectValue}
                onChange={(e) => {
                  const value = e.target.value;
                  if (value === "custom") {
                    setCustomLocation(true);
                    locationInputRef.current?.focus();
                    return;
                  }
                  setCustomLocation(false);
                  handleLocationPresetChange(value);
                }}
                className="w-full rounded-xl border border-white/10 bg-[#0D0D12] px-3.5 py-2.5 text-sm text-white outline-none transition focus:border-[#D4AF37]"
              >
                {locationPresets.map((p) => (
                  <option key={p.label} value={p.label}>
                    {p.label} ({p.currency})
                  </option>
                ))}
                <option value="custom">Custom City...</option>
              </select>
              <input
                ref={locationInputRef}
                type="text"
                value={location}
                onChange={(e) => {
                  setCustomLocation(true);
                  setLocation(e.target.value);
                }}
                placeholder="e.g., Karachi, Pakistan"
                className="mt-2 w-full rounded-xl border border-white/10 bg-black/40 px-3.5 py-2 text-xs text-zinc-200 outline-none focus:border-[#D4AF37]"
              />
            </div>

            {/* Event Type */}
            <div>
              <label className="mb-1.5 flex items-center gap-1.5 text-xs font-medium uppercase tracking-wider text-zinc-400">
                <Calendar className="h-3.5 w-3.5 text-[#D4AF37]" /> Event / Occasion
              </label>
              <select
                value={eventType}
                onChange={(e) => setEventType(e.target.value)}
                className="w-full rounded-xl border border-white/10 bg-[#0D0D12] px-3.5 py-2.5 text-sm text-white outline-none transition focus:border-[#D4AF37]"
              >
                {events.map((ev) => (
                  <option key={ev} value={ev}>
                    {ev}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Budget & Currency */}
          <div className="glass-card rounded-xl p-4">
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
              <label className="flex items-center gap-1.5 text-xs font-medium uppercase tracking-wider text-zinc-400">
                <Wallet className="h-3.5 w-3.5 text-[#D4AF37]" /> Total Local Budget
              </label>
              <div className="flex items-center gap-2">
                <select
                  value={currency}
                  onChange={(e) => setCurrency(e.target.value)}
                  className="rounded-lg border border-[#D4AF37]/30 bg-[#0D0D12] px-2.5 py-1 font-mono text-xs text-[#F3E5AB] outline-none"
                >
                  {currencies.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
                <input
                  type="number"
                  min={10}
                  max={maxBudget}
                  value={budget}
                  onChange={(e) => setBudget(clampBudget(Number(e.target.value)))}
                  className="w-32 rounded-lg border border-white/10 bg-black/60 px-2.5 py-1 text-right font-mono text-sm font-semibold text-white outline-none focus:border-[#D4AF37]"
                />
              </div>
            </div>
            <input
              type="range"
              min={Math.max(50, Math.round(maxBudget * 0.04))}
              max={maxBudget}
              step={Math.max(10, Math.round(maxBudget / 100))}
              value={Math.min(budget, maxBudget)}
              onChange={(e) => setBudget(Number(e.target.value))}
              className="h-1.5 w-full cursor-pointer appearance-none rounded-lg bg-zinc-800 accent-[#D4AF37]"
            />
            <div className="mt-1 flex justify-between font-mono text-[10px] text-zinc-500">
              <span>Entry</span>
              <span>
                {budget.toLocaleString()} {currency}
              </span>
              <span>
                {maxBudget.toLocaleString()} {currency}
              </span>
            </div>
          </div>

          {/* Prompt */}
          <div>
            <label className="mb-1.5 block text-xs font-medium uppercase tracking-wider text-zinc-400">
              Styling Brief / Prompt {imagePreview ? "(Optional with Photo)" : "(Required)"}
            </label>
            <textarea
              rows={2}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Describe your vibe, modesty preference, fabric likes, or guest role..."
              className="w-full rounded-xl border border-white/10 bg-black/50 px-3.5 py-2.5 text-sm text-white placeholder-zinc-600 outline-none transition focus:border-[#D4AF37]"
            />
            <div className="mt-2 flex flex-wrap gap-1.5">
              {QUICK_PROMPTS.map((qp) => (
                <button
                  key={qp}
                  type="button"
                  onClick={() => setPrompt(qp)}
                  className="rounded-full border border-white/10 bg-white/5 px-2.5 py-1 text-[11px] text-zinc-300 transition hover:border-[#D4AF37]/40 hover:bg-[#D4AF37]/10 hover:text-[#F3E5AB]"
                >
                  {qp}
                </button>
              ))}
            </div>
          </div>

          <button
            type="button"
            disabled={isRunning || !location.trim() || (!imagePreview && !prompt.trim())}
            onClick={onLaunch}
            className="mt-1 flex w-full items-center justify-center gap-2.5 rounded-xl bg-gradient-to-r from-[#C5A028] via-[#E5C158] to-[#C5A028] px-6 py-3.5 text-sm font-semibold uppercase tracking-wider text-zinc-950 shadow-lg shadow-[#D4AF37]/20 transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-45"
          >
            <Wand2 className={`h-4 w-4 ${isRunning ? "animate-spin" : ""}`} />
            <span>
              {isRunning ? "Council Deliberating in Real Time..." : "Convene 4-Agent Stylist Council"}
            </span>
          </button>
        </div>
      </div>
    </motion.section>
  );
}
