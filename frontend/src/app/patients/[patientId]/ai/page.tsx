"use client";

import React, { use } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import Link from "next/link";
import { RiskBreakdownCard } from "@/components/ai/RiskBreakdownCard";
import { CopilotChat } from "@/components/ai/CopilotChat";
import { AIPatientSummary, AIAnalysisResult } from "@/types";
import {
  BrainCircuit,
  ArrowLeft,
  ShieldAlert,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  FileText,
  Activity,
  GitCompare,
  Loader2
} from "lucide-react";

export default function PatientAISummaryPage({
  params,
}: {
  params: Promise<{ patientId: string }>;
}) {
  const { patientId } = use(params);

  const { data: summary, isLoading: summaryLoading } = useQuery<AIPatientSummary>({
    queryKey: ["patient-ai-summary", patientId],
    queryFn: () => api.getPatientAISummary(patientId),
  });

  const { data: analysis, isLoading: analysisLoading } = useQuery<AIAnalysisResult>({
    queryKey: ["patient-ai-analysis", patientId],
    queryFn: () => api.analyzePatientAI(patientId),
  });

  if (summaryLoading || analysisLoading || !summary || !analysis) {
    return (
      <AppShell>
        <div className="flex items-center justify-center min-h-[400px]">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Navigation & Header */}
        <div>
          <Link
            href={`/patients/${patientId}`}
            className="text-xs text-indigo-400 hover:underline flex items-center gap-1 mb-2"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Back to Patient Profile
          </Link>
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
                <BrainCircuit className="w-6 h-6" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white tracking-tight">
                  AI Longitudinal Health Summary
                </h1>
                <p className="text-xs text-slate-400">
                  {summary.full_name} ({summary.patient_id})
                </p>
              </div>
            </div>

            <Link
              href={`/patients/${patientId}/compare`}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700/80 text-xs font-semibold flex items-center gap-2 transition-colors self-start"
            >
              <GitCompare className="w-4 h-4 text-indigo-400" />
              Cross-Hospital Comparison
            </Link>
          </div>
        </div>

        {/* Top Grid: Risk Breakdown Card + Facts & Inferences */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Risk Card */}
          <RiskBreakdownCard analysis={analysis} />

          {/* Structured Clinical Fact Distinctions */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md space-y-4">
            <h3 className="text-sm font-semibold text-white">
              Longitudinal Intelligence Ledger
            </h3>

            {/* Verified Facts */}
            <div className="space-y-1.5">
              <div className="text-[11px] font-semibold uppercase tracking-wider text-emerald-400 flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5" /> Verified Ledger Facts
              </div>
              <div className="space-y-1">
                {summary.verified_facts.map((fact, idx) => (
                  <div
                    key={idx}
                    className="text-xs text-slate-300 bg-slate-950/40 border border-slate-800/80 p-2 rounded-lg"
                  >
                    {fact}
                  </div>
                ))}
              </div>
            </div>

            {/* Potential Changes / Findings */}
            <div className="space-y-1.5">
              <div className="text-[11px] font-semibold uppercase tracking-wider text-indigo-400 flex items-center gap-1.5">
                <Activity className="w-3.5 h-3.5" /> Tracked Organ State Transitions
              </div>
              <div className="space-y-1">
                {summary.potential_changes.map((change, idx) => (
                  <div
                    key={idx}
                    className="text-xs text-slate-300 bg-slate-950/40 border border-slate-800/80 p-2 rounded-lg"
                  >
                    {change}
                  </div>
                ))}
              </div>
            </div>

            {/* Uncertainties / Gaps */}
            {summary.uncertainties.length > 0 && (
              <div className="space-y-1.5">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-rose-400 flex items-center gap-1.5">
                  <AlertTriangle className="w-3.5 h-3.5" /> Evidence Continuity Gaps
                </div>
                <div className="space-y-1">
                  {summary.uncertainties.map((unc, idx) => (
                    <div
                      key={idx}
                      className="text-xs text-rose-300 bg-rose-950/20 border border-rose-500/30 p-2 rounded-lg"
                    >
                      {unc}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Grounded Copilot Chat */}
        <CopilotChat patientId={patientId} />
      </div>
    </AppShell>
  );
}
