"use client";

import React from "react";
import { EvidenceGraph } from "@/types";
import { User, Activity, FileText, AlertOctagon, CheckCircle2, ShieldAlert } from "lucide-react";

interface EvidenceGraphViewerProps {
  graph: EvidenceGraph;
}

export function EvidenceGraphViewer({ graph }: EvidenceGraphViewerProps) {
  if (!graph || !graph.nodes?.length) {
    return (
      <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-8 text-center text-slate-400 text-xs">
        No graph evidence nodes available for visualization.
      </div>
    );
  }

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold text-white">
            Longitudinal Evidence & Causality Graph
          </h3>
          <p className="text-[11px] text-slate-400">
            Interactive visual network connecting clinical scans, procedures, consents, and anomaly gaps
          </p>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <span className="flex items-center gap-1 text-slate-300">
            <span className="w-2 h-2 rounded-full bg-indigo-500"></span> Nodes: {graph.total_nodes}
          </span>
          <span className="flex items-center gap-1 text-slate-300">
            <span className="w-2 h-2 rounded-full bg-purple-500"></span> Edges: {graph.total_edges}
          </span>
        </div>
      </div>

      {/* Graph Visual Canvas */}
      <div className="bg-slate-950/80 border border-slate-800 rounded-xl p-6 relative overflow-x-auto min-h-[380px]">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Level 1: Patient Node */}
          <div className="flex flex-col items-center justify-center space-y-4">
            <div className="text-[11px] uppercase tracking-wider font-semibold text-slate-400">
              Identity Node
            </div>
            {graph.nodes
              .filter((n) => n.type === "patientNode")
              .map((n) => (
                <div
                  key={n.id}
                  className="w-full bg-slate-900 border-2 border-indigo-500/60 rounded-xl p-4 shadow-lg shadow-indigo-500/10 text-center"
                >
                  <div className="w-8 h-8 rounded-full bg-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto mb-2">
                    <User className="w-4 h-4" />
                  </div>
                  <div className="text-xs font-semibold text-white">{n.data.label}</div>
                  <div className="text-[10px] font-mono text-slate-400">{n.data.patient_id}</div>
                  <span className="inline-block mt-2 text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 border border-slate-700">
                    Status: {n.data.risk_status}
                  </span>
                </div>
              ))}
          </div>

          {/* Level 2: Longitudinal Organ States */}
          <div className="flex flex-col items-center space-y-3">
            <div className="text-[11px] uppercase tracking-wider font-semibold text-slate-400">
              Longitudinal Organ Ledger
            </div>
            {graph.nodes
              .filter((n) => n.type === "organNode")
              .map((n) => {
                const isAbsent = n.data.status === "ABSENT";
                return (
                  <div
                    key={n.id}
                    className={`w-full p-3 rounded-lg border text-xs ${
                      isAbsent
                        ? "bg-rose-950/30 border-rose-500/40 text-rose-200"
                        : "bg-emerald-950/30 border-emerald-500/40 text-emerald-200"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="font-semibold">{n.data.label}</div>
                      <span className="text-[10px] font-mono opacity-80">{n.data.date}</span>
                    </div>
                    <div className="text-[10px] text-slate-400 mt-1">Recorded at: {n.data.hospital}</div>
                  </div>
                );
              })}
          </div>

          {/* Level 3: Supporting Evidence / Gaps */}
          <div className="flex flex-col items-center space-y-3">
            <div className="text-[11px] uppercase tracking-wider font-semibold text-slate-400">
              Evidence & Gaps
            </div>

            {/* Reports */}
            {graph.nodes
              .filter((n) => n.type === "reportNode")
              .map((n) => (
                <div
                  key={n.id}
                  className="w-full bg-slate-900/90 border border-slate-700 p-3 rounded-lg text-xs"
                >
                  <div className="flex items-center gap-1.5 text-indigo-400 font-semibold mb-1">
                    <FileText className="w-3.5 h-3.5" />
                    <span>{n.data.label}</span>
                  </div>
                  <div className="text-[11px] text-slate-300 line-clamp-2">{n.data.findings}</div>
                </div>
              ))}

            {/* Procedure or Gap Node */}
            {graph.nodes
              .filter((n) => n.type === "procedureNode")
              .map((n) => (
                <div
                  key={n.id}
                  className="w-full bg-blue-950/40 border border-blue-500/40 p-3 rounded-lg text-xs text-blue-200"
                >
                  <div className="flex items-center gap-1.5 font-semibold">
                    <CheckCircle2 className="w-3.5 h-3.5 text-blue-400" />
                    <span>{n.data.label}</span>
                  </div>
                  <div className="text-[10px] text-slate-400 mt-1">CPT Code: {n.data.code}</div>
                </div>
              ))}

            {graph.nodes
              .filter((n) => n.type === "missingNode")
              .map((n) => (
                <div
                  key={n.id}
                  className="w-full bg-rose-950/40 border-2 border-dashed border-rose-500 p-3.5 rounded-lg text-xs text-rose-200 animate-pulse"
                >
                  <div className="flex items-center gap-1.5 font-bold text-rose-400">
                    <ShieldAlert className="w-4 h-4" />
                    <span>{n.data.label}</span>
                  </div>
                  <div className="text-[11px] text-slate-300 mt-1">{n.data.details}</div>
                  <span className="inline-block mt-2 text-[9px] font-mono px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 border border-rose-500/30">
                    EVIDENCE_GAP_DETECTED
                  </span>
                </div>
              ))}
          </div>
        </div>
      </div>
    </div>
  );
}
