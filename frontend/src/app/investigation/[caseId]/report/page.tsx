"use client";

import React, { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import {
  ShieldCheck,
  Loader2,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Clock,
  ArrowLeft,
  Download,
  FileText,
  User,
  Activity,
  Hash,
} from "lucide-react";
import Link from "next/link";

interface ReportPageProps {
  params: Promise<{ caseId: string }>;
}

export default function InvestigationReportPage({ params }: ReportPageProps) {
  const { caseId } = React.use(params);
  const [activeTab, setActiveTab] = useState<"overview" | "evidence" | "integrity" | "audit" | "markdown">("overview");

  const { data: report, isLoading, error } = useQuery({
    queryKey: ["investigation-report", caseId],
    queryFn: () => api.getInvestigationReport(caseId),
  });

  if (isLoading) {
    return (
      <AppShell>
        <div className="flex items-center justify-center min-h-[400px] flex-col gap-4">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
          <p className="text-sm text-slate-400">Generating regulatory investigation report...</p>
          <p className="text-xs text-slate-500">Running AI analysis, cross-hospital integrity check & audit review</p>
        </div>
      </AppShell>
    );
  }

  if (error || !report) {
    return (
      <AppShell>
        <div className="flex items-center justify-center min-h-[400px]">
          <p className="text-sm text-rose-400">Failed to generate investigation report.</p>
        </div>
      </AppShell>
    );
  }

  const tabs = [
    { id: "overview", label: "Overview" },
    { id: "evidence", label: "Evidence Timeline" },
    { id: "integrity", label: "Integrity" },
    { id: "audit", label: "Audit Trail" },
    { id: "markdown", label: "Export" },
  ] as const;

  const riskColor =
    report.risk_category === "HIGH_RISK" ? "rose" :
    report.risk_category === "REVIEW_REQUIRED" ? "amber" : "emerald";

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <Link
            href={`/investigation/${caseId}`}
            className="text-xs text-indigo-400 hover:underline flex items-center gap-1 mb-2"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Back to Investigation Case
          </Link>
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
                <FileText className="w-6 h-6" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white tracking-tight">
                  Regulatory Investigation Report
                </h1>
                <p className="text-xs text-slate-400 font-mono">
                  {report.report_id} • Generated {new Date(report.generated_at).toLocaleString()}
                </p>
              </div>
            </div>
            <button
              onClick={() => {
                const blob = new Blob([report.markdown], { type: "text/markdown" });
                const url = URL.createObjectURL(blob);
                const a = document.createElement("a");
                a.href = url;
                a.download = `${report.report_id}.md`;
                a.click();
                URL.revokeObjectURL(url);
              }}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-white text-xs font-medium flex items-center gap-2 transition-colors"
            >
              <Download className="w-4 h-4" />
              Export Markdown
            </button>
          </div>
        </div>

        {/* Risk Banner */}
        <div className={`rounded-xl border p-5 bg-${riskColor}-500/5 border-${riskColor}-500/20`}>
          <div className="flex items-center justify-between flex-wrap gap-4">
            <div>
              <p className={`text-3xl font-bold text-${riskColor}-400`}>{report.risk_score}/100</p>
              <p className="text-xs text-slate-400 mt-1">Anomaly Risk Score</p>
            </div>
            <div className="text-right">
              <span className={`text-sm font-bold px-4 py-2 rounded-xl bg-${riskColor}-500/10 border border-${riskColor}-500/30 text-${riskColor}-400`}>
                {report.risk_category?.replace(/_/g, " ")}
              </span>
              <p className="text-xs text-slate-400 mt-2">Patient: <span className="text-white font-mono">{report.patient_name}</span> ({report.patient_id})</p>
              <p className="text-xs text-slate-400">Organ: <span className="text-white font-semibold">{report.organ}</span></p>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex gap-1 bg-slate-900/60 border border-slate-800 rounded-xl p-1 overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`text-xs px-4 py-2 rounded-lg font-medium whitespace-nowrap transition-colors ${
                activeTab === tab.id
                  ? "bg-indigo-600 text-white shadow"
                  : "text-slate-400 hover:text-white hover:bg-slate-800"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        {activeTab === "overview" && (
          <div className="space-y-4">
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
                <Activity className="w-4 h-4 text-indigo-400" /> Executive Summary
              </h3>
              <pre className="text-xs text-slate-300 whitespace-pre-wrap leading-relaxed font-sans">{report.executive_summary}</pre>
            </div>

            {/* Risk Breakdown */}
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-indigo-400" /> AI Risk Breakdown
              </h3>
              <div className="space-y-2">
                {(report.risk_breakdown?.contributing_factors || []).map((factor: any, i: number) => (
                  <div key={i} className="flex items-center gap-3">
                    <span className="text-xs font-mono text-emerald-400 w-10 text-right">+{factor.weight}</span>
                    <div className="flex-1">
                      <div className="flex items-center justify-between mb-0.5">
                        <span className="text-xs font-medium text-white">{factor.factor}</span>
                        <span className="text-xs text-slate-400">{factor.description}</span>
                      </div>
                      <div className="h-1.5 bg-slate-800 rounded-full overflow-hidden">
                        <div
                          className={`h-full bg-${riskColor}-500 rounded-full transition-all`}
                          style={{ width: `${(factor.weight / 30) * 100}%` }}
                        />
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {report.risk_breakdown?.evidence_missing?.length > 0 && (
                <div className="mt-4 p-3 rounded-lg bg-rose-500/5 border border-rose-500/20">
                  <p className="text-xs font-semibold text-rose-400 mb-2">Missing Evidence</p>
                  {report.risk_breakdown.evidence_missing.map((m: string, i: number) => (
                    <p key={i} className="text-xs text-slate-300">⚠️ {m}</p>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === "evidence" && (
          <div className="space-y-3">
            {report.evidence_timeline.length === 0 ? (
              <div className="text-center py-10 text-slate-500 text-sm">No evidence records attached to this case.</div>
            ) : (
              report.evidence_timeline.map((ev: any) => (
                <div key={ev.seq} className={`border rounded-xl p-4 ${ev.is_supporting ? "border-emerald-500/20 bg-emerald-500/5" : "border-rose-500/20 bg-rose-500/5"}`}>
                  <div className="flex items-start gap-3">
                    <span className={`text-lg font-bold ${ev.is_supporting ? "text-emerald-400" : "text-rose-400"}`}>{ev.seq}.</span>
                    <div className="flex-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 border border-slate-700 text-slate-300 font-mono">{ev.evidence_type}</span>
                        <span className="text-xs text-slate-400">{ev.status_indicator}</span>
                      </div>
                      <p className="text-sm text-white mt-1">{ev.description}</p>
                      {ev.reference_id && <p className="text-xs text-slate-400 mt-1 font-mono">Ref: {ev.reference_id}</p>}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === "integrity" && (
          <div className="space-y-4">
            <div className={`rounded-xl border p-4 ${
              report.integrity_section?.overall_integrity === "CLEAR" ? "border-emerald-500/20 bg-emerald-500/5" :
              report.integrity_section?.overall_integrity === "CRITICAL" ? "border-rose-500/20 bg-rose-500/5" :
              "border-amber-500/20 bg-amber-500/5"
            }`}>
              <p className="text-xs text-slate-300">{report.integrity_section?.summary || "Integrity check not available."}</p>
            </div>
            {(report.integrity_section?.findings || []).map((f: any, i: number) => (
              <div key={i} className="border border-slate-800 rounded-xl p-4 bg-slate-900/40">
                <div className="flex items-center gap-2 mb-2">
                  <span className={`text-xs px-2 py-0.5 rounded-full font-mono border ${f.severity === "CRITICAL" ? "bg-rose-500/10 text-rose-400 border-rose-500/30" : "bg-amber-500/10 text-amber-400 border-amber-500/30"}`}>{f.severity}</span>
                  <span className="text-sm font-semibold text-white">{f.finding_type?.replace(/_/g, " ")}</span>
                </div>
                <p className="text-xs text-slate-300">{f.description}</p>
                <p className="text-xs text-amber-400 mt-2">↳ {f.recommendation}</p>
              </div>
            ))}
          </div>
        )}

        {activeTab === "audit" && (
          <div className="space-y-2">
            {report.audit_excerpt.length === 0 ? (
              <div className="text-center py-10 text-slate-500 text-sm">No audit trail entries found.</div>
            ) : (
              report.audit_excerpt.map((entry: any, i: number) => (
                <div key={i} className="flex items-start gap-3 p-3 border border-slate-800 rounded-xl bg-slate-900/40">
                  <Clock className="w-4 h-4 text-slate-500 flex-shrink-0 mt-0.5" />
                  <div>
                    <p className="text-xs font-mono text-slate-400">{entry.timestamp?.slice(0, 19)?.replace("T", " ")} UTC</p>
                    <p className="text-xs font-semibold text-white mt-0.5">{entry.action}</p>
                    <p className="text-xs text-slate-400">by <span className="text-slate-200">{entry.actor}</span> ({entry.actor_role})</p>
                    {entry.reason && <p className="text-xs text-slate-500 mt-1 italic">{entry.reason}</p>}
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === "markdown" && (
          <div>
            <div className="bg-slate-950 border border-slate-800 rounded-xl p-5 overflow-x-auto">
              <pre className="text-xs text-slate-300 whitespace-pre-wrap font-mono leading-relaxed">{report.markdown}</pre>
            </div>
            <p className="text-xs text-slate-500 mt-3 italic text-center">{report.disclaimer}</p>
          </div>
        )}
      </div>
    </AppShell>
  );
}
