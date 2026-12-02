"use client";

import React, { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import {
  Lock,
  CheckCircle2,
  XCircle,
  Loader2,
  Shield,
  AlertTriangle,
  Hash,
  RefreshCw,
} from "lucide-react";

export default function AuditChainPage() {
  const [limit, setLimit] = useState(500);
  const [enabled, setEnabled] = useState(false);

  const { data, isLoading, refetch, isFetching } = useQuery({
    queryKey: ["audit-chain", limit],
    queryFn: () => api.verifyAuditChain(limit),
    enabled,
  });

  const isIntact = data?.chain_integrity === "INTACT";

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
            <Lock className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white tracking-tight">
              Audit Ledger Integrity Verification
            </h1>
            <p className="text-xs text-slate-400">
              SHA-256 hash chain verification — detects retroactive tampering of audit records
            </p>
          </div>
        </div>

        {/* Controls */}
        <div className="flex items-center gap-4 flex-wrap bg-slate-900/40 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center gap-2">
            <label className="text-xs text-slate-400 font-semibold">Verify last</label>
            <select
              value={limit}
              onChange={(e) => setLimit(Number(e.target.value))}
              className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-indigo-500"
            >
              {[100, 250, 500, 1000, 2000].map((n) => (
                <option key={n} value={n}>{n} entries</option>
              ))}
            </select>
          </div>
          <button
            onClick={() => { setEnabled(true); refetch(); }}
            disabled={isLoading || isFetching}
            className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-2 shadow-lg shadow-indigo-500/20 disabled:opacity-50 transition-colors"
          >
            {(isLoading || isFetching) ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
            Run Verification
          </button>
        </div>

        {/* How it works */}
        <div className="bg-slate-900/40 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center gap-2 mb-3">
            <Hash className="w-4 h-4 text-indigo-400" />
            <span className="text-xs font-semibold text-white">How Hash Chain Verification Works</span>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {[
              { step: "1", title: "Entry Hash", desc: "Each audit entry gets a SHA-256 hash of its content (action, entity, actor, reason, timestamp)." },
              { step: "2", title: "Chain Link", desc: "Each entry's chain hash includes the previous entry's hash, forming a cryptographic chain." },
              { step: "3", title: "Verification", desc: "Re-computing hashes from stored data and comparing against stored chain hashes detects any modification." },
            ].map(({ step, title, desc }) => (
              <div key={step} className="flex gap-3">
                <span className="flex-shrink-0 w-6 h-6 rounded-full bg-indigo-600/20 border border-indigo-500/40 text-indigo-400 text-xs font-bold flex items-center justify-center">{step}</span>
                <div>
                  <p className="text-xs font-semibold text-white">{title}</p>
                  <p className="text-xs text-slate-400 mt-0.5">{desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Result */}
        {(isLoading || isFetching) && (
          <div className="flex items-center justify-center py-12 flex-col gap-3">
            <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
            <p className="text-sm text-slate-400">Verifying audit chain integrity...</p>
          </div>
        )}

        {data && !isLoading && !isFetching && (
          <div className="space-y-4">
            {/* Status Banner */}
            <div className={`rounded-xl border p-5 flex items-center gap-4 ${
              isIntact
                ? "border-emerald-500/30 bg-emerald-500/5"
                : "border-rose-500/30 bg-rose-500/5"
            }`}>
              {isIntact ? (
                <CheckCircle2 className="w-10 h-10 text-emerald-400 flex-shrink-0" />
              ) : (
                <XCircle className="w-10 h-10 text-rose-400 flex-shrink-0" />
              )}
              <div>
                <p className={`text-lg font-bold ${isIntact ? "text-emerald-400" : "text-rose-400"}`}>
                  {data.chain_integrity}
                </p>
                <p className="text-xs text-slate-300 mt-1">{data.summary}</p>
              </div>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-3 gap-4">
              <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 text-center">
                <p className="text-2xl font-bold text-white">{data.total_checked}</p>
                <p className="text-xs text-slate-400 mt-1">Entries Checked</p>
              </div>
              <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 text-center">
                <p className="text-2xl font-bold text-emerald-400">{data.verified_count}</p>
                <p className="text-xs text-slate-400 mt-1">Verified ✓</p>
              </div>
              <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 text-center">
                <p className="text-2xl font-bold text-rose-400">{data.broken_links?.length || 0}</p>
                <p className="text-xs text-slate-400 mt-1">Broken Links</p>
              </div>
            </div>

            {/* Broken Links Detail */}
            {data.broken_links?.length > 0 && (
              <div>
                <h3 className="text-sm font-semibold text-rose-400 mb-3 flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4" />
                  Tampered or Corrupted Entries
                </h3>
                {data.broken_links.map((link: any, i: number) => (
                  <div key={i} className="border border-rose-500/30 bg-rose-500/5 rounded-xl p-4 mb-2">
                    <p className="text-xs font-mono text-rose-400">Entry ID: {link.entry_id}</p>
                    <p className="text-xs text-slate-300 mt-1">Action: {link.action}</p>
                    <p className="text-xs text-slate-400">Timestamp: {link.created_at}</p>
                    <div className="mt-2 grid grid-cols-2 gap-2">
                      <div className="bg-slate-950 rounded-lg p-2">
                        <p className="text-[10px] text-slate-500">Stored Hash</p>
                        <p className="text-[10px] font-mono text-rose-400 break-all">{link.stored_hash?.slice(0, 32)}...</p>
                      </div>
                      <div className="bg-slate-950 rounded-lg p-2">
                        <p className="text-[10px] text-slate-500">Expected Hash</p>
                        <p className="text-[10px] font-mono text-emerald-400 break-all">{link.expected_hash?.slice(0, 32)}...</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {!data && !isLoading && !isFetching && (
          <div className="text-center py-12">
            <Shield className="w-12 h-12 text-slate-600 mx-auto mb-3" />
            <p className="text-slate-400 font-medium">Ready to Verify</p>
            <p className="text-xs text-slate-500 mt-1">Click "Run Verification" to check the audit ledger chain integrity.</p>
          </div>
        )}
      </div>
    </AppShell>
  );
}
