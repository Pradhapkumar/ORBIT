"use client";

import React, { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import {
  Shield,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Clock,
  Hospital,
  Loader2,
  Info,
  ArrowLeft,
} from "lucide-react";
import Link from "next/link";

interface IntegrityPageProps {
  params: Promise<{ patientId: string }>;
}

const FINDING_CONFIG: Record<string, { icon: React.ElementType; color: string; label: string }> = {
  ORGAN_STATUS_CONFLICT:    { icon: XCircle,       color: "rose",   label: "Organ Status Conflict" },
  PROCEDURE_WITHOUT_CONSENT:{ icon: AlertTriangle, color: "orange", label: "Procedure Without Consent" },
  UNEXPLAINED_TEMPORAL_GAP: { icon: Clock,         color: "amber",  label: "Unexplained Temporal Gap" },
  DUPLICATE_ENCOUNTER:      { icon: Hospital,      color: "purple", label: "Duplicate Encounter" },
  IDENTITY_INCONSISTENCY:   { icon: XCircle,       color: "rose",   label: "Identity Inconsistency" },
};

export default function IntegrityCheckPage({ params }: IntegrityPageProps) {
  const { patientId } = React.use(params);

  const { data, isLoading, error } = useQuery({
    queryKey: ["integrity", patientId],
    queryFn: () => api.getIntegrityCheck(patientId),
  });

  if (isLoading) {
    return (
      <AppShell>
        <div className="flex items-center justify-center min-h-[400px] flex-col gap-4">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
          <p className="text-sm text-slate-400">Running cross-hospital integrity analysis...</p>
        </div>
      </AppShell>
    );
  }

  if (error || !data) {
    return (
      <AppShell>
        <div className="flex items-center justify-center min-h-[400px]">
          <p className="text-sm text-rose-400">Failed to load integrity check.</p>
        </div>
      </AppShell>
    );
  }

  const isClean = data.overall_integrity === "CLEAR";
  const isCritical = data.overall_integrity === "CRITICAL";

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <Link
            href={`/patients/${patientId}`}
            className="text-xs text-indigo-400 hover:underline flex items-center gap-1 mb-2"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Back to Patient
          </Link>
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className={`p-2 rounded-xl border ${
                isClean ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400" :
                isCritical ? "bg-rose-500/10 border-rose-500/30 text-rose-400" :
                "bg-amber-500/10 border-amber-500/30 text-amber-400"
              }`}>
                <Shield className="w-6 h-6" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white tracking-tight">
                  Cross-Hospital Integrity Report
                </h1>
                <p className="text-xs text-slate-400">
                  Patient <span className="font-mono text-slate-200">{patientId}</span> — Real-time multi-hospital data consistency analysis
                </p>
              </div>
            </div>
            <span className={`text-sm font-bold px-4 py-2 rounded-xl border ${
              isClean ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30" :
              isCritical ? "bg-rose-500/10 text-rose-400 border-rose-500/30" :
              "bg-amber-500/10 text-amber-400 border-amber-500/30"
            }`}>
              {data.overall_integrity}
            </span>
          </div>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { label: "Overall Status", value: data.overall_integrity, color: isClean ? "emerald" : isCritical ? "rose" : "amber" },
            { label: "Total Findings", value: data.total_findings, color: "slate" },
            { label: "Critical Issues", value: data.critical_count, color: "rose" },
            { label: "Warnings", value: data.warning_count, color: "amber" },
          ].map(({ label, value, color }) => (
            <div key={label} className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
              <p className={`text-2xl font-bold text-${color}-400`}>{value}</p>
              <p className="text-xs text-slate-400 mt-1">{label}</p>
            </div>
          ))}
        </div>

        {/* Summary */}
        <div className={`rounded-xl border p-4 ${
          isClean ? "bg-emerald-500/5 border-emerald-500/20" :
          isCritical ? "bg-rose-500/5 border-rose-500/20" :
          "bg-amber-500/5 border-amber-500/20"
        }`}>
          <div className="flex items-center gap-2 mb-2">
            {isClean ? <CheckCircle2 className="w-4 h-4 text-emerald-400" /> : <AlertTriangle className="w-4 h-4 text-rose-400" />}
            <span className="text-sm font-semibold text-white">Integrity Summary</span>
          </div>
          <p className="text-xs text-slate-300">{data.summary}</p>
        </div>

        {/* Findings */}
        {data.findings.length === 0 ? (
          <div className="text-center py-12 bg-slate-900/40 border border-slate-800 rounded-xl">
            <CheckCircle2 className="w-10 h-10 text-emerald-500 mx-auto mb-3" />
            <p className="text-slate-300 font-medium">No integrity issues found</p>
            <p className="text-xs text-slate-500 mt-1">
              All cross-hospital records for this patient are consistent.
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            <h2 className="text-sm font-semibold text-white">Detailed Findings ({data.total_findings})</h2>
            {data.findings.map((finding: any, idx: number) => {
              const cfg = FINDING_CONFIG[finding.finding_type] || {
                icon: Info, color: "slate", label: finding.finding_type
              };
              const Icon = cfg.icon;
              const colorMap: Record<string, string> = {
                rose: "border-rose-500/30 bg-rose-500/5 text-rose-400",
                orange: "border-orange-500/30 bg-orange-500/5 text-orange-400",
                amber: "border-amber-500/30 bg-amber-500/5 text-amber-400",
                purple: "border-purple-500/30 bg-purple-500/5 text-purple-400",
                slate: "border-slate-700 bg-slate-900/40 text-slate-400",
              };

              return (
                <div
                  key={idx}
                  className={`border rounded-xl p-4 ${colorMap[cfg.color] || colorMap.slate}`}
                >
                  <div className="flex items-start gap-3">
                    <div className={`p-1.5 rounded-lg flex-shrink-0 bg-${cfg.color}-500/10`}>
                      <Icon className="w-4 h-4" />
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="text-sm font-semibold text-white">{cfg.label}</span>
                        <span className={`text-xs px-2 py-0.5 rounded-full border font-mono ${
                          finding.severity === "CRITICAL" ? "bg-rose-500/10 border-rose-500/30 text-rose-400" :
                          "bg-amber-500/10 border-amber-500/30 text-amber-400"
                        }`}>
                          {finding.severity}
                        </span>
                        {finding.organ && (
                          <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 border border-slate-700 text-slate-300 font-mono">
                            {finding.organ.replace(/_/g, " ")}
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-slate-300 mt-2 leading-relaxed">{finding.description}</p>

                      {finding.hospitals && (
                        <div className="flex gap-2 mt-2 flex-wrap">
                          {finding.hospitals.map((h: string) => (
                            <span key={h} className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-mono border border-slate-700">
                              {h}
                            </span>
                          ))}
                        </div>
                      )}

                      {finding.gap_days && (
                        <p className="text-xs text-slate-400 mt-1">
                          <Clock className="w-3 h-3 inline mr-1" />
                          Gap: {finding.gap_days} days ({finding.status_from} → {finding.status_to})
                        </p>
                      )}

                      <div className="mt-3 p-2.5 rounded-lg bg-slate-950/60 border border-slate-700/50">
                        <p className="text-xs text-slate-400">
                          <span className="text-amber-400 font-semibold">Recommended Action: </span>
                          {finding.recommendation}
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </AppShell>
  );
}
