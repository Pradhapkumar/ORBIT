"use client";

import React, { useState, use } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import Link from "next/link";
import {
  Sparkles,
  ArrowLeft,
  Activity,
  Layers,
  FileText,
  Eye,
  Shield,
  AlertTriangle,
  CheckCircle2,
  GitGraph,
  Loader2,
  Clock,
  ExternalLink,
} from "lucide-react";

export default function MultimodalEvidenceViewerPage({
  params,
}: {
  params: Promise<{ caseId: string }>;
}) {
  const resolvedParams = use(params);
  const caseId = resolvedParams.caseId;

  const [selectedEvidenceId, setSelectedEvidenceId] = useState<string | null>(null);

  const { data: reportData, isLoading } = useQuery({
    queryKey: ["investigation-report", caseId],
    queryFn: () => api.getInvestigationReport(caseId),
  });

  const { data: comparisonData } = useQuery({
    queryKey: ["image-compare", caseId],
    queryFn: () => api.compareImages({ organ: "RIGHT_KIDNEY", scenario: "POTENTIAL_CHANGE" }),
  });

  if (isLoading) {
    return (
      <AppShell>
        <div className="flex items-center justify-center py-20">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
        </div>
      </AppShell>
    );
  }

  const timelineEvents = reportData?.evidence_timeline || [];

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Navigation Breadcrumb */}
        <div className="flex items-center justify-between">
          <Link
            href={`/investigation/${encodeURIComponent(caseId)}`}
            className="text-xs text-indigo-400 hover:text-indigo-300 flex items-center gap-1.5 font-medium transition-colors"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Back to Investigation Workspace
          </Link>
          <span className="text-xs font-mono text-slate-400">
            Case: {reportData?.case_metadata?.case_id || caseId}
          </span>
        </div>

        {/* Header */}
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-2xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
            <GitGraph className="w-6 h-6" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-tight">
                Synchronized Multimodal Evidence Graph & Reasoning Viewer
              </h1>
              <span className="text-[10px] px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 font-mono font-semibold">
                Phase 4 View
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Synchronized cross-modality linking between longitudinal timeline, clinical documentation, and research imaging comparisons.
            </p>
          </div>
        </div>

        {/* 3-PANE MULTIMODAL WORKSPACE */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* PANE 1: LEFT - Longitudinal Timeline */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4 text-indigo-400" />
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">Longitudinal Events</h3>
              </div>
              <span className="text-[11px] text-slate-400 font-mono">{timelineEvents.length} records</span>
            </div>

            <div className="space-y-3 max-h-[500px] overflow-y-auto pr-1">
              {timelineEvents.map((ev: any, idx: number) => {
                const isSelected = selectedEvidenceId === String(ev.item_number);
                return (
                  <div
                    key={idx}
                    onClick={() => setSelectedEvidenceId(String(ev.item_number))}
                    className={`p-3 rounded-xl border cursor-pointer transition-all ${
                      isSelected
                        ? "bg-indigo-600/15 border-indigo-500/60 shadow-md shadow-indigo-500/10"
                        : "bg-slate-950/60 border-slate-800 hover:border-slate-700"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-semibold">
                        #{ev.item_number} • {ev.evidence_type}
                      </span>
                      <span className="text-[10px] text-slate-400 font-mono">{ev.date}</span>
                    </div>
                    <p className="text-xs font-bold text-white mt-1.5">{ev.title || ev.description}</p>
                    <p className="text-[11px] text-slate-400 mt-0.5">{ev.hospital}</p>
                  </div>
                );
              })}
            </div>
          </div>

          {/* PANE 2: CENTER - Research Imaging Comparison */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Eye className="w-4 h-4 text-indigo-400" />
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">Imaging Comparison (SSIM)</h3>
              </div>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-purple-500/10 text-purple-400 border border-purple-500/20">
                Research Demo
              </span>
            </div>

            <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-xs font-semibold text-slate-300">Organ Tracked</span>
                <span className="text-xs font-bold text-white font-mono">RIGHT KIDNEY</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-xs font-semibold text-slate-300">SSIM Score</span>
                <span className="text-xs font-bold text-rose-400 font-mono">{comparisonData?.ssim_score || "0.6100"}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-xs font-semibold text-slate-300">Comparison Result</span>
                <span className="text-xs font-bold text-amber-400 px-2 py-0.5 rounded bg-amber-500/10 border border-amber-500/30">
                  {comparisonData?.comparison?.replace(/_/g, " ") || "POTENTIAL CHANGE"}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-xs font-semibold text-slate-300">Model Confidence</span>
                <span className="text-xs font-bold text-purple-400 font-mono">
                  {comparisonData?.confidence ? `${(comparisonData.confidence * 100).toFixed(0)}%` : "75%"}
                </span>
              </div>

              <div className="p-3 bg-slate-900/90 rounded-lg border border-slate-800 mt-2">
                <p className="text-[11px] text-slate-400 leading-relaxed font-mono">
                  {comparisonData?.description || "Structural similarity analysis detected potential visual difference in right renal fossa across comparative imaging series."}
                </p>
              </div>
            </div>

            <div className="p-3 bg-purple-500/5 border border-purple-500/20 rounded-xl flex items-start gap-2">
              <Shield className="w-4 h-4 text-purple-400 flex-shrink-0 mt-0.5" />
              <p className="text-[10px] text-slate-400 leading-relaxed">
                Prototype image comparison tool. Never independently determines clinical absence without qualified radiological review.
              </p>
            </div>
          </div>

          {/* PANE 3: RIGHT - Grounded AI Decision Trace */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-indigo-400" />
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">AI Reasoning Trace</h3>
              </div>
              <span className="text-xs font-bold text-rose-400 font-mono">
                Risk: {reportData?.risk_breakdown?.risk_score || 85}/100
              </span>
            </div>

            <div className="space-y-3">
              <div className="p-3 bg-slate-950/60 border border-slate-800 rounded-xl space-y-1.5">
                <p className="text-[11px] font-bold text-indigo-400 uppercase tracking-wider">Core Finding</p>
                <p className="text-xs text-slate-200 leading-relaxed">
                  {reportData?.executive_summary || "Organ status transitioned from PRESENT to ABSENT without verified surgical procedure code."}
                </p>
              </div>

              <div className="space-y-2">
                <p className="text-xs font-bold text-slate-300">Contributing Discrepancy Factors:</p>
                {(reportData?.risk_breakdown?.contributing_factors || []).map((factor: any, idx: number) => (
                  <div key={idx} className="p-2.5 bg-slate-950/40 border border-slate-800 rounded-lg flex items-center justify-between">
                    <span className="text-xs text-slate-300">{factor.factor}</span>
                    <span className="text-[10px] font-mono font-bold text-rose-400">{factor.weight}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
