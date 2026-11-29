"use client";

import React, { useEffect, useState } from "react";
import { Sparkles, AlertCircle } from "lucide-react";
import StudioInputPanel from "@/components/StudioInputPanel";
import SimulatorArena from "@/components/SimulatorArena";
import EditorialLookbook from "@/components/EditorialLookbook";
import type {
  AgentReasoningAudit,
  AgentStageStatus,
  ConsensusLookbook,
  LocationPreset,
  OutfitProposal,
  PeerReviewEntry,
  VisionProfile,
} from "@/types/simulator";

const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

const FALLBACK_LOCATIONS: LocationPreset[] = [
  { label: "Karachi, Pakistan", currency: "PKR", default_budget: 85000, max_budget: 500000 },
  { label: "Lahore, Pakistan", currency: "PKR", default_budget: 95000, max_budget: 500000 },
  { label: "London, UK", currency: "GBP", default_budget: 950, max_budget: 5000 },
  { label: "Dubai, UAE", currency: "AED", default_budget: 3800, max_budget: 25000 },
  { label: "New York, USA", currency: "USD", default_budget: 1200, max_budget: 8000 },
  { label: "Mumbai, India", currency: "INR", default_budget: 45000, max_budget: 300000 },
  { label: "Riyadh, Saudi Arabia", currency: "SAR", default_budget: 3500, max_budget: 20000 },
];

const FALLBACK_EVENTS = [
  "Mehndi (Festive Pre-Wedding)",
  "Baraat (Grand Wedding Ceremony)",
  "Walima (Formal Reception)",
  "Black Tie Gala",
  "Cocktail Reception",
  "Eid / Cultural Celebration",
  "Executive Keynote / Luxury Dinner",
];

const FALLBACK_CURRENCIES = ["PKR", "USD", "AED", "GBP", "INR", "SAR", "EUR"];

export default function HomePage() {
  const [locationPresets, setLocationPresets] = useState<LocationPreset[]>(FALLBACK_LOCATIONS);
  const [events, setEvents] = useState<string[]>(FALLBACK_EVENTS);
  const [currencies, setCurrencies] = useState<string[]>(FALLBACK_CURRENCIES);

  // Form State
  const [location, setLocation] = useState("Karachi, Pakistan");
  const [currency, setCurrency] = useState("PKR");
  const [budget, setBudget] = useState(85000);
  const [maxBudget, setMaxBudget] = useState(500000);
  const [eventType, setEventType] = useState(FALLBACK_EVENTS[0]);
  const [prompt, setPrompt] = useState("South Asian Mehndi guest, modern jewel-toned formal");
  const [imageBase64, setImageBase64] = useState<string | null>(null);
  const [imageMime, setImageMime] = useState("image/jpeg");
  const [imagePreview, setImagePreview] = useState<string | null>(null);

  // Simulation State
  const [isRunning, setIsRunning] = useState(false);
  const [hasStarted, setHasStarted] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [culturalRegion, setCulturalRegion] = useState<string | null>(null);
  const [activePhaseLabel, setActivePhaseLabel] = useState("Awaiting Launch");
  const [visionProfile, setVisionProfile] = useState<VisionProfile | null>(null);
  const [agentStatuses, setAgentStatuses] = useState<Record<string, AgentStageStatus>>({});
  const [agentFailures, setAgentFailures] = useState<Record<string, string>>({});
  const [proposals, setProposals] = useState<Record<string, OutfitProposal>>({});
  const [audits, setAudits] = useState<Record<string, AgentReasoningAudit>>({});
  const [peerReviews, setPeerReviews] = useState<PeerReviewEntry[]>([]);
  const [totalReviews, setTotalReviews] = useState(12);
  const [lookbook, setLookbook] = useState<ConsensusLookbook | null>(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/presets`)
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (!data) return;
        if (data.locations) setLocationPresets(data.locations);
        if (data.events) setEvents(data.events);
        if (data.currencies) setCurrencies(data.currencies);
      })
      .catch(() => {
        // Keep built-in presets if backend isn't up yet
      });
  }, []);

  const handleLaunch = async () => {
    setIsRunning(true);
    setHasStarted(true);
    setErrorMsg(null);
    setVisionProfile(null);
    setProposals({});
    setAudits({});
    setPeerReviews([]);
    setTotalReviews(12);
    setLookbook(null);
    setCulturalRegion(null);
    setAgentFailures({});
    setActivePhaseLabel("Step 1 · Vision & Text Intake");
    setAgentStatuses({
      agent_1: "idle",
      agent_2: "idle",
      agent_3: "idle",
      agent_4: "idle",
    });

    let reader: ReadableStreamDefaultReader<Uint8Array> | null = null;
    let sawConsensus = false;

    try {
      const response = await fetch(`${API_BASE}/api/simulate/stream`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          prompt,
          event_type: eventType,
          location,
          currency,
          budget,
          image_base64: imageBase64,
          image_mime_type: imageMime,
        }),
      });

      if (!response.ok || !response.body) {
        const errText = await response.text();
        throw new Error(errText || `Backend error ${response.status}`);
      }

      reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const frames = buffer.split("\n\n");
        buffer = frames.pop() || "";

        for (const frame of frames) {
          const lines = frame.split("\n");
          let eventName = "";
          let dataStr = "";
          for (const line of lines) {
            if (line.startsWith("event:")) eventName = line.slice(6).trim();
            if (line.startsWith("data:")) dataStr += line.slice(5).trim();
          }
          if (!eventName || !dataStr) continue;
          const payload = JSON.parse(dataStr);

          if (eventName === "intake_started") {
            setCulturalRegion(payload.cultural_region);
          } else if (eventName === "intake_completed") {
            setVisionProfile(payload);
          } else if (eventName === "generation_started") {
            setActivePhaseLabel("Step 2 · Parallel Outfit Generation");
            setAgentStatuses({
              agent_1: "generating",
              agent_2: "generating",
              agent_3: "generating",
              agent_4: "generating",
            });
          } else if (eventName === "agent_generated") {
            const p = payload as OutfitProposal;
            setProposals((prev) => ({ ...prev, [p.agent_id]: p }));
            setAgentStatuses((prev) => ({ ...prev, [p.agent_id]: "reasoning" }));
          } else if (eventName === "agent_failed") {
            const failed = payload as {
              agent_id: string;
              stage?: string;
              message?: string;
            };
            setAgentStatuses((prev) => ({ ...prev, [failed.agent_id]: "failed" }));
            setAgentFailures((prev) => ({
              ...prev,
              [failed.agent_id]: failed.message || "Agent failed",
            }));
          } else if (eventName === "symbolic_reasoning_started") {
            setActivePhaseLabel("Step 3 · Symbolic Constraints & Real-Time Local Pricing");
          } else if (eventName === "agent_reasoned") {
            const a = payload as AgentReasoningAudit;
            setAudits((prev) => ({ ...prev, [a.agent_id]: a }));
            setAgentStatuses((prev) => ({ ...prev, [a.agent_id]: "peer_reviewing" }));
          } else if (eventName === "peer_review_started") {
            setActivePhaseLabel("Step 4 · Full-Mesh All-to-All Peer Review");
            if (typeof payload.total_reviews === "number") {
              setTotalReviews(payload.total_reviews);
            }
          } else if (eventName === "peer_review_entry") {
            const entry = payload as PeerReviewEntry;
            setPeerReviews((prev) => [...prev, entry]);
          } else if (eventName === "consensus_started") {
            setActivePhaseLabel("Step 5 · Synthesizing Master Signature Look");
            setAgentStatuses((prev) => {
              const next: Record<string, AgentStageStatus> = { ...prev };
              for (const id of Object.keys(next)) {
                if (next[id] !== "failed") next[id] = "completed";
              }
              return next;
            });
          } else if (eventName === "consensus_completed") {
            sawConsensus = true;
            setLookbook(payload as ConsensusLookbook);
            setActivePhaseLabel("Consensus Reached");
          } else if (eventName === "error") {
            throw new Error(payload.message || "Simulation failed");
          }
        }
      }

      if (!sawConsensus) {
        throw new Error(
          "The stream ended before the council reached a consensus. Check the backend log and try again.",
        );
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Failed to connect to simulator backend.";
      setErrorMsg(msg);
      setActivePhaseLabel("Error");
    } finally {
      if (reader) {
        // Stop the backend from continuing to burn provider calls if we bailed early.
        try {
          await reader.cancel();
        } catch {
          // Stream already closed.
        }
      }
      setIsRunning(false);
    }
  };

  return (
    <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      {/* Editorial Hero */}
      <header className="mb-10 flex flex-col items-center text-center">
        <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-[#D4AF37]/30 bg-[#D4AF37]/10 px-4 py-1.5 font-mono text-[11px] uppercase tracking-[0.22em] text-[#F3E5AB]">
          <Sparkles className="h-3.5 w-3.5 text-[#D4AF37]" />
          <span>Neuro-Symbolic Multi-Agent Consensus</span>
        </div>
        <h1 className="gold-gradient-text font-serif text-4xl font-bold tracking-tight sm:text-5xl md:text-6xl">
          Multi-Agent Outfit Stylist Simulator
        </h1>
        <p className="mt-3 max-w-2xl text-sm text-zinc-400 sm:text-base">
          Four autonomous AI stylists—InclusionAI, DeepSeek, Gemini Multimodal, and Groq—debate,
          verify local market prices in real time, and converge on one culturally authentic signature look.
        </p>
      </header>

      {errorMsg && (
        <div className="mb-6 flex items-center gap-3 rounded-xl border border-red-500/40 bg-red-950/40 px-4 py-3 text-sm text-red-200">
          <AlertCircle className="h-5 w-5 shrink-0 text-red-400" />
          <div>
            <span className="font-semibold">Simulation Error: </span>
            {errorMsg}
          </div>
        </div>
      )}

      <div className="space-y-8">
        <StudioInputPanel
          locationPresets={locationPresets}
          events={events}
          currencies={currencies}
          location={location}
          setLocation={setLocation}
          currency={currency}
          setCurrency={setCurrency}
          budget={budget}
          setBudget={setBudget}
          maxBudget={maxBudget}
          setMaxBudget={setMaxBudget}
          eventType={eventType}
          setEventType={setEventType}
          prompt={prompt}
          setPrompt={setPrompt}
          imagePreview={imagePreview}
          onImageSelected={(b64, mime, preview) => {
            setImageBase64(b64);
            setImageMime(mime);
            setImagePreview(preview);
          }}
          visionProfile={visionProfile}
          isRunning={isRunning}
          onLaunch={handleLaunch}
        />

        {hasStarted && (
          <SimulatorArena
            agentStatuses={agentStatuses}
            agentFailures={agentFailures}
            proposals={proposals}
            audits={audits}
            peerReviews={peerReviews}
            totalReviews={totalReviews}
            culturalRegion={culturalRegion}
            activePhaseLabel={activePhaseLabel}
          />
        )}

        {lookbook && <EditorialLookbook lookbook={lookbook} />}
      </div>
    </main>
  );
}
