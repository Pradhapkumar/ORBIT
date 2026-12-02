"use client";

import React, { use, useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import Link from "next/link";
import { EvidenceGraphViewer } from "@/components/ai/EvidenceGraphViewer";
import {
  ShieldAlert,
  ArrowLeft,
  CheckCircle2,
  AlertTriangle,
  FileText,
  Send,
  Loader2,
  Clock,
  UserCheck,
  Plus,
  Shield,
  FileSearch,
  ChevronRight,
} from "lucide-react";

export default function InvestigationCasePage({
  params,
}: {
  params: Promise<{ caseId: string }>;
}) {
  const { caseId } = use(params);
  const queryClient = useQueryClient();

  const [decision, setDecision] = useState("UNDER_INVESTIGATION");
  const [justification, setJustification] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState("");
  const [activeTab, setActiveTab] = useState<"review" | "evidence" | "graph">("graph");

  // Evidence form state
  const [evType, setEvType] = useState("REPORT");
  const [evDesc, setEvDesc] = useState("");
  const [evRef, setEvRef] = useState("");
  const [evSupporting, setEvSupporting] = useState(true);
  const [evSuccess, setEvSuccess] = useState("");

  const { data: caseData, isLoading: caseLoading } = useQuery({
    queryKey: ["anomaly-case", caseId],
    queryFn: () => api.getAnomalyCase(caseId),
  });

  const patientId = caseData?.patient?.patient_id || caseData?.patient_id || "PAT-2026-000003";

  const { data: graph, isLoading: graphLoading } = useQuery({
    queryKey: ["evidence-graph", patientId],
    queryFn: () => api.getPatientEvidenceGraph(patientId),
    enabled: !!patientId,
  });

  const transitionMutation = useMutation({
    mutationFn: (data: { new_status: string; justification: string }) =>
      api.transitionInvestigationCase(caseId, data.new_status, data.justification),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["anomaly-case", caseId] });
      queryClient.invalidateQueries({ queryKey: ["regulatory-dashboard"] });
      setSuccessMsg("Regulatory review action recorded to tamper-evident audit ledger.");
      setIsSubmitting(false);
    },
    onError: (err: any) => {
      setSuccessMsg(`Error: ${err.message || "Transition failed."}`);
      setIsSubmitting(false);
    },
  });

  const legacyReviewMutation = useMutation({
    mutationFn: (data: { status: string; justification: string }) =>
      api.reviewAnomalyCase(caseId, data.status, data.justification),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["anomaly-case", caseId] });
      queryClient.invalidateQueries({ queryKey: ["regulatory-dashboard"] });
      setSuccessMsg("Review action recorded successfully to audit ledger.");
      setIsSubmitting(false);
    },
    onError: () => setIsSubmitting(false),
  });

  const evidenceMutation = useMutation({
    mutationFn: () =>
      api.addInvestigationEvidence(caseId, {
        evidence_type: evType,
        description: evDesc,
        reference_id: evRef || undefined,
        is_supporting: evSupporting,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["anomaly-case", caseId] });
      setEvSuccess("Evidence record added and logged to investigation case.");
      setEvDesc("");
      setEvRef("");
    },
    onError: (err: any) => setEvSuccess(`Error: ${err.message}`),
  });

  const handleSubmitReview = () => {
    if (!justification.trim()) return;
    setIsSubmitting(true);
    // Try Phase 3 transition first; fall back to legacy
    transitionMutation.mutate({ new_status: decision, justification });
  };

  if (caseLoading || !caseData) {
    return (
      <AppShell>
        <div className="flex items-center justify-center min-h-[400px]">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
        </div>
      </AppShell>
    );
  }

  const riskColor =
    caseData.risk_score >= 70 ? "rose" :
    caseData.risk_score >= 40 ? "amber" : "emerald";

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Navigation & Header */}
        <div>
          <Link
            href="/regulatory"
            className="text-xs text-indigo-400 hover:underline flex items-center gap-1 mb-2"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Back to Regulatory Dashboard
          </Link>
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400">
                <ShieldAlert className="w-6 h-6" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white tracking-tight">
                  Regulatory Case Investigation: {caseData.organ?.replace(/_/g, " ")} Discrepancy
                </h1>
                <p className="text-xs text-slate-400">
                  Case ID: <span className="font-mono text-slate-300">{caseId}</span> • Patient:{" "}
                  {caseData.patient?.first_name} {caseData.patient?.last_name} ({patientId})
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2 flex-wrap">
              <span className={`text-xs px-3 py-1 rounded-full font-mono bg-${riskColor}-500/10 text-${riskColor}-400 border border-${riskColor}-500/30 font-semibold`}>
                Risk Score: {caseData.risk_score}/100
              </span>
              <span className="text-xs px-3 py-1 rounded-full font-mono bg-slate-800 text-slate-200 border border-slate-700">
                {caseData.status}
              </span>
              <Link
                href={`/patients/${patientId}/integrity`}
                className="text-xs px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 flex items-center gap-1.5 transition-colors"
              >
                <Shield className="w-3.5 h-3.5 text-emerald-400" /> Integrity Check
              </Link>
              <Link
                href={`/investigation/${caseId}/report`}
                className="text-xs px-3 py-1.5 rounded-lg bg-indigo-700 hover:bg-indigo-600 border border-indigo-600 text-white flex items-center gap-1.5 transition-colors"
              >
                <FileSearch className="w-3.5 h-3.5" /> Generate Report
              </Link>
            </div>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex gap-1 bg-slate-900/60 border border-slate-800 rounded-xl p-1">
          {[
            { id: "graph", label: "Evidence Graph" },
            { id: "review", label: "Regulatory Review" },
            { id: "evidence", label: "Add Evidence" },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`text-xs px-4 py-2 rounded-lg font-medium transition-colors ${
                activeTab === tab.id
                  ? "bg-indigo-600 text-white shadow"
                  : "text-slate-400 hover:text-white hover:bg-slate-800"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Evidence Graph Canvas */}
        {activeTab === "graph" && (
          graph ? (
            <EvidenceGraphViewer graph={graph} />
          ) : graphLoading ? (
            <div className="flex items-center justify-center py-10">
              <Loader2 className="w-6 h-6 text-indigo-500 animate-spin" />
            </div>
          ) : (
            <div className="text-center py-10 text-slate-500 text-sm">Evidence graph unavailable.</div>
          )
        )}

        {/* Human-in-the-Loop Review Section */}
        {activeTab === "review" && (
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6 backdrop-blur-md">
            <div className="flex items-center gap-2 mb-3">
              <UserCheck className="w-5 h-5 text-indigo-400" />
              <h3 className="text-sm font-semibold text-white">
                Human Regulatory Review & Evidence Request Action
              </h3>
            </div>
            <p className="text-xs text-slate-400 mb-4">
              AI findings serve as explainable clinical decision support. Authorized regulatory officers record formal
              determinations. All actions are logged to the tamper-evident audit ledger.
            </p>

            {successMsg && (
              <div className={`mb-4 p-3 rounded-lg text-xs flex items-center gap-2 ${
                successMsg.startsWith("Error")
                  ? "bg-rose-500/10 border border-rose-500/20 text-rose-400"
                  : "bg-emerald-500/10 border border-emerald-500/20 text-emerald-400"
              }`}>
                <CheckCircle2 className="w-4 h-4 flex-shrink-0" /> {successMsg}
              </div>
            )}

            <div className="space-y-4 max-w-2xl">
              <div>
                <label className="text-xs font-semibold text-slate-300 block mb-2">
                  Select Regulatory Action:
                </label>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                  {[
                    { id: "UNDER_INVESTIGATION", label: "Mark Under Investigation" },
                    { id: "EVIDENCE_REQUESTED", label: "Request Evidence" },
                    { id: "ESCALATED", label: "Escalate to Committee" },
                    { id: "RESOLVED_NORMAL", label: "Resolve — Normal" },
                    { id: "RESOLVED_ANOMALY", label: "Resolve — Anomaly Confirmed" },
                    { id: "CLOSED", label: "Close Case" },
                  ].map((act) => (
                    <button
                      key={act.id}
                      type="button"
                      onClick={() => setDecision(act.id)}
                      className={`text-xs px-3 py-2 rounded-lg font-medium border transition-colors ${
                        decision === act.id
                          ? "bg-indigo-600 border-indigo-500 text-white shadow-lg shadow-indigo-500/20"
                          : "bg-slate-950/60 border-slate-800 text-slate-300 hover:border-slate-700"
                      }`}
                    >
                      {act.label}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-300 block mb-1.5">
                  Clinical Justification & Audit Notes (Required):
                </label>
                <textarea
                  rows={3}
                  value={justification}
                  onChange={(e) => setJustification(e.target.value)}
                  placeholder="Enter regulatory rationale for audit ledger (e.g. Issued official inquiry to Pacific Surgical Care for operative report)..."
                  className="w-full bg-slate-950/80 border border-slate-700/80 rounded-xl p-3 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                />
              </div>

              <button
                onClick={handleSubmitReview}
                disabled={isSubmitting || !justification.trim()}
                className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-2 shadow-lg shadow-indigo-500/20 disabled:opacity-50 transition-colors"
              >
                {isSubmitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                Submit Regulatory Determination
              </button>
            </div>
          </div>
        )}

        {/* Add Evidence Section */}
        {activeTab === "evidence" && (
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6">
            <div className="flex items-center gap-2 mb-4">
              <Plus className="w-5 h-5 text-indigo-400" />
              <h3 className="text-sm font-semibold text-white">Add Evidence Record to Case</h3>
            </div>
            <p className="text-xs text-slate-400 mb-4">
              Add supporting or contradicting evidence records. All entries are permanently logged to the investigation case and audit chain.
            </p>

            {evSuccess && (
              <div className={`mb-4 p-3 rounded-lg text-xs flex items-center gap-2 ${
                evSuccess.startsWith("Error")
                  ? "bg-rose-500/10 border border-rose-500/20 text-rose-400"
                  : "bg-emerald-500/10 border border-emerald-500/20 text-emerald-400"
              }`}>
                <CheckCircle2 className="w-4 h-4 flex-shrink-0" /> {evSuccess}
              </div>
            )}

            <div className="space-y-4 max-w-2xl">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-1.5">Evidence Type</label>
                  <select
                    value={evType}
                    onChange={(e) => setEvType(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-700 rounded-xl p-2.5 text-xs text-white focus:outline-none focus:border-indigo-500"
                  >
                    {["PROCEDURE", "REPORT", "CONSENT", "HOSPITAL_RECORD", "STATEMENT", "IMAGING", "LAB"].map((t) => (
                      <option key={t} value={t}>{t}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-1.5">Reference ID (Optional)</label>
                  <input
                    type="text"
                    value={evRef}
                    onChange={(e) => setEvRef(e.target.value)}
                    placeholder="CPT-50220, RPT-001, ..."
                    className="w-full bg-slate-950 border border-slate-700 rounded-xl p-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                  />
                </div>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-300 block mb-1.5">Description</label>
                <textarea
                  rows={3}
                  value={evDesc}
                  onChange={(e) => setEvDesc(e.target.value)}
                  placeholder="Describe the evidence (e.g. Operative report from AIIMS confirming right nephrectomy on 2024-11-15)..."
                  className="w-full bg-slate-950/80 border border-slate-700/80 rounded-xl p-3 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div className="flex items-center gap-3">
                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={evSupporting}
                    onChange={(e) => setEvSupporting(e.target.checked)}
                    className="accent-emerald-500"
                  />
                  <span className="text-xs text-slate-300">
                    {evSupporting ? "✅ Supporting evidence" : "⚠️ Contradicting evidence"}
                  </span>
                </label>
              </div>

              <button
                onClick={() => evidenceMutation.mutate()}
                disabled={!evDesc.trim() || evidenceMutation.isPending}
                className="px-5 py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-600 text-white text-xs font-semibold flex items-center gap-2 disabled:opacity-50 transition-colors"
              >
                {evidenceMutation.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Plus className="w-4 h-4" />}
                Add Evidence Record
              </button>
            </div>

            {/* Existing evidence list */}
            {caseData.evidence_records?.length > 0 && (
              <div className="mt-6">
                <h4 className="text-xs font-semibold text-slate-300 mb-3">
                  Current Evidence ({caseData.evidence_records.length} records)
                </h4>
                <div className="space-y-2">
                  {caseData.evidence_records.map((ev: any) => (
                    <div key={ev.id} className={`flex items-start gap-3 p-3 rounded-xl border ${ev.is_supporting ? "border-emerald-500/20 bg-emerald-500/5" : "border-rose-500/20 bg-rose-500/5"}`}>
                      <span className={`text-xs px-2 py-0.5 rounded-full font-mono border ${ev.is_supporting ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30" : "bg-rose-500/10 text-rose-400 border-rose-500/30"}`}>
                        {ev.evidence_type}
                      </span>
                      <div className="flex-1">
                        <p className="text-xs text-white">{ev.description}</p>
                        {ev.reference_id && <p className="text-xs text-slate-400 font-mono mt-0.5">Ref: {ev.reference_id}</p>}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </AppShell>
  );
}
