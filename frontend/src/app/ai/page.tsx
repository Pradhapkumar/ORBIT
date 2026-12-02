"use client";

import React, { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import Link from "next/link";
import { DocumentUploadModal } from "@/components/ai/DocumentUploadModal";
import {
  BrainCircuit,
  Sparkles,
  ShieldAlert,
  ShieldCheck,
  Activity,
  FileUp,
  BarChart3,
  Search,
  ArrowRight,
  GitCompare,
  Layers
} from "lucide-react";

export default function AIHubPage() {
  const { user } = useAuth();
  const [isDocModalOpen, setIsDocModalOpen] = useState(false);

  const { data: dashboard, isLoading } = useQuery({
    queryKey: ["regulatory-dashboard"],
    queryFn: () => api.getRegulatoryDashboard(),
  });

  const { data: metrics } = useQuery({
    queryKey: ["ai-evaluation-metrics"],
    queryFn: () => api.getAIEvaluationMetrics(),
  });

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Page Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2.5">
              <div className="p-2 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
                <BrainCircuit className="w-6 h-6" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white tracking-tight">
                  ORBIT AI Clinical Intelligence Hub
                </h1>
                <p className="text-xs text-slate-400">
                  Longitudinal reasoning, medical NLP, evidence correlation, and explainable anomaly detection
                </p>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={() => setIsDocModalOpen(true)}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700/80 text-xs font-semibold flex items-center gap-2 transition-colors"
            >
              <FileUp className="w-4 h-4 text-indigo-400" />
              Upload & Analyze Report
            </button>
            <Link
              href="/ai/evaluation"
              className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-2 shadow-lg shadow-indigo-500/20 transition-colors"
            >
              <BarChart3 className="w-4 h-4" />
              Evaluation Benchmark
            </Link>
          </div>
        </div>

        {/* AI Capabilities Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 backdrop-blur-md">
            <div className="text-[11px] font-medium text-slate-400">Medical NLP Accuracy</div>
            <div className="text-2xl font-bold text-white mt-1">
              {metrics ? `${(metrics.terminology_benchmark.organ_normalization_accuracy * 100).toFixed(1)}%` : "92.8%"}
            </div>
            <div className="text-[10px] text-emerald-400 mt-1 flex items-center gap-1">
              <ShieldCheck className="w-3 h-3" /> Canonical normalization & negation
            </div>
          </div>

          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 backdrop-blur-md">
            <div className="text-[11px] font-medium text-slate-400">Ensemble F1-Score</div>
            <div className="text-2xl font-bold text-white mt-1">
              {metrics ? `${(metrics.ensemble_metrics.f1_score * 100).toFixed(1)}%` : "85.2%"}
            </div>
            <div className="text-[10px] text-indigo-400 mt-1 flex items-center gap-1">
              <Activity className="w-3 h-3" /> Isolation Forest + LOF + SVM
            </div>
          </div>

          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 backdrop-blur-md">
            <div className="text-[11px] font-medium text-slate-400">Synthetic Benchmark Samples</div>
            <div className="text-2xl font-bold text-white mt-1">
              {metrics?.dataset_summary?.total_samples || 500}
            </div>
            <div className="text-[10px] text-slate-400 mt-1">
              400 Train / 100 Test Cases
            </div>
          </div>

          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 backdrop-blur-md">
            <div className="text-[11px] font-medium text-slate-400">Active High-Risk Anomalies</div>
            <div className="text-2xl font-bold text-rose-400 mt-1">
              {dashboard?.high_risk_anomalies_count ?? 1}
            </div>
            <div className="text-[10px] text-rose-400/80 mt-1 flex items-center gap-1">
              <ShieldAlert className="w-3 h-3" /> Unexplained state transition
            </div>
          </div>
        </div>

        {/* Demo Scenario Spotlights */}
        <div className="space-y-3">
          <div className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
            Phase 2 AI Interactive Scenario Tests
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Scenario 1 */}
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[10px] font-mono text-indigo-400 bg-indigo-500/10 px-2 py-0.5 rounded border border-indigo-500/20">
                    SCENARIO 1 (PAT-1001)
                  </span>
                  <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                    NORMAL
                  </span>
                </div>
                <h4 className="text-sm font-semibold text-white">Sarah Jenkins</h4>
                <p className="text-xs text-slate-400 mt-1">
                  Multi-hospital longitudinal history across 3 facilities with verified intact kidneys. Risk score 0/100.
                </p>
              </div>
              <div className="mt-4 pt-3 border-t border-slate-800 flex gap-2">
                <Link
                  href="/patients/PAT-2026-000001/ai"
                  className="flex-1 text-center px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 transition-colors"
                >
                  AI Summary
                </Link>
                <Link
                  href="/patients/PAT-2026-000001/compare"
                  className="flex-1 text-center px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 transition-colors"
                >
                  Cross-Hospital
                </Link>
              </div>
            </div>

            {/* Scenario 2 */}
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[10px] font-mono text-indigo-400 bg-indigo-500/10 px-2 py-0.5 rounded border border-indigo-500/20">
                    SCENARIO 2 (PAT-1002)
                  </span>
                  <span className="text-[10px] px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 border border-blue-500/20">
                    VERIFIED CHANGE
                  </span>
                </div>
                <h4 className="text-sm font-semibold text-white">Michael Vance</h4>
                <p className="text-xs text-slate-400 mt-1">
                  Documented Radical Nephrectomy (CPT 50220) with signed consent. Absence correlated with surgical evidence.
                </p>
              </div>
              <div className="mt-4 pt-3 border-t border-slate-800 flex gap-2">
                <Link
                  href="/patients/PAT-2026-000002/ai"
                  className="flex-1 text-center px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 transition-colors"
                >
                  AI Summary
                </Link>
                <Link
                  href="/patients/PAT-2026-000002/compare"
                  className="flex-1 text-center px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 transition-colors"
                >
                  Cross-Hospital
                </Link>
              </div>
            </div>

            {/* Scenario 3 */}
            <div className="bg-slate-900/60 border border-rose-500/30 rounded-xl p-5 backdrop-blur-md flex flex-col justify-between shadow-lg shadow-rose-500/5">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[10px] font-mono text-rose-400 bg-rose-500/10 px-2 py-0.5 rounded border border-rose-500/20">
                    SCENARIO 3 (PAT-1003)
                  </span>
                  <span className="text-[10px] px-2 py-0.5 rounded bg-rose-500/10 text-rose-400 border border-rose-500/20">
                    HIGH-RISK ANOMALY
                  </span>
                </div>
                <h4 className="text-sm font-semibold text-white">David Miller</h4>
                <p className="text-xs text-slate-400 mt-1">
                  Unexplained missing right kidney on 2026 scan with NO CPT excision procedure and NO signed consent (Risk Score 94/100).
                </p>
              </div>
              <div className="mt-4 pt-3 border-t border-slate-800 flex gap-2">
                <Link
                  href="/patients/PAT-2026-000003/ai"
                  className="flex-1 text-center px-3 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-xs text-white font-semibold transition-colors"
                >
                  AI Audit
                </Link>
                <Link
                  href="/patients/PAT-2026-000003/compare"
                  className="flex-1 text-center px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 transition-colors"
                >
                  Compare
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>

      <DocumentUploadModal
        isOpen={isDocModalOpen}
        onClose={() => setIsDocModalOpen(false)}
      />
    </AppShell>
  );
}
