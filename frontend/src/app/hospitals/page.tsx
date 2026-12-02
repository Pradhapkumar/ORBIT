"use client";

import React from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";
import { Hospital } from "@/types";
import { formatDate } from "@/lib/utils";
import {
  Building2,
  MapPin,
  Mail,
  Phone,
  CheckCircle2,
  Activity,
  ShieldCheck,
  Server
} from "lucide-react";

export default function HospitalsPage() {
  const { data: hospitals, isLoading } = useQuery<Hospital[]>({
    queryKey: ["hospitals"],
    queryFn: () => api.getHospitals(),
  });

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-5">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-xs font-semibold uppercase tracking-wider text-indigo-400">
                Network Topology
              </span>
              <span className="h-1 w-1 rounded-full bg-slate-600" />
              <span className="text-xs text-slate-400">Decentralized Healthcare Nodes</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-white">
              Connected Hospitals & Clinical Centers
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Active healthcare institutions synchronized on the ORBIT patient history and organ ledger network.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold px-3 py-1.5 rounded-xl bg-slate-900 border border-slate-800 text-slate-300">
              Active Nodes: <strong className="text-emerald-400">{hospitals?.length || 5}</strong>
            </span>
          </div>
        </div>

        {/* Hospital Grid */}
        {isLoading ? (
          <div className="p-12 text-center">
            <div className="h-8 w-8 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent mx-auto mb-3" />
            <p className="text-xs text-slate-400">Discovering hospital ledger nodes...</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {hospitals?.map((h) => (
              <div
                key={h.id}
                className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 flex flex-col justify-between hover:border-slate-700 hover:bg-slate-900/70 transition-all shadow-md"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <span className="font-mono text-xs font-bold px-2.5 py-1 rounded-lg bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                      {h.code}
                    </span>
                    <span className="inline-flex items-center gap-1 text-[11px] text-emerald-400 font-semibold">
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      <span>Online</span>
                    </span>
                  </div>

                  <h3 className="font-bold text-base text-white">{h.name}</h3>
                  <p className="text-xs text-slate-400 mt-1 flex items-center gap-1.5">
                    <MapPin className="h-3.5 w-3.5 text-slate-500" />
                    <span>{h.location}</span>
                  </p>

                  <div className="mt-4 pt-4 border-t border-slate-800 space-y-2 text-xs text-slate-300">
                    <p className="flex items-center justify-between">
                      <span className="text-slate-500">Facility Type:</span>
                      <span className="font-medium text-slate-200">{h.facility_type.replace(/_/g, " ")}</span>
                    </p>
                    {h.contact_email && (
                      <p className="flex items-center justify-between">
                        <span className="text-slate-500">Contact:</span>
                        <span className="text-slate-300 font-mono text-[11px]">{h.contact_email}</span>
                      </p>
                    )}
                    {h.phone && (
                      <p className="flex items-center justify-between">
                        <span className="text-slate-500">Phone:</span>
                        <span className="text-slate-300">{h.phone}</span>
                      </p>
                    )}
                  </div>
                </div>

                <div className="mt-6 pt-3 border-t border-slate-800/80 flex items-center justify-between text-[11px] text-slate-500">
                  <div className="flex items-center gap-1.5">
                    <Server className="h-3 w-3 text-emerald-400" />
                    <span>FHIR R4 Gateway Active</span>
                  </div>
                  <span>Node: Live</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
