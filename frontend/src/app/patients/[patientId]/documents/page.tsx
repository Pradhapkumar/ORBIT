"use client";

import React, { useState, use } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { useMutation } from "@tanstack/react-query";
import { api } from "@/lib/api";
import Link from "next/link";
import {
  FileText,
  ArrowLeft,
  ArrowRight,
  GitCompare,
  CheckCircle2,
  AlertTriangle,
  Loader2,
  Sparkles,
  Shield,
  Layers,
} from "lucide-react";

export default function PatientDocumentsPage({
  params,
}: {
  params: Promise<{ patientId: string }>;
}) {
  const resolvedParams = use(params);
  const patientId = resolvedParams.patientId;

  const [docA, setDocA] = useState<string>(
    "Patient underwent abdominal ultrasound examination. Bilateral kidneys are present, normal cortical echogenicity, no focal lesions or hydronephrosis. Normal baseline study."
  );
  const [docB, setDocB] = useState<string>(
    "Abdominal CT scan performed on current encounter. Right kidney absent; empty right renal fossa. Left kidney intact. No surgical scar or documented nephrectomy in attached records."
  );
  const [labelA, setLabelA] = useState<string>("Ultrasound Report (Baseline 2024)");
  const [labelB, setLabelB] = useState<string>("CT Scan Report (Follow-up 2026)");

  const compareMutation = useMutation({
    mutationFn: (data: any) => api.compareDocuments(data),
  });

  const handleCompare = () => {
    compareMutation.mutate({
      document_a: docA,
      document_b: docB,
      label_a: labelA,
      label_b: labelB,
    });
  };

  React.useEffect(() => {
    handleCompare();
  }, []);

  const result = compareMutation.data;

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
            <FileText className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white tracking-tight">
              Medical Document Intelligence & Version Comparison
            </h1>
            <p className="text-xs text-slate-400">
              Automated clinical entity extraction, prompt-injection sanitization, and structured document diff classification.
            </p>
          </div>
        </div>

        {/* Two-Pane Document Input Editor */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Document A */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-3">
            <div className="flex items-center justify-between">
              <input
                type="text"
                value={labelA}
                onChange={(e) => setLabelA(e.target.value)}
                className="bg-transparent border-b border-slate-700 text-xs font-bold text-white focus:outline-none focus:border-indigo-500 pb-1"
              />
              <span className="text-[10px] text-slate-400 font-mono">Reference Document</span>
            </div>
            <textarea
              rows={6}
              value={docA}
              onChange={(e) => setDocA(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs text-slate-200 focus:outline-none focus:border-indigo-500 leading-relaxed font-mono resize-none"
            />
          </div>

          {/* Document B */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-3">
            <div className="flex items-center justify-between">
              <input
                type="text"
                value={labelB}
                onChange={(e) => setLabelB(e.target.value)}
                className="bg-transparent border-b border-slate-700 text-xs font-bold text-white focus:outline-none focus:border-indigo-500 pb-1"
              />
              <span className="text-[10px] text-slate-400 font-mono">Comparison Document</span>
            </div>
            <textarea
              rows={6}
              value={docB}
              onChange={(e) => setDocB(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs text-slate-200 focus:outline-none focus:border-indigo-500 leading-relaxed font-mono resize-none"
            />
          </div>
        </div>

        <div className="flex justify-end">
          <button
            onClick={handleCompare}
            disabled={compareMutation.isPending}
            className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-2 shadow-lg shadow-indigo-500/20 disabled:opacity-50 transition-colors"
          >
            {compareMutation.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <GitCompare className="w-4 h-4" />}
            Execute Clinical Document Diff Scan
          </button>
        </div>

        {/* Comparison Results Card */}
        {result && (
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6 space-y-5">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-indigo-400" />
                <h3 className="text-sm font-bold text-white">Document Comparison Analysis</h3>
              </div>
              <span className={`text-xs font-bold px-3 py-1 rounded-full border ${
                result.classification === "SIGNIFICANT_CHANGE" || result.classification === "CONFLICT"
                  ? "bg-rose-500/10 text-rose-400 border-rose-500/30"
                  : "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
              }`}>
                {result.classification?.replace(/_/g, " ")}
              </span>
            </div>

            <p className="text-xs text-slate-300 leading-relaxed bg-slate-950/60 p-3.5 rounded-xl border border-slate-800">
              {result.summary}
            </p>

            {/* Organ Changes */}
            {result.organ_changes?.length > 0 && (
              <div className="space-y-2">
                <h4 className="text-xs font-bold text-slate-300">Organ Status Statement Shifts</h4>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {result.organ_changes.map((oc: any, idx: number) => (
                    <div key={idx} className="p-3 bg-slate-950 border border-slate-800 rounded-xl flex items-center justify-between">
                      <div>
                        <p className="text-xs font-bold text-white">{oc.organ}</p>
                        <p className="text-[11px] text-slate-400 mt-0.5">
                          {oc.previous} → <span className="text-rose-400 font-bold">{oc.current}</span>
                        </p>
                      </div>
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-rose-500/10 text-rose-400 border border-rose-500/20">
                        {oc.significance} IMPACT
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Entities Added / Removed */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
              <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-2">
                <p className="text-xs font-bold text-emerald-400">Newly Introduced Clinical Entities ({result.added_entities?.length || 0})</p>
                <div className="flex flex-wrap gap-1.5">
                  {result.added_entities?.map((ent: string, idx: number) => (
                    <span key={idx} className="text-[11px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-300 border border-emerald-500/20 font-mono">
                      + {ent}
                    </span>
                  ))}
                </div>
              </div>

              <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-2">
                <p className="text-xs font-bold text-slate-400">Entities Absent in Current Version ({result.removed_entities?.length || 0})</p>
                <div className="flex flex-wrap gap-1.5">
                  {result.removed_entities?.map((ent: string, idx: number) => (
                    <span key={idx} className="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700 font-mono">
                      - {ent}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div className="p-3 bg-indigo-500/5 border border-indigo-500/20 rounded-xl flex items-start gap-2">
              <Shield className="w-4 h-4 text-indigo-400 flex-shrink-0 mt-0.5" />
              <p className="text-[11px] text-slate-400 leading-relaxed">
                {result.disclaimer}
              </p>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
