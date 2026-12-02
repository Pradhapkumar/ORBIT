"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";
import { RegulatoryDashboard, AnomalyCase } from "@/types";
import { formatDate } from "@/lib/utils";
import {
  Scale,
  ShieldAlert,
  AlertTriangle,
  FileCheck2,
  Users,
  Building2,
  ScrollText,
  CheckCircle2,
  ArrowRight,
  ExternalLink,
  Search,
  Eye
} from "lucide-react";

export default function RegulatoryPage() {
  const [selectedCase, setSelectedCase] = useState<AnomalyCase | null>(null);

  const { data: dashboard, isLoading } = useQuery<RegulatoryDashboard>({
    queryKey: ["regulatoryDashboard"],
    queryFn: () => api.getRegulatoryDashboard(),
  });

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-5">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-xs font-semibold uppercase tracking-wider text-amber-400">
                Regulatory Oversight
              </span>
              <span className="h-1 w-1 rounded-full bg-slate-600" />
              <span className="text-xs text-slate-400">NOTTO / State Health Compliance Monitor</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
              <Scale className="h-6 w-6 text-amber-400" />
              <span>Regulatory Compliance & Anomaly Dashboard</span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Automated cross-hospital timeline discrepancy auditing & human review workflows for unexplained organ changes.
            </p>
          </div>
        </div>

        {/* KPI Metrics */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5">
            <span className="text-xs font-medium text-slate-400">High-Risk Anomaly Cases</span>
            <p className="text-2xl font-bold text-rose-400 mt-2">
              {dashboard?.high_risk_anomalies_count ?? 1} Case
            </p>
            <p className="text-[11px] text-slate-500 mt-1">Requiring immediate human audit</p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5">
            <span className="text-xs font-medium text-slate-400">Pending Regulatory Reviews</span>
            <p className="text-2xl font-bold text-amber-400 mt-2">
              {dashboard?.pending_reviews_count ?? 1} Open
            </p>
            <p className="text-[11px] text-slate-500 mt-1">Assigned to compliance officer</p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5">
            <span className="text-xs font-medium text-slate-400">Connected Network Nodes</span>
            <p className="text-2xl font-bold text-white mt-2">
              {dashboard?.total_hospitals ?? 5} Hospitals
            </p>
            <p className="text-[11px] text-emerald-400 mt-1 flex items-center gap-1">
              <CheckCircle2 className="h-3 w-3" />
              <span>Full Ledger Consensus</span>
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5">
            <span className="text-xs font-medium text-slate-400">Audit Trail Integrity</span>
            <p className="text-2xl font-bold text-indigo-400 mt-2">
              {dashboard?.total_audit_events ?? 4} Verified
            </p>
            <p className="text-[11px] text-slate-500 mt-1">Tamper-evident log entries</p>
          </div>
        </div>

        {/* Anomaly Cases Table */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-white">Flagged Clinical Anomaly Cases</h2>
              <p className="text-xs text-slate-400">Discrepancies identified via AI longitudinal comparison</p>
            </div>
          </div>

          {isLoading ? (
            <div className="p-12 text-center">
              <div className="h-8 w-8 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent mx-auto mb-3" />
              <p className="text-xs text-slate-400">Evaluating compliance records...</p>
            </div>
          ) : dashboard?.recent_anomalies?.length === 0 ? (
            <div className="p-12 text-center rounded-2xl border border-slate-800 bg-slate-900/40">
              <CheckCircle2 className="h-8 w-8 text-emerald-500 mx-auto mb-2" />
              <p className="text-sm font-semibold text-white">No active anomalies detected</p>
              <p className="text-xs text-slate-400 mt-1">All cross-hospital records exhibit full clinical consistency.</p>
            </div>
          ) : (
            <div className="space-y-4">
              {dashboard?.recent_anomalies?.map((c) => (
                <div
                  key={c.id}
                  className="rounded-2xl border border-rose-500/40 bg-gradient-to-r from-rose-950/20 via-slate-900/60 to-slate-900/60 p-6 space-y-4 shadow-xl"
                >
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div className="flex items-center gap-3">
                      <div className="h-10 w-10 rounded-xl bg-rose-500/20 flex items-center justify-center text-rose-400 border border-rose-500/30 shrink-0">
                        <AlertTriangle className="h-5 w-5 animate-pulse" />
                      </div>
                      <div>
                        <div className="flex items-center gap-2">
                          <h3 className="font-bold text-white text-base">
                            Case #{c.id.slice(0, 8).toUpperCase()}: {c.organ.replace("_", " ")} Status Discrepancy
                          </h3>
                          <span className="text-[10px] font-bold px-2.5 py-0.5 rounded bg-rose-500/20 text-rose-300 border border-rose-500/30">
                            Risk Score: {c.risk_score}/100
                          </span>
                        </div>
                        <p className="text-xs text-slate-300 mt-0.5">
                          Patient: <strong className="text-white">{c.patient_name}</strong> ({c.patient_identifier})
                        </p>
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      <button
                        onClick={() => setSelectedCase(selectedCase?.id === c.id ? null : c)}
                        className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-750 text-xs font-semibold text-white flex items-center gap-1.5 transition-colors border border-slate-700"
                      >
                        <Eye className="h-3.5 w-3.5 text-indigo-400" />
                        <span>{selectedCase?.id === c.id ? "Hide Evidence" : "Review Evidence"}</span>
                      </button>
                      <Link
                        href={`/patients/${c.patient_identifier || c.patient_id}`}
                        className="px-3.5 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-xs font-semibold text-white flex items-center gap-1.5 transition-colors shadow-lg shadow-rose-600/20"
                      >
                        <span>Open Patient Profile</span>
                        <ArrowRight className="h-3.5 w-3.5" />
                      </Link>
                    </div>
                  </div>

                  {/* Reasons list */}
                  <div className="space-y-1.5 text-xs text-slate-300 pt-2 border-t border-slate-800/80">
                    <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-1">
                      Algorithmic Audit Findings:
                    </p>
                    {c.reasons.map((r, idx) => (
                      <div key={idx} className="flex items-start gap-2 text-rose-200">
                        <AlertTriangle className="h-3.5 w-3.5 text-rose-400 shrink-0 mt-0.5" />
                        <span>{r}</span>
                      </div>
                    ))}
                  </div>

                  {/* Evidence Drawer */}
                  {selectedCase?.id === c.id && (
                    <div className="rounded-xl border border-slate-800 bg-slate-950/80 p-4 space-y-3 animate-in fade-in duration-150">
                      <p className="text-xs font-bold text-white flex items-center gap-1.5">
                        <FileCheck2 className="h-4 w-4 text-indigo-400" />
                        <span>Evidence Records & Ledger Citations</span>
                      </p>
                      <div className="space-y-2">
                        {c.evidence_records?.map((ev) => (
                          <div
                            key={ev.id}
                            className="p-3 rounded-lg border border-slate-800 bg-slate-900/60 flex items-center justify-between text-xs"
                          >
                            <div className="space-y-0.5">
                              <span className="text-[10px] font-mono font-semibold text-slate-400 uppercase">
                                [{ev.evidence_type}] {ev.source_node && `• Node ${ev.source_node}`}
                              </span>
                              <p className="text-slate-200">{ev.description}</p>
                            </div>
                            <span
                              className={`text-[10px] font-semibold px-2 py-0.5 rounded border shrink-0 ${
                                ev.is_supporting
                                  ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                                  : "bg-rose-500/10 text-rose-400 border-rose-500/30"
                              }`}
                            >
                              {ev.is_supporting ? "Confirmed Scan" : "Missing Ledger Entry"}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}
