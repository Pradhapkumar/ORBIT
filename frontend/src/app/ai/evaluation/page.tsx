"use client";

import React from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { BenchmarkResults } from "@/types";
import {
  BarChart3,
  CheckCircle2,
  AlertOctagon,
  ShieldCheck,
  Cpu,
  Layers,
  Database,
  Loader2
} from "lucide-react";

export default function AIEvaluationPage() {
  const { data: benchmark, isLoading } = useQuery<BenchmarkResults>({
    queryKey: ["ai-evaluation-metrics"],
    queryFn: () => api.getAIEvaluationMetrics(),
  });

  if (isLoading || !benchmark) {
    return (
      <AppShell>
        <div className="flex items-center justify-center min-h-[400px]">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
        </div>
      </AppShell>
    );
  }

  const em = benchmark.ensemble_metrics;
  const tb = benchmark.terminology_benchmark;
  const cm = em.confusion_matrix;

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
              <BarChart3 className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white tracking-tight">
                AI Model Benchmark & Empirical Evaluation
              </h1>
              <p className="text-xs text-slate-400">
                Rigorous evaluation across 500 deterministic synthetic clinical timelines (400 train, 100 test)
              </p>
            </div>
          </div>
          <div className="text-[11px] font-mono px-3 py-1 rounded-lg bg-slate-900 border border-slate-800 text-slate-400">
            Version: {benchmark.benchmark_version}
          </div>
        </div>

        {/* Primary Metric KPI Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 backdrop-blur-md">
            <div className="text-[11px] font-medium text-slate-400">Model F1-Score</div>
            <div className="text-3xl font-bold text-white mt-1">
              {(em.f1_score * 100).toFixed(1)}%
            </div>
            <div className="text-[10px] text-indigo-400 mt-1">
              Precision: {(em.precision * 100).toFixed(1)}% | Recall: {(em.recall * 100).toFixed(1)}%
            </div>
          </div>

          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 backdrop-blur-md">
            <div className="text-[11px] font-medium text-slate-400">False Positive Rate (FPR)</div>
            <div className="text-3xl font-bold text-emerald-400 mt-1">
              {(em.false_positive_rate * 100).toFixed(1)}%
            </div>
            <div className="text-[10px] text-slate-400 mt-1">
              Low false alarm rate on normal clinical histories
            </div>
          </div>

          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 backdrop-blur-md">
            <div className="text-[11px] font-medium text-slate-400">Terminology Normalization</div>
            <div className="text-3xl font-bold text-white mt-1">
              {(tb.organ_normalization_accuracy * 100).toFixed(1)}%
            </div>
            <div className="text-[10px] text-emerald-400 mt-1">
              Across {tb.total_test_phrases} clinical phrase variations
            </div>
          </div>

          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 backdrop-blur-md">
            <div className="text-[11px] font-medium text-slate-400">Negation & Certainty</div>
            <div className="text-3xl font-bold text-white mt-1">
              {(tb.negation_status_accuracy * 100).toFixed(1)}%
            </div>
            <div className="text-[10px] text-slate-400 mt-1">
              Distinguishes "not visualized" vs absence
            </div>
          </div>
        </div>

        {/* Confusion Matrix & Dataset Distribution */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Confusion Matrix Card */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
            <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
              <Cpu className="w-4 h-4 text-indigo-400" />
              100-Sample Test Set Confusion Matrix
            </h3>

            <div className="grid grid-cols-2 gap-3 mt-4">
              <div className="bg-slate-950/80 border border-emerald-500/30 p-4 rounded-xl text-center">
                <div className="text-[10px] uppercase font-mono text-emerald-400 font-semibold">
                  True Positives (TP)
                </div>
                <div className="text-2xl font-bold text-white mt-1">{cm.true_positives}</div>
                <div className="text-[10px] text-slate-400 mt-0.5">Correctly Flagged Anomalies</div>
              </div>

              <div className="bg-slate-950/80 border border-slate-800 p-4 rounded-xl text-center">
                <div className="text-[10px] uppercase font-mono text-amber-400 font-semibold">
                  False Positives (FP)
                </div>
                <div className="text-2xl font-bold text-white mt-1">{cm.false_positives}</div>
                <div className="text-[10px] text-slate-400 mt-0.5">Normal Flagged as Anomaly</div>
              </div>

              <div className="bg-slate-950/80 border border-slate-800 p-4 rounded-xl text-center">
                <div className="text-[10px] uppercase font-mono text-rose-400 font-semibold">
                  False Negatives (FN)
                </div>
                <div className="text-2xl font-bold text-white mt-1">{cm.false_negatives}</div>
                <div className="text-[10px] text-slate-400 mt-0.5">Missed Anomaly Cases</div>
              </div>

              <div className="bg-slate-950/80 border border-emerald-500/30 p-4 rounded-xl text-center">
                <div className="text-[10px] uppercase font-mono text-emerald-400 font-semibold">
                  True Negatives (TN)
                </div>
                <div className="text-2xl font-bold text-white mt-1">{cm.true_negatives}</div>
                <div className="text-[10px] text-slate-400 mt-0.5">Correctly Cleared Normal Cases</div>
              </div>
            </div>
          </div>

          {/* Dataset Composition */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
            <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
              <Database className="w-4 h-4 text-purple-400" />
              500-Case Synthetic Dataset Breakdown
            </h3>

            <div className="space-y-3 mt-4 text-xs">
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-950/60 border border-slate-800">
                <span className="text-slate-300">🟢 Normal Multi-Hospital Baselines</span>
                <span className="font-mono text-white font-semibold">250 Cases (50%)</span>
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-950/60 border border-slate-800">
                <span className="text-slate-300">🔵 Documented Surgical Resections (Legitimate)</span>
                <span className="font-mono text-white font-semibold">100 Cases (20%)</span>
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-950/60 border border-slate-800">
                <span className="text-slate-300">🔴 Unexplained Longitudinal Organ Absence</span>
                <span className="font-mono text-rose-400 font-semibold">75 Cases (15%)</span>
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-950/60 border border-slate-800">
                <span className="text-slate-300">🟡 Cross-Hospital Contradictions & Conflicts</span>
                <span className="font-mono text-amber-400 font-semibold">45 Cases (9%)</span>
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-950/60 border border-slate-800">
                <span className="text-slate-300">🟣 Missing Procedure Records & Continuity Gaps</span>
                <span className="font-mono text-purple-400 font-semibold">30 Cases (6%)</span>
              </div>
            </div>
          </div>
        </div>

        {/* Terminology Normalization Test Table */}
        <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
          <h3 className="text-sm font-semibold text-white mb-3">
            Clinical Terminology & Negation Test Suite Breakdown
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="text-slate-400 border-b border-slate-800">
                  <th className="py-2.5 px-3">Input Clinical Narrative Phrase</th>
                  <th className="py-2.5 px-3">Normalized Organ</th>
                  <th className="py-2.5 px-3">Detected Status</th>
                  <th className="py-2.5 px-3">Outcome</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {tb.detailed_results?.map((r, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/30">
                    <td className="py-2.5 px-3 text-slate-200 font-mono text-[11px]">
                      "{r.phrase}"
                    </td>
                    <td className="py-2.5 px-3 text-indigo-300 font-semibold">
                      {r.normalized_organ}
                    </td>
                    <td className="py-2.5 px-3">
                      <span
                        className={`text-[10px] px-2 py-0.5 rounded font-mono font-medium ${
                          r.detected_status === "ABSENT"
                            ? "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                            : r.detected_status === "UNCERTAIN"
                            ? "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                            : "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                        }`}
                      >
                        {r.detected_status}
                      </span>
                    </td>
                    <td className="py-2.5 px-3">
                      {r.organ_match && r.status_match ? (
                        <span className="text-emerald-400 flex items-center gap-1">
                          <CheckCircle2 className="w-3.5 h-3.5" /> Correct
                        </span>
                      ) : (
                        <span className="text-amber-400">Review</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
