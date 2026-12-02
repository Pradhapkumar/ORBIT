"use client";

import React, { use } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import Link from "next/link";
import { AIComparisonItem } from "@/types";
import {
  GitCompare,
  ArrowLeft,
  ShieldCheck,
  ShieldAlert,
  AlertTriangle,
  CheckCircle2,
  Activity,
  Building2,
  Loader2
} from "lucide-react";

export default function PatientComparePage({
  params,
}: {
  params: Promise<{ patientId: string }>;
}) {
  const { patientId } = use(params);

  const { data: comparisons, isLoading } = useQuery<AIComparisonItem[]>({
    queryKey: ["patient-ai-comparison", patientId],
    queryFn: () => api.getPatientAIComparison(patientId),
  });

  const { data: patient } = useQuery({
    queryKey: ["patient-profile", patientId],
    queryFn: () => api.getPatient(patientId),
  });

  if (isLoading || !comparisons) {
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
            href={`/patients/${patientId}/ai`}
            className="text-xs text-indigo-400 hover:underline flex items-center gap-1 mb-2"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Back to AI Health Summary
          </Link>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
                <GitCompare className="w-6 h-6" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white tracking-tight">
                  Cross-Hospital AI Intelligence & State Matrix
                </h1>
                <p className="text-xs text-slate-400">
                  Patient: {patient?.first_name} {patient?.last_name} ({patientId})
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Comparison Matrix Table */}
        <div className="bg-slate-900/60 border border-slate-800 rounded-xl overflow-hidden backdrop-blur-md">
          <div className="p-5 border-b border-slate-800">
            <h3 className="text-sm font-semibold text-white">
              Longitudinal Cross-Hospital Organ Comparison
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Automated comparison between earliest verified baseline scans and latest cross-hospital examinations
            </p>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="bg-slate-950/60 text-slate-400 border-b border-slate-800">
                  <th className="py-3.5 px-4 font-semibold">Tracked Anatomical Organ</th>
                  <th className="py-3.5 px-4 font-semibold">Historical Baseline</th>
                  <th className="py-3.5 px-4 font-semibold">Current State</th>
                  <th className="py-3.5 px-4 font-semibold">AI Classification</th>
                  <th className="py-3.5 px-4 font-semibold">Algorithmic Clinical Rationale</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {comparisons.map((c, idx) => {
                  const isUnchanged = c.classification === "UNCHANGED";
                  const isExpected = c.classification === "EXPECTED_CHANGE";
                  const isUnexpected = c.classification === "UNEXPECTED_CHANGE";
                  const isConflict = c.classification === "CONFLICT";

                  const badgeStyle = isUnchanged
                    ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                    : isExpected
                    ? "bg-blue-500/10 text-blue-400 border-blue-500/20"
                    : isUnexpected
                    ? "bg-rose-500/10 text-rose-400 border-rose-500/20 font-bold animate-pulse"
                    : "bg-amber-500/10 text-amber-400 border-amber-500/20";

                  return (
                    <tr key={idx} className="hover:bg-slate-800/30">
                      <td className="py-3.5 px-4 font-semibold text-white flex items-center gap-2">
                        <Activity className="w-3.5 h-3.5 text-indigo-400" />
                        {c.organ.replace(/_/g, " ")}
                      </td>
                      <td className="py-3.5 px-4 font-mono text-slate-300">
                        {c.historical_status}
                      </td>
                      <td className="py-3.5 px-4 font-mono font-semibold text-white">
                        {c.current_status}
                      </td>
                      <td className="py-3.5 px-4">
                        <span className={`text-[10px] px-2.5 py-1 rounded font-mono border ${badgeStyle}`}>
                          {c.classification}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 text-slate-300 max-w-md">
                        {c.reason}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
