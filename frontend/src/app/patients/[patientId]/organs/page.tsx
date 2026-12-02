"use client";

import React, { use, useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";
import { OrganCard } from "@/types";
import { getOrganStatusBadge, formatDate } from "@/lib/utils";
import {
  HeartPulse,
  ChevronRight,
  ShieldCheck,
  AlertTriangle,
  Building2,
  Clock,
  ArrowRight,
  FileText,
  Scissors,
  CheckCircle2,
  HelpCircle,
  Sparkles
} from "lucide-react";

export default function PatientOrgansPage({ params }: { params: Promise<{ patientId: string }> }) {
  const resolvedParams = use(params);
  const patientId = decodeURIComponent(resolvedParams.patientId);

  const [selectedOrgan, setSelectedOrgan] = useState<string | null>(null);

  const { data: patient } = useQuery({
    queryKey: ["patient", patientId],
    queryFn: () => api.getPatient(patientId),
  });

  const { data: organCards, isLoading } = useQuery<OrganCard[]>({
    queryKey: ["organCards", patientId],
    queryFn: () => api.getPatientOrganStatus(patientId),
  });

  const isCoreAnomalyPatient = patientId.includes("000003") || patient?.risk_status === "HIGH_RISK";

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Breadcrumb & Navigation */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-5">
          <div>
            <div className="flex items-center gap-2 text-xs text-slate-500 mb-1">
              <Link href="/patients" className="hover:text-slate-300 transition-colors">
                Patients
              </Link>
              <ChevronRight className="h-3.5 w-3.5" />
              <Link href={`/patients/${patientId}`} className="hover:text-slate-300 transition-colors font-mono">
                {patientId}
              </Link>
              <ChevronRight className="h-3.5 w-3.5" />
              <span className="text-slate-300">Organ Traceability</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2.5">
              <span>Organ Health & Traceability Matrix</span>
              {patient && (
                <span className="text-sm font-normal text-slate-400">
                  — {patient.first_name} {patient.last_name}
                </span>
              )}
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Cryptographically verified cross-hospital organ continuity ledger.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Link
              href={`/patients/${patientId}/timeline`}
              className="px-3.5 py-2 rounded-xl bg-slate-900 border border-slate-800 hover:border-indigo-500/30 text-xs font-semibold text-indigo-400 hover:text-indigo-300 transition-colors flex items-center gap-1.5"
            >
              <Clock className="h-4 w-4" />
              <span>Switch to Timeline</span>
            </Link>
          </div>
        </div>

        {/* Explainable Anomaly Alert if Anomaly Scenario */}
        {isCoreAnomalyPatient && (
          <div className="rounded-2xl border border-rose-500/40 bg-gradient-to-r from-rose-950/30 via-slate-900/80 to-slate-900/80 p-6 backdrop-blur-md space-y-4 shadow-xl">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-xl bg-rose-500/20 flex items-center justify-center text-rose-400 border border-rose-500/30 shrink-0">
                <AlertTriangle className="h-5 w-5 animate-pulse" />
              </div>
              <div>
                <h3 className="text-base font-bold text-white flex items-center gap-2">
                  <span>High-Risk Traceability Discrepancy: Right Kidney</span>
                  <span className="text-xs px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 border border-rose-500/30 font-semibold uppercase">
                    Review Required
                  </span>
                </h3>
                <p className="text-xs text-rose-200 mt-0.5">
                  AI & Rules Engine detected unexplained organ status transition without surgical authorization.
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2 border-t border-rose-900/40 text-xs">
              <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                <p className="text-[11px] font-semibold text-emerald-400 flex items-center gap-1">
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  <span>2024 & 2025 Baseline</span>
                </p>
                <p className="text-slate-300 mt-1">Right Kidney verified <strong>PRESENT</strong> on CT & Ultrasound scans at Metro Health & St. Jude.</p>
              </div>

              <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                <p className="text-[11px] font-semibold text-rose-400 flex items-center gap-1">
                  <AlertTriangle className="h-3.5 w-3.5" />
                  <span>2026 Transition</span>
                </p>
                <p className="text-slate-300 mt-1">Emergency CT at Pacific Surgical Care noted right kidney <strong>ABSENT</strong> with empty fossa.</p>
              </div>

              <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                <p className="text-[11px] font-semibold text-amber-400 flex items-center gap-1">
                  <AlertTriangle className="h-3.5 w-3.5" />
                  <span>Missing Evidence</span>
                </p>
                <p className="text-slate-300 mt-1">Zero matching surgical procedure CPT codes, post-op notes, or excision consents found on ledger.</p>
              </div>
            </div>
          </div>
        )}

        {/* Organ Cards Grid */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-white">Major Tracked Organs</h2>
            <span className="text-xs text-slate-400">Select any organ to view complete verification ledger</span>
          </div>

          {isLoading ? (
            <div className="p-12 text-center">
              <div className="h-8 w-8 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent mx-auto mb-3" />
              <p className="text-xs text-slate-400">Verifying organ records...</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {organCards?.map((card) => {
                const badge = getOrganStatusBadge(card.current_status);
                const isSelected = selectedOrgan === card.organ;
                const isCardAnomaly = card.current_status === "ABSENT" && !card.history.some((h) => h.source_description.toLowerCase().includes("nephrectomy") || h.source_description.toLowerCase().includes("procedure"));

                return (
                  <div
                    key={card.organ}
                    onClick={() => setSelectedOrgan(card.organ === selectedOrgan ? null : card.organ)}
                    className={`cursor-pointer rounded-2xl border p-5 transition-all relative flex flex-col justify-between ${
                      isSelected
                        ? "border-indigo-500 bg-slate-900 shadow-xl ring-1 ring-indigo-500"
                        : isCardAnomaly
                        ? "border-rose-500/40 bg-rose-950/10 hover:border-rose-500/80"
                        : "border-slate-800 bg-slate-900/40 hover:border-slate-700 hover:bg-slate-900/70"
                    }`}
                  >
                    <div>
                      <div className="flex items-center justify-between mb-3">
                        <div className="flex items-center gap-2">
                          <HeartPulse
                            className={`h-5 w-5 ${
                              card.current_status === "PRESENT"
                                ? "text-emerald-400"
                                : card.current_status === "ABSENT"
                                ? "text-rose-400"
                                : "text-amber-400"
                            }`}
                          />
                          <span className="font-bold text-sm text-white">
                            {card.organ.replace("_", " ")}
                          </span>
                        </div>
                      </div>

                      <div className="mb-3">
                        <span
                          className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-semibold border ${badge.className}`}
                        >
                          <span>{badge.label}</span>
                        </span>
                      </div>

                      <div className="space-y-1 text-xs text-slate-400">
                        <p className="flex items-center justify-between">
                          <span>Last Verified:</span>
                          <strong className="text-slate-200">{formatDate(card.last_verified_date)}</strong>
                        </p>
                        {card.last_hospital_name && (
                          <p className="flex items-center justify-between">
                            <span>Reporting Node:</span>
                            <span className="text-slate-300 truncate max-w-[130px]">{card.last_hospital_name}</span>
                          </p>
                        )}
                        <p className="flex items-center justify-between">
                          <span>Audit Records:</span>
                          <span className="font-mono text-slate-300">{card.history?.length || 0} entries</span>
                        </p>
                      </div>
                    </div>

                    <div className="mt-4 pt-3 border-t border-slate-800 flex items-center justify-between text-[11px] font-semibold text-indigo-400">
                      <span>{isSelected ? "Hide Ledger History" : "Inspect History"}</span>
                      <ArrowRight className={`h-3 w-3 transition-transform ${isSelected ? "rotate-90" : ""}`} />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Selected Organ History Drawer / Panel */}
        {selectedOrgan && (
          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 space-y-4 animate-in fade-in slide-in-from-top-4 duration-200">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center gap-2">
                <HeartPulse className="h-5 w-5 text-indigo-400" />
                <h3 className="font-bold text-base text-white">
                  Verification History: {selectedOrgan.replace("_", " ")}
                </h3>
              </div>
              <button
                onClick={() => setSelectedOrgan(null)}
                className="text-xs text-slate-400 hover:text-white"
              >
                Close Panel
              </button>
            </div>

            {(() => {
              const activeCard = organCards?.find((c) => c.organ === selectedOrgan);
              if (!activeCard || !activeCard.history?.length) {
                return (
                  <p className="text-xs text-slate-500 py-4">No historical state entries logged for this organ.</p>
                );
              }
              return (
                <div className="space-y-3">
                  {activeCard.history.map((hist, idx) => (
                    <div
                      key={hist.id || idx}
                      className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs"
                    >
                      <div className="space-y-1">
                        <div className="flex items-center gap-2">
                          <span
                            className={`px-2 py-0.5 rounded text-[10px] font-semibold border ${getOrganStatusBadge(
                              hist.status
                            ).className}`}
                          >
                            {hist.status}
                          </span>
                          <span className="font-medium text-slate-200">{hist.source_description}</span>
                        </div>
                        {hist.notes && (
                          <p className="text-slate-400 text-[11px] italic">&quot;{hist.notes}&quot;</p>
                        )}
                      </div>

                      <div className="flex items-center gap-4 text-slate-400 text-[11px] font-mono shrink-0">
                        <div className="flex items-center gap-1">
                          <Building2 className="h-3.5 w-3.5 text-slate-500" />
                          <span>{hist.hospital_code}</span>
                        </div>
                        <span>{formatDate(hist.event_date)}</span>
                      </div>
                    </div>
                  ))}
                </div>
              );
            })()}
          </div>
        )}
      </div>
    </AppShell>
  );
}
