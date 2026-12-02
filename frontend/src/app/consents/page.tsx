"use client";

import React, { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";
import { Consent } from "@/types";
import { formatDate } from "@/lib/utils";
import {
  FileCheck2,
  Plus,
  ShieldCheck,
  Ban,
  Clock,
  Building2,
  User,
  AlertCircle,
  CheckCircle2,
  Calendar
} from "lucide-react";

export default function ConsentsPage() {
  const queryClient = useQueryClient();
  const [showGrantModal, setShowGrantModal] = useState(false);
  const [revokeModalConsentId, setRevokeModalConsentId] = useState<string | null>(null);
  const [revokeReason, setRevokeReason] = useState("");

  const { data: consents, isLoading } = useQuery<Consent[]>({
    queryKey: ["consents"],
    queryFn: () => api.getConsents(),
  });

  const revokeMutation = useMutation({
    mutationFn: ({ id, reason }: { id: string; reason: string }) =>
      api.revokeConsent(id, reason),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["consents"] });
      setRevokeModalConsentId(null);
      setRevokeReason("");
    },
  });

  const handleRevoke = (e: React.FormEvent) => {
    e.preventDefault();
    if (!revokeModalConsentId) return;
    revokeMutation.mutate({
      id: revokeModalConsentId,
      reason: revokeReason || "Patient requested consent revocation",
    });
  };

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-5">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-xs font-semibold uppercase tracking-wider text-indigo-400">
                Privacy & Data Governance
              </span>
              <span className="h-1 w-1 rounded-full bg-slate-600" />
              <span className="text-xs text-slate-400">FHIR-Ready Authorizations</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-white">
              Consent & Data Sharing Authorizations
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Patient-controlled access boundaries governing cross-hospital medical history and organ ledger queries.
            </p>
          </div>
        </div>

        {/* Consents Table */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/40 overflow-hidden shadow-xl">
          {isLoading ? (
            <div className="p-12 text-center">
              <div className="h-8 w-8 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent mx-auto mb-3" />
              <p className="text-xs text-slate-400">Verifying active consent contracts...</p>
            </div>
          ) : consents?.length === 0 ? (
            <div className="p-12 text-center">
              <FileCheck2 className="h-8 w-8 text-slate-600 mx-auto mb-2" />
              <p className="text-sm font-semibold text-slate-300">No consent contracts on record</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-800 bg-slate-950/60 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
                    <th className="py-3 px-4">Patient</th>
                    <th className="py-3 px-4">Authorized Hospital</th>
                    <th className="py-3 px-4">Scope</th>
                    <th className="py-3 px-4">Purpose</th>
                    <th className="py-3 px-4">Status</th>
                    <th className="py-3 px-4">Validity</th>
                    <th className="py-3 px-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 text-xs">
                  {consents?.map((c) => {
                    const isGranted = c.status === "GRANTED";
                    return (
                      <tr key={c.id} className="hover:bg-slate-800/30 transition-colors">
                        <td className="py-3.5 px-4 font-medium text-white">
                          <p>{c.patient_name || "Sarah Jenkins"}</p>
                          <span className="font-mono text-[10px] text-slate-500">{c.patient_identifier || "PAT-2026-000001"}</span>
                        </td>
                        <td className="py-3.5 px-4 text-slate-300">
                          <p className="font-medium">{c.requesting_hospital_name || "Metro Health General"}</p>
                          <span className="font-mono text-[10px] text-slate-500">{c.requesting_hospital_code || "HOSP-001"}</span>
                        </td>
                        <td className="py-3.5 px-4">
                          <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700 text-[10px] font-mono">
                            {c.requested_scope}
                          </span>
                        </td>
                        <td className="py-3.5 px-4 text-slate-300 max-w-xs truncate">
                          {c.purpose}
                        </td>
                        <td className="py-3.5 px-4">
                          <span
                            className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-lg text-[10px] font-semibold border ${
                              isGranted
                                ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                                : "bg-rose-500/10 text-rose-400 border-rose-500/30"
                            }`}
                          >
                            {isGranted ? <CheckCircle2 className="h-3 w-3" /> : <Ban className="h-3 w-3" />}
                            <span>{c.status}</span>
                          </span>
                        </td>
                        <td className="py-3.5 px-4 text-slate-400 font-mono text-[11px]">
                          <div>From: {formatDate(c.granted_at)}</div>
                          <div>To: {formatDate(c.expires_at)}</div>
                        </td>
                        <td className="py-3.5 px-4 text-right">
                          {isGranted ? (
                            <button
                              onClick={() => setRevokeModalConsentId(c.id)}
                              className="px-3 py-1 rounded-lg border border-rose-500/30 bg-rose-500/10 hover:bg-rose-500/20 text-rose-300 text-xs font-medium transition-colors"
                            >
                              Revoke
                            </button>
                          ) : (
                            <span className="text-[11px] text-slate-500 italic">Revoked</span>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Revoke Modal */}
        {revokeModalConsentId && (
          <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6 max-w-md w-full shadow-2xl space-y-4">
              <div className="flex items-center gap-3 text-rose-400">
                <Ban className="h-5 w-5" />
                <h3 className="text-base font-bold text-white">Revoke Data Sharing Consent</h3>
              </div>
              <p className="text-xs text-slate-300">
                Are you sure you want to revoke this consent? Connected hospitals will immediately lose authorization to query cross-hospital history.
              </p>

              <form onSubmit={handleRevoke} className="space-y-4">
                <div>
                  <label className="block text-xs font-medium text-slate-300 mb-1">
                    Revocation Reason
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. Treatment completed, patient requested revocation"
                    value={revokeReason}
                    onChange={(e) => setRevokeReason(e.target.value)}
                    className="w-full rounded-xl border border-slate-800 bg-slate-950 p-2.5 text-xs text-white placeholder-slate-500 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
                  />
                </div>

                <div className="flex items-center justify-end gap-2 pt-2">
                  <button
                    type="button"
                    onClick={() => setRevokeModalConsentId(null)}
                    className="px-4 py-2 rounded-xl bg-slate-800 text-xs font-semibold text-slate-300 hover:bg-slate-700 transition-colors"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={revokeMutation.isPending}
                    className="px-4 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-xs font-semibold text-white transition-colors disabled:opacity-50"
                  >
                    {revokeMutation.isPending ? "Revoking..." : "Confirm Revocation"}
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
