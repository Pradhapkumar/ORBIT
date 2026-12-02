"use client";

import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";
import { AuditLog } from "@/types";
import { formatDate } from "@/lib/utils";
import {
  ScrollText,
  ShieldAlert,
  User,
  Building2,
  Calendar,
  Filter,
  CheckCircle2,
  Lock,
  Search
} from "lucide-react";

export default function AuditPage() {
  const [actionFilter, setActionFilter] = useState<string>("ALL");

  const { data: logs, isLoading } = useQuery<AuditLog[]>({
    queryKey: ["auditLogs"],
    queryFn: () => api.getAuditTrail({ limit: 100 }),
  });

  const filteredLogs = logs?.filter((log) => {
    if (actionFilter === "ALL") return true;
    return log.action === actionFilter;
  });

  const getActionBadge = (action: string) => {
    if (action.includes("REVOKED") || action.includes("DELETED")) {
      return "bg-rose-500/10 text-rose-400 border-rose-500/30";
    }
    if (action.includes("GRANTED") || action.includes("CREATED")) {
      return "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
    }
    if (action.includes("SEARCH") || action.includes("VIEW")) {
      return "bg-indigo-500/10 text-indigo-400 border-indigo-500/30";
    }
    return "bg-slate-500/10 text-slate-400 border-slate-500/30";
  };

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-5">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-xs font-semibold uppercase tracking-wider text-indigo-400">
                Observability & Compliance
              </span>
              <span className="h-1 w-1 rounded-full bg-slate-600" />
              <span className="text-xs text-slate-400">Tamper-Evident Ledger</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
              <ScrollText className="h-6 w-6 text-indigo-400" />
              <span>Immutable Audit Trail</span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Append-only audit log tracking every patient record access, consent transition, and clinical modification.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold px-3 py-1.5 rounded-xl bg-slate-900 border border-slate-800 text-slate-300">
              Total Logged Events: <strong className="text-indigo-400">{logs?.length || 0}</strong>
            </span>
          </div>
        </div>

        {/* Filter Bar */}
        <div className="flex items-center gap-3">
          <Filter className="h-4 w-4 text-slate-500" />
          <select
            value={actionFilter}
            onChange={(e) => setActionFilter(e.target.value)}
            className="rounded-xl border border-slate-800 bg-slate-900/60 px-3 py-2 text-xs text-white focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
          >
            <option value="ALL">All Logged Actions</option>
            <option value="USER_LOGIN">User Logins</option>
            <option value="SEARCH_PATIENTS">Patient Searches</option>
            <option value="PATIENT_VIEWED">Patient Profile Views</option>
            <option value="RECORD_ACCESSED">Record / Timeline Accesses</option>
            <option value="MEDICAL_RECORD_CREATED">Medical Records Created</option>
            <option value="ORGAN_STATUS_CREATED">Organ Status Recorded</option>
            <option value="CONSENT_GRANTED">Consent Granted</option>
            <option value="CONSENT_REVOKED">Consent Revoked</option>
          </select>
        </div>

        {/* Audit Log Table */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/40 overflow-hidden shadow-xl">
          {isLoading ? (
            <div className="p-12 text-center">
              <div className="h-8 w-8 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent mx-auto mb-3" />
              <p className="text-xs text-slate-400">Retrieving audit trail records...</p>
            </div>
          ) : filteredLogs?.length === 0 ? (
            <div className="p-12 text-center">
              <ScrollText className="h-8 w-8 text-slate-600 mx-auto mb-2" />
              <p className="text-sm font-semibold text-slate-300">No matching audit records</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-slate-800 bg-slate-950/60 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
                    <th className="py-3 px-4">Timestamp</th>
                    <th className="py-3 px-4">Actor</th>
                    <th className="py-3 px-4">Action</th>
                    <th className="py-3 px-4">Target Entity</th>
                    <th className="py-3 px-4">Reason / Notes</th>
                    <th className="py-3 px-4 text-right">IP Address</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {filteredLogs?.map((log) => (
                    <tr key={log.id} className="hover:bg-slate-800/30 transition-colors">
                      <td className="py-3.5 px-4 font-mono text-[11px] text-slate-400">
                        {formatDate(log.created_at)}
                      </td>
                      <td className="py-3.5 px-4">
                        <p className="font-semibold text-white">{log.actor_username || "system"}</p>
                        <span className="text-[10px] text-slate-500 uppercase font-mono">{log.actor_role || "SYSTEM"}</span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-block px-2.5 py-0.5 rounded text-[10px] font-semibold border ${getActionBadge(
                            log.action
                          )}`}
                        >
                          {log.action}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 text-slate-300">
                        <p className="font-medium">{log.entity_type}</p>
                        {log.patient_identifier && (
                          <span className="font-mono text-[10px] text-indigo-400">
                            {log.patient_identifier}
                          </span>
                        )}
                      </td>
                      <td className="py-3.5 px-4 text-slate-400 max-w-sm">
                        {log.reason || "Standard system operation"}
                      </td>
                      <td className="py-3.5 px-4 text-right font-mono text-[11px] text-slate-500">
                        {log.ip_address || "127.0.0.1"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}
