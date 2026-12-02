"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";
import { getRiskBadgeClass } from "@/lib/utils";
import {
  Search,
  Users,
  AlertTriangle,
  ArrowRight,
  Filter,
  Activity,
  HeartPulse,
  Clock,
  ShieldCheck
} from "lucide-react";

export default function PatientsPage() {
  const [searchTerm, setSearchTerm] = useState("");
  const [riskFilter, setRiskFilter] = useState<string>("ALL");

  const { data: patients, isLoading, error } = useQuery({
    queryKey: ["patients", searchTerm],
    queryFn: () => api.getPatients(searchTerm),
  });

  const filteredPatients = patients?.filter((p) => {
    if (riskFilter === "ALL") return true;
    return p.risk_status === riskFilter;
  });

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-5">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-xs font-semibold uppercase tracking-wider text-indigo-400">
                Registry
              </span>
              <span className="h-1 w-1 rounded-full bg-slate-600" />
              <span className="text-xs text-slate-400">Cross-Hospital Unified Ledger</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-white">
              Patient Health Directory
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Search longitudinal records by Patient ID (e.g. PAT-1001, PAT-2026-000001) or full name.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold px-3 py-1.5 rounded-xl bg-slate-900 border border-slate-800 text-slate-300">
              Total Records: <strong className="text-white">{patients?.length || 0}</strong>
            </span>
          </div>
        </div>

        {/* Search & Filter Bar */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <div className="sm:col-span-2 relative">
            <Search className="absolute left-3.5 top-3 h-4 w-4 text-slate-500" />
            <input
              type="text"
              placeholder="Search by ID (e.g. PAT-1001, PAT-1003) or Name (e.g. Sarah Jenkins)..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full rounded-xl border border-slate-800 bg-slate-900/60 pl-10 pr-4 py-2.5 text-xs text-white placeholder-slate-500 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-colors shadow-sm"
            />
          </div>

          <div className="flex items-center gap-2">
            <Filter className="h-4 w-4 text-slate-500 shrink-0" />
            <select
              value={riskFilter}
              onChange={(e) => setRiskFilter(e.target.value)}
              className="w-full rounded-xl border border-slate-800 bg-slate-900/60 px-3 py-2.5 text-xs text-white focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-colors"
            >
              <option value="ALL">All Risk Levels</option>
              <option value="NORMAL">Normal Status Only</option>
              <option value="REVIEW_REQUIRED">Review Required</option>
              <option value="HIGH_RISK">High Risk Anomaly</option>
            </select>
          </div>
        </div>

        {/* Patient Table / List */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/40 overflow-hidden shadow-xl">
          {isLoading ? (
            <div className="p-12 text-center">
              <div className="h-8 w-8 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent mx-auto mb-3" />
              <p className="text-xs text-slate-400">Loading patient ledger records...</p>
            </div>
          ) : filteredPatients?.length === 0 ? (
            <div className="p-12 text-center">
              <Users className="h-8 w-8 text-slate-600 mx-auto mb-2" />
              <p className="text-sm font-semibold text-slate-300">No matching patient records found</p>
              <p className="text-xs text-slate-500 mt-1">Try querying PAT-1001, PAT-1002, or PAT-1003</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-800 bg-slate-950/60 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
                    <th className="py-3 px-4">Patient ID</th>
                    <th className="py-3 px-4">Full Name</th>
                    <th className="py-3 px-4">DOB / Gender</th>
                    <th className="py-3 px-4">Blood Group</th>
                    <th className="py-3 px-4">Key Conditions</th>
                    <th className="py-3 px-4">Status & Trace</th>
                    <th className="py-3 px-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 text-xs">
                  {filteredPatients?.map((p) => {
                    const isCoreAnomaly = p.patient_id.includes("000003") || p.risk_status === "HIGH_RISK";
                    return (
                      <tr
                        key={p.id}
                        className={`hover:bg-slate-800/30 transition-colors ${
                          isCoreAnomaly ? "bg-rose-950/10" : ""
                        }`}
                      >
                        <td className="py-3.5 px-4 font-mono font-semibold text-slate-200">
                          {p.patient_id}
                        </td>
                        <td className="py-3.5 px-4 font-medium text-white">
                          <Link
                            href={`/patients/${p.patient_id}`}
                            className="hover:text-indigo-400 transition-colors"
                          >
                            {p.first_name} {p.last_name}
                          </Link>
                        </td>
                        <td className="py-3.5 px-4 text-slate-400">
                          {p.date_of_birth} • <span className="capitalize">{p.gender.toLowerCase()}</span>
                        </td>
                        <td className="py-3.5 px-4 font-mono text-slate-300">
                          <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                            {p.blood_group}
                          </span>
                        </td>
                        <td className="py-3.5 px-4 text-slate-300">
                          <div className="flex flex-wrap gap-1 max-w-xs">
                            {p.key_conditions?.length ? (
                              p.key_conditions.slice(0, 2).map((c: string) => (
                                <span
                                  key={c}
                                  className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800/80 text-slate-300 border border-slate-700/60 truncate"
                                >
                                  {c}
                                </span>
                              ))
                            ) : (
                              <span className="text-slate-500 text-[11px]">None recorded</span>
                            )}
                          </div>
                        </td>
                        <td className="py-3.5 px-4">
                          <span
                            className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[10px] font-semibold border ${getRiskBadgeClass(
                              p.risk_status
                            )}`}
                          >
                            {p.risk_status === "HIGH_RISK" ? (
                              <AlertTriangle className="h-3 w-3" />
                            ) : (
                              <ShieldCheck className="h-3 w-3" />
                            )}
                            <span>{p.risk_status.replace("_", " ")}</span>
                          </span>
                        </td>
                        <td className="py-3.5 px-4 text-right">
                          <div className="flex items-center justify-end gap-2">
                            <Link
                              href={`/patients/${p.patient_id}/organs`}
                              className="p-1.5 rounded-lg border border-slate-800 bg-slate-900 text-slate-400 hover:text-indigo-400 hover:border-indigo-500/40 transition-colors"
                              title="Organ Health Matrix"
                            >
                              <HeartPulse className="h-4 w-4" />
                            </Link>
                            <Link
                              href={`/patients/${p.patient_id}`}
                              className="px-3 py-1.5 rounded-lg bg-indigo-600/10 hover:bg-indigo-600 text-indigo-400 hover:text-white font-semibold text-xs transition-colors border border-indigo-500/20"
                            >
                              View Profile
                            </Link>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}
