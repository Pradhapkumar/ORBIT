"use client";

import React, { use } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import Link from "next/link";
import {
  Activity,
  TrendingUp,
  TrendingDown,
  AlertTriangle,
  CheckCircle2,
  Clock,
  ArrowLeft,
  Calendar,
  Layers,
  Loader2,
  FileText,
  Shield,
} from "lucide-react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ReferenceLine,
} from "recharts";

export default function PatientTrendsPage({
  params,
}: {
  params: Promise<{ patientId: string }>;
}) {
  const resolvedParams = use(params);
  const patientId = resolvedParams.patientId;

  const { data, isLoading } = useQuery({
    queryKey: ["patient-trends", patientId],
    queryFn: () => api.getPatientTrends(patientId),
  });

  const { data: careGaps } = useQuery({
    queryKey: ["patient-care-gaps", patientId],
    queryFn: () => api.getPatientCareGaps(patientId),
  });

  const creatinineTrend = data?.lab_panel?.trends?.CREATININE;
  const hemoglobinTrend = data?.lab_panel?.trends?.HEMOGLOBIN;

  const creatinineChartData = creatinineTrend?.observations?.map((o: any) => ({
    date: o.date,
    value: Number(o.value),
    hospital: o.hospital_code,
  })) || [];

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Navigation Breadcrumb */}
        <div className="flex items-center justify-between">
          <Link
            href={`/patients/${encodeURIComponent(patientId)}`}
            className="text-xs text-indigo-400 hover:text-indigo-300 flex items-center gap-1.5 font-medium transition-colors"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Back to Patient Record
          </Link>
        </div>

        {/* Header */}
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-2xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
            <TrendingUp className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white tracking-tight">
              Longitudinal Health Trends & Biomarker Trajectories
            </h1>
            <p className="text-xs text-slate-400">
              Multi-year statistical slopes, organ-specific laboratory indices, and clinical care continuity signals.
            </p>
          </div>
        </div>

        {isLoading ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
          </div>
        ) : (
          <div className="space-y-6">
            {/* Trajectory Status Card */}
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Activity className="w-4 h-4 text-indigo-400" />
                  <h2 className="text-sm font-bold text-white">Synthesized Longitudinal Trajectory</h2>
                </div>
                <span className={`text-xs font-bold px-3 py-1 rounded-full border ${
                  data?.health_trajectory?.trajectory === "DETERIORATING"
                    ? "bg-rose-500/10 text-rose-400 border-rose-500/30"
                    : data?.health_trajectory?.trajectory === "STABLE_WITH_COMPLEXITY"
                    ? "bg-amber-500/10 text-amber-400 border-amber-500/30"
                    : "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                }`}>
                  {data?.health_trajectory?.trajectory?.replace(/_/g, " ")}
                </span>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                {data?.health_trajectory?.summary}
              </p>
              {data?.health_trajectory?.reasons?.length > 0 && (
                <div className="space-y-1 pt-2 border-t border-slate-800/80">
                  {data.health_trajectory.reasons.map((r: string, idx: number) => (
                    <p key={idx} className="text-xs text-slate-400">• {r}</p>
                  ))}
                </div>
              )}
            </div>

            {/* Creatinine Recharts Panel */}
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <h3 className="text-sm font-bold text-white">Serum Creatinine Trend (Renal Marker)</h3>
                  <p className="text-xs text-slate-400">{creatinineTrend?.summary}</p>
                </div>
                <div className="text-right">
                  <span className="text-xs font-mono font-bold text-rose-400">
                    Slope: {creatinineTrend?.annual_slope ? `${creatinineTrend.annual_slope > 0 ? "+" : ""}${creatinineTrend.annual_slope} mg/dL/yr` : "N/A"}
                  </span>
                </div>
              </div>

              {/* Chart */}
              <div className="h-64 w-full pt-4">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={creatinineChartData} margin={{ top: 10, right: 20, bottom: 10, left: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="date" stroke="#64748b" fontSize={11} />
                    <YAxis domain={[0.4, 2.2]} stroke="#64748b" fontSize={11} unit=" mg/dL" />
                    <Tooltip
                      contentStyle={{ backgroundColor: "#020617", borderColor: "#334155", borderRadius: 8, fontSize: 12 }}
                      labelStyle={{ color: "#94a3b8" }}
                    />
                    <ReferenceLine y={1.2} stroke="#f43f5e" strokeDasharray="3 3" label={{ value: "Max Normal (1.2)", fill: "#f43f5e", fontSize: 10 }} />
                    <Line type="monotone" dataKey="value" stroke="#6366f1" strokeWidth={3} dot={{ r: 5, fill: "#6366f1" }} activeDot={{ r: 7 }} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Care Gaps Summary Section */}
            {careGaps && careGaps.gaps?.length > 0 && (
              <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4 text-amber-400" />
                    <h3 className="text-sm font-bold text-white">Active Clinical Care Gaps ({careGaps.total_gaps})</h3>
                  </div>
                </div>

                <div className="space-y-2">
                  {careGaps.gaps.map((gap: any, i: number) => (
                    <div key={i} className="p-3 bg-slate-950/60 border border-slate-800 rounded-xl flex items-start gap-3">
                      <div className={`p-1.5 rounded-lg mt-0.5 ${gap.severity === "HIGH" ? "bg-rose-500/10 text-rose-400" : "bg-amber-500/10 text-amber-400"}`}>
                        <AlertTriangle className="w-4 h-4" />
                      </div>
                      <div className="space-y-1">
                        <p className="text-xs font-bold text-white">{gap.title}</p>
                        <p className="text-xs text-slate-300">{gap.description}</p>
                        <p className="text-[11px] text-indigo-400 font-semibold">Recommended: {gap.recommended_action}</p>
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
