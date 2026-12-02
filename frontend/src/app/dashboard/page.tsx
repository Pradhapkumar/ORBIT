"use client";

import React from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { useAuth } from "@/lib/auth";
import { api } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";
import {
  Users,
  Building2,
  Activity,
  ShieldCheck,
  AlertTriangle,
  ArrowRight,
  FileCheck2,
  CheckCircle2,
  Clock,
  Sparkles,
  Search,
  ExternalLink
} from "lucide-react";

export default function DashboardPage() {
  const { user } = useAuth();

  const { data: patients, isLoading: loadingPatients } = useQuery({
    queryKey: ["patients"],
    queryFn: () => api.getPatients(),
  });

  const { data: hospitals } = useQuery({
    queryKey: ["hospitals"],
    queryFn: () => api.getHospitals(),
  });

  const { data: consents } = useQuery({
    queryKey: ["consents"],
    queryFn: () => api.getConsents(),
  });

  const { data: regData } = useQuery({
    queryKey: ["regulatoryDashboard"],
    queryFn: () => api.getRegulatoryDashboard(),
    enabled: user?.role_name === "REGULATOR" || user?.role_name === "SYSTEM_ADMIN",
  });

  const totalPatients = patients?.length || 20;
  const totalHospitals = hospitals?.length || 5;
  const activeConsents = consents?.filter((c) => c.status === "GRANTED")?.length || 20;

  return (
    <AppShell>
      <div className="space-y-8">
        {/* Welcome Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-6">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-xs font-semibold uppercase tracking-wider text-indigo-400">
                Connected Healthcare Ledger
              </span>
              <span className="h-1 w-1 rounded-full bg-slate-600" />
              <span className="text-xs text-slate-400 capitalize">{user?.role_name?.toLowerCase()} Workspace</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-white">
              Welcome back, {user?.full_name || "Doctor"}
            </h1>
            <p className="text-xs sm:text-sm text-slate-400 mt-1">
              ORBIT provides real-time cross-hospital patient history continuity and longitudinal organ health traceability.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <Link
              href="/patients"
              className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 font-semibold text-xs text-white transition-all shadow-lg shadow-indigo-600/20 flex items-center gap-2"
            >
              <Search className="h-3.5 w-3.5" />
              <span>Search Patient Ledger</span>
            </Link>
          </div>
        </div>

        {/* Metric Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5 backdrop-blur-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">Connected Hospitals</span>
              <div className="h-8 w-8 rounded-lg bg-indigo-500/10 flex items-center justify-center text-indigo-400">
                <Building2 className="h-4 w-4" />
              </div>
            </div>
            <p className="text-2xl font-bold text-white mt-2">{totalHospitals}</p>
            <p className="text-[11px] text-emerald-400 mt-1 flex items-center gap-1">
              <CheckCircle2 className="h-3 w-3" />
              <span>100% Interoperability Active</span>
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5 backdrop-blur-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">Synthesized Patients</span>
              <div className="h-8 w-8 rounded-lg bg-cyan-500/10 flex items-center justify-center text-cyan-400">
                <Users className="h-4 w-4" />
              </div>
            </div>
            <p className="text-2xl font-bold text-white mt-2">{totalPatients}</p>
            <p className="text-[11px] text-slate-400 mt-1">Multi-year longitudinal records</p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5 backdrop-blur-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">Active Consents</span>
              <div className="h-8 w-8 rounded-lg bg-emerald-500/10 flex items-center justify-center text-emerald-400">
                <FileCheck2 className="h-4 w-4" />
              </div>
            </div>
            <p className="text-2xl font-bold text-white mt-2">{activeConsents}</p>
            <p className="text-[11px] text-slate-400 mt-1">FHIR-compliant authorizations</p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5 backdrop-blur-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">Traceability Anomalies</span>
              <div className="h-8 w-8 rounded-lg bg-rose-500/10 flex items-center justify-center text-rose-400">
                <AlertTriangle className="h-4 w-4" />
              </div>
            </div>
            <p className="text-2xl font-bold text-rose-400 mt-2">
              {regData?.high_risk_anomalies_count ?? 1} Case
            </p>
            <p className="text-[11px] text-slate-400 mt-1">Pending regulatory review</p>
          </div>
        </div>

        {/* 3 Core Hackathon Scenarios Spotlight */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-amber-400" />
              <h2 className="text-base font-bold text-white">Target Evaluation Scenarios</h2>
            </div>
            <span className="text-xs text-slate-400">Demonstrating AI Timeline Continuity</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {/* Scenario 1 */}
            <div className="rounded-2xl border border-emerald-500/30 bg-gradient-to-b from-emerald-950/20 to-slate-900/60 p-5 flex flex-col justify-between hover:border-emerald-500/60 transition-all">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                    Scenario 1 • Normal
                  </span>
                  <span className="text-xs font-mono text-slate-400">PAT-1001</span>
                </div>
                <h3 className="font-bold text-white text-base">Sarah Jenkins</h3>
                <p className="text-xs text-slate-300 mt-1 leading-relaxed">
                  Continuous 2024–2026 longitudinal history across 3 hospitals (Metro Health, St. Jude, Apex Labs).
                </p>
                <div className="mt-4 space-y-1.5 text-xs text-slate-400">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                    <span>2024 CT: Bilateral kidneys present</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                    <span>2025 Ultrasound: Normal renal size</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                    <span>2026 Labs: Serum creatinine stable</span>
                  </div>
                </div>
              </div>
              <div className="mt-6 pt-4 border-t border-slate-800">
                <Link
                  href="/patients/PAT-2026-000001"
                  className="w-full py-2 px-3 rounded-xl bg-slate-800/80 hover:bg-slate-700 text-xs font-semibold text-white flex items-center justify-center gap-2 transition-colors"
                >
                  <span>Inspect Timeline & Organs</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            </div>

            {/* Scenario 2 */}
            <div className="rounded-2xl border border-cyan-500/30 bg-gradient-to-b from-cyan-950/20 to-slate-900/60 p-5 flex flex-col justify-between hover:border-cyan-500/60 transition-all">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
                    Scenario 2 • Verified
                  </span>
                  <span className="text-xs font-mono text-slate-400">PAT-1002</span>
                </div>
                <h3 className="font-bold text-white text-base">Michael Vance</h3>
                <p className="text-xs text-slate-300 mt-1 leading-relaxed">
                  Legitimate organ status change from PRESENT to ABSENT backed by verified surgical procedure.
                </p>
                <div className="mt-4 space-y-1.5 text-xs text-slate-400">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-3.5 w-3.5 text-cyan-400 shrink-0" />
                    <span>2024: Renal cell carcinoma diagnosed</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-3.5 w-3.5 text-cyan-400 shrink-0" />
                    <span>2025: Radical Nephrectomy (CPT 50220)</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-3.5 w-3.5 text-cyan-400 shrink-0" />
                    <span>Signed surgical consent & post-op CT</span>
                  </div>
                </div>
              </div>
              <div className="mt-6 pt-4 border-t border-slate-800">
                <Link
                  href="/patients/PAT-2026-000002"
                  className="w-full py-2 px-3 rounded-xl bg-slate-800/80 hover:bg-slate-700 text-xs font-semibold text-white flex items-center justify-center gap-2 transition-colors"
                >
                  <span>Inspect Timeline & Organs</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            </div>

            {/* Scenario 3 */}
            <div className="rounded-2xl border border-rose-500/40 bg-gradient-to-b from-rose-950/20 to-slate-900/60 p-5 flex flex-col justify-between hover:border-rose-500/70 transition-all shadow-lg shadow-rose-950/20">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-rose-500/15 text-rose-400 border border-rose-500/30 animate-pulse">
                    Scenario 3 • Anomaly
                  </span>
                  <span className="text-xs font-mono text-slate-400">PAT-1003</span>
                </div>
                <h3 className="font-bold text-white text-base">David Miller</h3>
                <p className="text-xs text-rose-200 mt-1 leading-relaxed font-medium">
                  Unexplained organ status anomaly detected: Right Kidney PRESENT in 2024/2025, but ABSENT in 2026.
                </p>
                <div className="mt-4 space-y-1.5 text-xs text-slate-400">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                    <span>2024/2025: Both kidneys intact on CT</span>
                  </div>
                  <div className="flex items-center gap-2 text-rose-400 font-medium">
                    <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
                    <span>2026: Empty renal fossa / ABSENT</span>
                  </div>
                  <div className="flex items-center gap-2 text-rose-400 font-medium">
                    <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
                    <span>NO procedure code, NO consent on file!</span>
                  </div>
                </div>
              </div>
              <div className="mt-6 pt-4 border-t border-slate-800">
                <Link
                  href="/patients/PAT-2026-000003"
                  className="w-full py-2 px-3 rounded-xl bg-rose-600 hover:bg-rose-500 text-xs font-semibold text-white flex items-center justify-center gap-2 transition-colors shadow-lg shadow-rose-600/20"
                >
                  <span>Review High-Risk Case</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            </div>
          </div>
        </div>

        {/* Connected Hospitals Preview */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-white">Active Hospital Network Nodes</h2>
              <p className="text-xs text-slate-400">5 clinical institutions participating in continuous ledger sync</p>
            </div>
            <Link
              href="/hospitals"
              className="text-xs font-semibold text-indigo-400 hover:text-indigo-300 flex items-center gap-1"
            >
              <span>View All Nodes</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {hospitals?.slice(0, 3).map((h) => (
              <div
                key={h.id}
                className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 flex items-center justify-between"
              >
                <div>
                  <p className="text-xs font-semibold text-white">{h.name}</p>
                  <p className="text-[11px] text-slate-400">{h.location}</p>
                </div>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                  {h.code}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
