"use client";

import React, { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import {
  Bell,
  BellRing,
  ShieldAlert,
  AlertTriangle,
  Clock,
  CheckCircle2,
  Info,
  ChevronRight,
  Filter,
  Loader2,
  Activity,
  Eye,
} from "lucide-react";
import Link from "next/link";

const SEVERITY_CONFIG: Record<string, { color: string; icon: React.ElementType; label: string }> = {
  CRITICAL: { color: "rose", icon: ShieldAlert, label: "Critical" },
  HIGH:     { color: "orange", icon: AlertTriangle, label: "High" },
  MEDIUM:   { color: "amber", icon: Clock, label: "Medium" },
  LOW:      { color: "blue", icon: Info, label: "Low" },
};

const TYPE_LABELS: Record<string, string> = {
  HIGH_RISK_ANOMALY:       "High-Risk Anomaly",
  CROSS_HOSPITAL_CONFLICT: "Cross-Hospital Conflict",
  ORGAN_STATUS_CHANGE:     "Organ Status Change",
  CONSENT_EXPIRING:        "Consent Expiring",
  AUDIT_CHAIN_COMPROMISED: "Audit Chain Integrity",
};

export default function AlertsPage() {
  const queryClient = useQueryClient();
  const [filterSeverity, setFilterSeverity] = useState<string>("");
  const [filterType, setFilterType] = useState<string>("");
  const [unreadOnly, setUnreadOnly] = useState(false);

  const { data: summary } = useQuery({
    queryKey: ["alert-summary"],
    queryFn: () => api.getAlertSummary(),
    refetchInterval: 30000,
  });

  const { data: alertsData, isLoading } = useQuery({
    queryKey: ["alerts", filterSeverity, filterType, unreadOnly],
    queryFn: () =>
      api.getAlerts({
        severity: filterSeverity || undefined,
        unread_only: unreadOnly,
        limit: 50,
      }),
    refetchInterval: 30000,
  });

  const markReadMutation = useMutation({
    mutationFn: (alertId: string) => api.markAlertRead(alertId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["alerts"] });
      queryClient.invalidateQueries({ queryKey: ["alert-summary"] });
    },
  });

  const alerts = (alertsData?.alerts || []).filter((a: any) =>
    filterType ? a.alert_type === filterType : true
  );

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400">
              <BellRing className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white tracking-tight">
                Real-Time Clinical Alerts
              </h1>
              <p className="text-xs text-slate-400">
                AI-generated alerts for organ anomalies, cross-hospital conflicts & consent expirations
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {summary && (
              <span className="text-xs px-3 py-1 rounded-full bg-rose-500/10 text-rose-400 border border-rose-500/30 font-mono font-semibold">
                {summary.unread_count} Unread
              </span>
            )}
          </div>
        </div>

        {/* Summary Cards */}
        {summary && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[
              { label: "Total", value: summary.total_alerts, color: "slate", icon: Bell },
              { label: "Critical", value: summary.critical_count, color: "rose", icon: ShieldAlert },
              { label: "High", value: summary.high_count, color: "orange", icon: AlertTriangle },
              { label: "Unread", value: summary.unread_count, color: "indigo", icon: BellRing },
            ].map(({ label, value, color, icon: Icon }) => (
              <div
                key={label}
                className={`bg-slate-900/60 border border-slate-800 rounded-xl p-4 flex items-center gap-3`}
              >
                <div className={`p-2 rounded-lg bg-${color}-500/10 text-${color}-400`}>
                  <Icon className="w-5 h-5" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-white">{value}</p>
                  <p className="text-xs text-slate-400">{label}</p>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-3 bg-slate-900/40 border border-slate-800 rounded-xl p-4">
          <Filter className="w-4 h-4 text-slate-400" />
          <span className="text-xs text-slate-400 font-semibold">Filter:</span>

          <div className="flex flex-wrap gap-2">
            {["", "CRITICAL", "HIGH", "MEDIUM", "LOW"].map((sev) => (
              <button
                key={sev || "ALL"}
                onClick={() => setFilterSeverity(sev)}
                className={`text-xs px-3 py-1.5 rounded-lg font-medium border transition-colors ${
                  filterSeverity === sev
                    ? "bg-indigo-600 border-indigo-500 text-white"
                    : "bg-slate-950/60 border-slate-800 text-slate-300 hover:border-slate-600"
                }`}
              >
                {sev || "All Severities"}
              </button>
            ))}
          </div>

          <div className="flex flex-wrap gap-2 ml-2">
            {Object.entries({ "": "All Types", ...TYPE_LABELS }).map(([type, label]) => (
              <button
                key={type || "ALL_TYPES"}
                onClick={() => setFilterType(type)}
                className={`text-xs px-3 py-1.5 rounded-lg font-medium border transition-colors ${
                  filterType === type
                    ? "bg-purple-600 border-purple-500 text-white"
                    : "bg-slate-950/60 border-slate-800 text-slate-300 hover:border-slate-600"
                }`}
              >
                {label}
              </button>
            ))}
          </div>

          <label className="flex items-center gap-2 ml-auto cursor-pointer">
            <input
              type="checkbox"
              checked={unreadOnly}
              onChange={(e) => setUnreadOnly(e.target.checked)}
              className="accent-indigo-500"
            />
            <span className="text-xs text-slate-300">Unread only</span>
          </label>
        </div>

        {/* Alert List */}
        {isLoading ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
          </div>
        ) : alerts.length === 0 ? (
          <div className="text-center py-12">
            <CheckCircle2 className="w-10 h-10 text-emerald-500 mx-auto mb-3" />
            <p className="text-slate-300 font-medium">No alerts found</p>
            <p className="text-xs text-slate-500 mt-1">All clinical systems are operating normally.</p>
          </div>
        ) : (
          <div className="space-y-3">
            {alerts.map((alert: any) => {
              const cfg = SEVERITY_CONFIG[alert.severity] || SEVERITY_CONFIG["LOW"];
              const SevIcon = cfg.icon;
              const colorMap: Record<string, string> = {
                rose: "border-rose-500/30 bg-rose-500/5",
                orange: "border-orange-500/30 bg-orange-500/5",
                amber: "border-amber-500/30 bg-amber-500/5",
                blue: "border-blue-500/30 bg-blue-500/5",
              };
              const iconColorMap: Record<string, string> = {
                rose: "text-rose-400 bg-rose-500/10",
                orange: "text-orange-400 bg-orange-500/10",
                amber: "text-amber-400 bg-amber-500/10",
                blue: "text-blue-400 bg-blue-500/10",
              };

              return (
                <div
                  key={alert.id}
                  className={`border rounded-xl p-4 flex items-start gap-4 transition-all ${
                    !alert.is_read
                      ? colorMap[cfg.color] || "border-slate-700 bg-slate-900/40"
                      : "border-slate-800 bg-slate-900/20 opacity-70"
                  }`}
                >
                  <div className={`p-2 rounded-lg flex-shrink-0 ${iconColorMap[cfg.color] || "text-slate-400 bg-slate-800"}`}>
                    <SevIcon className="w-4 h-4" />
                  </div>

                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <p className={`text-sm font-semibold ${!alert.is_read ? "text-white" : "text-slate-400"}`}>
                          {alert.title}
                        </p>
                        <p className="text-xs text-slate-400 mt-1 leading-relaxed">{alert.message}</p>
                      </div>
                      <div className="flex items-center gap-2 flex-shrink-0">
                        <span className={`text-xs px-2 py-0.5 rounded-full font-mono border ${
                          cfg.color === "rose" ? "bg-rose-500/10 text-rose-400 border-rose-500/30" :
                          cfg.color === "orange" ? "bg-orange-500/10 text-orange-400 border-orange-500/30" :
                          cfg.color === "amber" ? "bg-amber-500/10 text-amber-400 border-amber-500/30" :
                          "bg-blue-500/10 text-blue-400 border-blue-500/30"
                        }`}>
                          {cfg.label}
                        </span>
                      </div>
                    </div>

                    <div className="flex items-center gap-4 mt-3">
                      <span className="text-xs text-slate-500">
                        <Activity className="w-3 h-3 inline mr-1" />
                        {TYPE_LABELS[alert.alert_type] || alert.alert_type}
                      </span>
                      <span className="text-xs text-slate-500">
                        {new Date(alert.created_at).toLocaleString()}
                      </span>
                      {!alert.is_read && (
                        <button
                          onClick={() => markReadMutation.mutate(alert.id)}
                          className="text-xs text-indigo-400 hover:text-indigo-300 flex items-center gap-1 transition-colors"
                        >
                          <Eye className="w-3 h-3" />
                          Mark Read
                        </button>
                      )}
                      {alert.action_url && (
                        <Link
                          href={alert.action_url}
                          className="text-xs text-indigo-400 hover:text-indigo-300 flex items-center gap-1 ml-auto transition-colors"
                        >
                          View <ChevronRight className="w-3 h-3" />
                        </Link>
                      )}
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
