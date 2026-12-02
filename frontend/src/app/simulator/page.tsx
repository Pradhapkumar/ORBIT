"use client";

import React, { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useMutation, useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import {
  Sparkles,
  Sliders,
  Play,
  ArrowRight,
  ShieldCheck,
  AlertTriangle,
  ShieldAlert,
  FileCheck2,
  FileX,
  FileText,
  Activity,
  Layers,
  Clock,
  Eye,
  CheckCircle2,
  RotateCcw,
  Loader2,
  TrendingUp,
  Cpu,
} from "lucide-react";

export default function SimulatorPage() {
  const [activeTab, setActiveTab] = useState<"preset" | "whatif">("preset");
  const [selectedScenario, setSelectedScenario] = useState<string>("UNEXPLAINED_CHANGE");

  // What-if states
  const [baseScenario, setBaseScenario] = useState<string>("UNEXPLAINED_CHANGE");
  const [addProcedure, setAddProcedure] = useState<boolean>(false);
  const [addConsent, setAddConsent] = useState<boolean>(false);
  const [imageState, setImageState] = useState<string>("POTENTIAL_CHANGE");
  const [addConflict, setAddConflict] = useState<boolean>(false);
  const [temporalGapDays, setTemporalGapDays] = useState<number>(180);

  // Preset Scenario Mutation
  const scenarioMutation = useMutation({
    mutationFn: (type: string) => api.simulateScenario(type),
  });

  // What-If Mutation
  const whatIfMutation = useMutation({
    mutationFn: (data: any) => api.simulateWhatIf(data),
  });

  // Trigger initial run on load
  React.useEffect(() => {
    scenarioMutation.mutate(selectedScenario);
  }, []);

  const handleRunPreset = (type: string) => {
    setSelectedScenario(type);
    scenarioMutation.mutate(type);
  };

  const handleRunWhatIf = () => {
    whatIfMutation.mutate({
      base_scenario: baseScenario,
      add_procedure: addProcedure,
      add_consent: addConsent,
      set_image_state: imageState,
      add_cross_hospital_conflict: addConflict,
      temporal_gap_days: temporalGapDays,
    });
  };

  const currentResult = scenarioMutation.data;
  const whatIfResult = whatIfMutation.data;

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-2xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
              <Sparkles className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-xl font-bold text-white tracking-tight">
                  ORBIT AI Scenario & What-If Simulator
                </h1>
                <span className="text-[10px] px-2 py-0.5 rounded-full bg-purple-500/10 text-purple-400 border border-purple-500/20 font-mono font-semibold">
                  Phase 4 Live Engine
                </span>
              </div>
              <p className="text-xs text-slate-400">
                Execute live multimodal clinical scenarios and observe real-time AI reasoning, risk deltas, and evidence fusion.
              </p>
            </div>
          </div>
        </div>

        {/* Tab Switcher */}
        <div className="flex gap-2 bg-slate-900/60 border border-slate-800 rounded-xl p-1.5 w-fit">
          <button
            onClick={() => {
              setActiveTab("preset");
              if (!scenarioMutation.data) scenarioMutation.mutate(selectedScenario);
            }}
            className={`flex items-center gap-2 text-xs font-semibold px-4 py-2 rounded-lg transition-all ${
              activeTab === "preset"
                ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/20"
                : "text-slate-400 hover:text-white"
            }`}
          >
            <Layers className="w-4 h-4" />
            Preset Clinical Scenarios
          </button>
          <button
            onClick={() => {
              setActiveTab("whatif");
              if (!whatIfMutation.data) handleRunWhatIf();
            }}
            className={`flex items-center gap-2 text-xs font-semibold px-4 py-2 rounded-lg transition-all ${
              activeTab === "whatif"
                ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/20"
                : "text-slate-400 hover:text-white"
            }`}
          >
            <Sliders className="w-4 h-4" />
            Interactive What-If Perturbation
          </button>
        </div>

        {/* PRESET SCENARIO TAB */}
        {activeTab === "preset" && (
          <div className="space-y-6">
            {/* Scenario Buttons */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
              {[
                { id: "NORMAL", label: "Normal Baseline", desc: "Stable intact organ", color: "emerald" },
                { id: "LEGITIMATE_CHANGE", label: "Verified Surgery", desc: "Documented nephrectomy", color: "cyan" },
                { id: "UNEXPLAINED_CHANGE", label: "Unexplained Anomaly", desc: "Missing CPT & consent", color: "rose" },
                { id: "CROSS_HOSPITAL_CONFLICT", label: "Cross-Hospital Conflict", desc: "Contradictory records", color: "amber" },
                { id: "MULTIMODAL_DISAGREEMENT", label: "Multimodal Disagreement", desc: "Text vs Imaging mismatch", color: "purple" },
              ].map((s) => (
                <button
                  key={s.id}
                  onClick={() => handleRunPreset(s.id)}
                  className={`p-3 rounded-xl border text-left transition-all ${
                    selectedScenario === s.id
                      ? `bg-${s.color}-500/10 border-${s.color}-500/50 shadow-lg shadow-${s.color}-500/10`
                      : "bg-slate-900/40 border-slate-800 hover:border-slate-700"
                  }`}
                >
                  <p className={`text-xs font-bold ${selectedScenario === s.id ? `text-${s.color}-400` : "text-white"}`}>
                    {s.label}
                  </p>
                  <p className="text-[11px] text-slate-400 mt-1">{s.desc}</p>
                </button>
              ))}
            </div>

            {/* Live Result View */}
            {scenarioMutation.isPending ? (
              <div className="flex flex-col items-center justify-center py-16 gap-3">
                <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
                <p className="text-xs text-slate-400">Executing live Multimodal AI Fusion Engine...</p>
              </div>
            ) : currentResult ? (
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Left Col: Clinical Case & Multimodal Result */}
                <div className="lg:col-span-2 space-y-6">
                  {/* Case Summary Card */}
                  <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-3">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Activity className="w-4 h-4 text-indigo-400" />
                        <h3 className="text-sm font-bold text-white">Simulated Patient Narrative</h3>
                      </div>
                      <span className="text-[11px] font-mono text-slate-400">
                        {currentResult.patient.patient_id} • {currentResult.patient.full_name} ({currentResult.patient.age}y, {currentResult.patient.gender})
                      </span>
                    </div>
                    <p className="text-xs text-slate-300 bg-slate-950/60 p-3 rounded-lg border border-slate-800/80 leading-relaxed font-mono">
                      "{currentResult.clinical_narrative}"
                    </p>
                  </div>

                  {/* AI Multimodal Fusion Card */}
                  <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Cpu className="w-4 h-4 text-indigo-400" />
                        <h3 className="text-sm font-bold text-white">Live Multimodal Fusion Reasoning</h3>
                      </div>
                      <span className={`text-xs font-bold px-3 py-1 rounded-full border ${
                        currentResult.fusion_result.risk_category === "HIGH_RISK"
                          ? "bg-rose-500/10 text-rose-400 border-rose-500/30"
                          : currentResult.fusion_result.risk_category === "REVIEW_REQUIRED"
                          ? "bg-amber-500/10 text-amber-400 border-amber-500/30"
                          : "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                      }`}>
                        {currentResult.fusion_result.classification?.replace(/_/g, " ")}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                      <div className="bg-slate-950/60 border border-slate-800 p-3 rounded-xl">
                        <p className="text-[11px] text-slate-400">Risk Score</p>
                        <p className="text-xl font-bold text-white mt-0.5">{currentResult.fusion_result.risk_score}/100</p>
                      </div>
                      <div className="bg-slate-950/60 border border-slate-800 p-3 rounded-xl">
                        <p className="text-[11px] text-slate-400">Target Organ</p>
                        <p className="text-sm font-bold text-indigo-300 mt-1">{currentResult.fusion_result.organ?.replace(/_/g, " ")}</p>
                      </div>
                      <div className="bg-slate-950/60 border border-slate-800 p-3 rounded-xl">
                        <p className="text-[11px] text-slate-400">Status Transition</p>
                        <p className="text-xs font-semibold text-slate-300 mt-1">
                          {currentResult.fusion_result.previous_status} → {currentResult.fusion_result.current_status}
                        </p>
                      </div>
                      <div className="bg-slate-950/60 border border-slate-800 p-3 rounded-xl">
                        <p className="text-[11px] text-slate-400">Uncertainty</p>
                        <p className="text-xs font-semibold text-purple-400 mt-1">
                          {currentResult.fusion_result.confidence_breakdown.uncertainty_level}
                        </p>
                      </div>
                    </div>

                    {/* Reasons & Evidence */}
                    <div className="space-y-2">
                      {currentResult.fusion_result.contradicting_evidence?.length > 0 && (
                        <div className="p-3 bg-rose-500/5 border border-rose-500/20 rounded-xl space-y-1.5">
                          <p className="text-xs font-semibold text-rose-400 flex items-center gap-1.5">
                            <AlertTriangle className="w-3.5 h-3.5" /> Discrepancies & Flagged Factors
                          </p>
                          {currentResult.fusion_result.contradicting_evidence.map((c: string, idx: number) => (
                            <p key={idx} className="text-xs text-slate-300 pl-4">• {c}</p>
                          ))}
                        </div>
                      )}

                      {currentResult.fusion_result.supporting_evidence?.length > 0 && (
                        <div className="p-3 bg-emerald-500/5 border border-emerald-500/20 rounded-xl space-y-1.5">
                          <p className="text-xs font-semibold text-emerald-400 flex items-center gap-1.5">
                            <CheckCircle2 className="w-3.5 h-3.5" /> Corroborating Evidence Present
                          </p>
                          {currentResult.fusion_result.supporting_evidence.map((s: string, idx: number) => (
                            <p key={idx} className="text-xs text-slate-300 pl-4">• {s}</p>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                </div>

                {/* Right Col: Confidence Breakdown & Predictive Signals */}
                <div className="space-y-6">
                  {/* Confidence Breakdown Panel */}
                  <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
                    <h3 className="text-xs font-bold text-white uppercase tracking-wider text-slate-400">
                      Modality Confidence Breakdown
                    </h3>

                    <div className="space-y-3">
                      {[
                        { label: "Text NLP", val: currentResult.fusion_result.confidence_breakdown.text_confidence },
                        { label: "Imaging Signal (SSIM)", val: currentResult.fusion_result.confidence_breakdown.image_confidence },
                        { label: "Timeline Continuity", val: currentResult.fusion_result.confidence_breakdown.timeline_confidence },
                        { label: "Evidence Graph Linkage", val: currentResult.fusion_result.confidence_breakdown.evidence_confidence },
                        { label: "Overall Prototype Confidence", val: currentResult.fusion_result.confidence_breakdown.overall_confidence, highlight: true },
                      ].map((bar) => (
                        <div key={bar.label} className="space-y-1">
                          <div className="flex justify-between text-[11px]">
                            <span className={bar.highlight ? "font-bold text-indigo-400" : "text-slate-400"}>{bar.label}</span>
                            <span className="font-mono text-slate-200">{bar.val !== null && bar.val !== undefined ? `${bar.val}%` : "N/A"}</span>
                          </div>
                          <div className="h-1.5 bg-slate-950 rounded-full overflow-hidden border border-slate-800">
                            <div
                              className={`h-full rounded-full ${bar.highlight ? "bg-indigo-500" : "bg-slate-600"}`}
                              style={{ width: `${bar.val || 0}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Predictive Risk Signals Card */}
                  <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-3">
                    <h3 className="text-xs font-bold text-white uppercase tracking-wider text-slate-400">
                      Predictive Risk Signals
                    </h3>

                    <div className="space-y-2">
                      {Object.entries(currentResult.predictive_risks || {}).map(([riskKey, riskVal]: [string, any]) => (
                        <div key={riskKey} className="p-2.5 bg-slate-950/60 border border-slate-800 rounded-lg flex items-center justify-between">
                          <div>
                            <p className="text-xs font-semibold text-white">{riskVal.risk_type?.replace(/_/g, " ")}</p>
                            <p className="text-[10px] text-slate-400">{riskVal.percentage} Probability</p>
                          </div>
                          <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${
                            riskVal.risk_level === "HIGH" ? "bg-rose-500/10 text-rose-400 border-rose-500/30" :
                            riskVal.risk_level === "MODERATE" ? "bg-amber-500/10 text-amber-400 border-amber-500/30" :
                            "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                          }`}>
                            {riskVal.risk_level}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            ) : null}
          </div>
        )}

        {/* WHAT-IF PERTURBATION TAB */}
        {activeTab === "whatif" && (
          <div className="space-y-6">
            {/* Control Form */}
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6 space-y-5">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Sliders className="w-4 h-4 text-indigo-400" />
                Configure What-If Perturbations
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-2">Base Scenario</label>
                  <select
                    value={baseScenario}
                    onChange={(e) => setBaseScenario(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-700 rounded-xl p-2.5 text-xs text-white focus:outline-none focus:border-indigo-500"
                  >
                    <option value="UNEXPLAINED_CHANGE">Unexplained Organ Absence (High Risk)</option>
                    <option value="NORMAL">Normal Baseline (Present)</option>
                    <option value="CROSS_HOSPITAL_CONFLICT">Cross-Hospital Conflict</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-2">Simulated Image Finding</label>
                  <select
                    value={imageState}
                    onChange={(e) => setImageState(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-700 rounded-xl p-2.5 text-xs text-white focus:outline-none focus:border-indigo-500"
                  >
                    <option value="CONSISTENT">Consistent (Intact Structure)</option>
                    <option value="POTENTIAL_CHANGE">Potential Change (Empty Fossa)</option>
                    <option value="UNCERTAIN">Inconclusive / Artifact (Uncertain)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-2">Temporal Gap: {temporalGapDays} days</label>
                  <input
                    type="range"
                    min={0}
                    max={365}
                    value={temporalGapDays}
                    onChange={(e) => setTemporalGapDays(Number(e.target.value))}
                    className="w-full accent-indigo-500"
                  />
                </div>
              </div>

              {/* Checkbox Toggles */}
              <div className="flex flex-wrap gap-6 pt-2 border-t border-slate-800">
                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={addProcedure}
                    onChange={(e) => setAddProcedure(e.target.checked)}
                    className="accent-indigo-500 w-4 h-4 rounded"
                  />
                  <span className="text-xs text-slate-300 font-medium">Add Verified CPT 50220 Procedure Record</span>
                </label>

                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={addConsent}
                    onChange={(e) => setAddConsent(e.target.checked)}
                    className="accent-indigo-500 w-4 h-4 rounded"
                  />
                  <span className="text-xs text-slate-300 font-medium">Add Signed Informed Consent Form</span>
                </label>

                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={addConflict}
                    onChange={(e) => setAddConflict(e.target.checked)}
                    className="accent-indigo-500 w-4 h-4 rounded"
                  />
                  <span className="text-xs text-slate-300 font-medium">Inject Cross-Hospital Contradiction</span>
                </label>
              </div>

              <button
                onClick={handleRunWhatIf}
                disabled={whatIfMutation.isPending}
                className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-2 shadow-lg shadow-indigo-500/20 disabled:opacity-50 transition-colors"
              >
                {whatIfMutation.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
                Re-Run Multimodal Reasoning Pipeline
              </button>
            </div>

            {/* Before vs After Diff View */}
            {whatIfResult && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* BEFORE CARD */}
                <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
                  <div className="flex items-center justify-between pb-3 border-b border-slate-800">
                    <span className="text-xs font-bold text-slate-400 uppercase tracking-wider">Baseline State (Before)</span>
                    <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-slate-800 text-slate-300">
                      {whatIfResult.before.risk_category}
                    </span>
                  </div>
                  <div>
                    <p className="text-3xl font-extrabold text-white">{whatIfResult.before.risk_score}/100</p>
                    <p className="text-xs text-slate-400 mt-1">Initial Prototype Risk Score</p>
                  </div>
                  <div className="space-y-1.5">
                    <p className="text-xs font-semibold text-slate-400">Active Flags:</p>
                    {whatIfResult.before.contradicting_evidence?.map((r: string, idx: number) => (
                      <p key={idx} className="text-xs text-rose-300/80 pl-3">• {r}</p>
                    ))}
                  </div>
                </div>

                {/* AFTER CARD */}
                <div className="bg-slate-900/60 border border-indigo-500/30 rounded-xl p-5 space-y-4 bg-indigo-500/5">
                  <div className="flex items-center justify-between pb-3 border-b border-indigo-500/20">
                    <span className="text-xs font-bold text-indigo-400 uppercase tracking-wider">Perturbed State (After AI Re-Run)</span>
                    <span className={`text-xs font-bold px-2.5 py-1 rounded-full border ${
                      whatIfResult.after.risk_category === "HIGH_RISK" ? "bg-rose-500/10 text-rose-400 border-rose-500/30" :
                      whatIfResult.after.risk_category === "REVIEW_REQUIRED" ? "bg-amber-500/10 text-amber-400 border-amber-500/30" :
                      "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                    }`}>
                      {whatIfResult.after.risk_category}
                    </span>
                  </div>
                  <div className="flex items-baseline gap-3">
                    <p className="text-3xl font-extrabold text-white">{whatIfResult.after.risk_score}/100</p>
                    <span className={`text-sm font-bold font-mono ${whatIfResult.deltas.score_change <= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                      {whatIfResult.deltas.score_change <= 0 ? "" : "+"}{whatIfResult.deltas.score_change} pts delta
                    </span>
                  </div>
                  <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                    <p className="text-xs text-slate-300 leading-relaxed font-mono">
                      {whatIfResult.deltas.explanation}
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </AppShell>
  );
}
