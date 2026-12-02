"use client";

import React, { useState } from "react";
import { api } from "@/lib/api";
import { FileUp, Sparkles, X, CheckCircle2, ShieldCheck, Loader2, FileText } from "lucide-react";

interface DocumentUploadModalProps {
  isOpen: boolean;
  onClose: () => void;
}

const PRESET_REPORTS = [
  {
    title: "Preset 1: Emergency CT (Unexplained Absence)",
    text: "Abdominal CT with IV Contrast on August 22, 2026. Bilateral renal structures evaluated. The left kidney is present and intact. Non-visualization and definitive absence of the right renal structure is noted with empty renal fossa. No previous surgical clips or excision notes provided on intake."
  },
  {
    title: "Preset 2: Documented Post-Operative Nephrectomy",
    text: "Post-operative renal ultrasound dated July 15, 2025. Left kidney intact, measuring 11.2 cm in bipolar length with normal parenchyma. The right kidney is surgically absent status post radical right nephrectomy for renal cell carcinoma. Surgical clips visualized in right renal fossa."
  },
  {
    title: "Preset 3: Normal Multiorgan Screening",
    text: "Comprehensive abdominal ultrasound dated January 10, 2024. Normal bilateral kidneys visualized without hydronephrosis or focal mass. Hepatic parenchyma normal in echogenicity. Spleen and pancreas visualized and unremarkable."
  }
];

export function DocumentUploadModal({ isOpen, onClose }: DocumentUploadModalProps) {
  const [docText, setDocText] = useState(PRESET_REPORTS[0].text);
  const [docTitle, setDocTitle] = useState("Synthetic CT Imaging Narrative");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any | null>(null);

  if (!isOpen) return null;

  const handleAnalyze = async () => {
    if (!docText.trim()) return;
    setLoading(true);
    try {
      const res = await api.analyzeDocumentText(docText, docTitle);
      setResult(res);
    } catch (err: any) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
      <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-3xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
        {/* Modal Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-800">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
              <FileUp className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-semibold text-white">
                Medical NLP Document Intelligence
              </h3>
              <p className="text-xs text-slate-400">
                Analyze synthetic clinical narratives, extract entities & normalize organ states
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 overflow-y-auto space-y-5 flex-1">
          {/* Preset Buttons */}
          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-2">
              Select a Synthetic Clinical Report Preset:
            </label>
            <div className="flex flex-wrap gap-2">
              {PRESET_REPORTS.map((preset, idx) => (
                <button
                  key={idx}
                  onClick={() => {
                    setDocText(preset.text);
                    setDocTitle(preset.title);
                    setResult(null);
                  }}
                  className="text-xs px-3 py-1.5 rounded-lg bg-slate-800/80 hover:bg-indigo-600/20 text-slate-300 hover:text-indigo-300 border border-slate-700 hover:border-indigo-500/40 transition-colors flex items-center gap-1.5"
                >
                  <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
                  {preset.title.split(":")[0]}
                </button>
              ))}
            </div>
          </div>

          {/* Text Area */}
          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1.5">
              Clinical Narrative Text:
            </label>
            <textarea
              rows={4}
              value={docText}
              onChange={(e) => setDocText(e.target.value)}
              className="w-full bg-slate-950/80 border border-slate-700/80 rounded-xl p-3.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 font-mono leading-relaxed"
              placeholder="Paste clinical report narrative or operative note..."
            />
          </div>

          <div className="flex justify-end">
            <button
              onClick={handleAnalyze}
              disabled={loading || !docText.trim()}
              className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-2 shadow-lg shadow-indigo-500/20 transition-colors disabled:opacity-50"
            >
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
              Execute Medical NLP Extraction
            </button>
          </div>

          {/* Extracted NLP Results */}
          {result && (
            <div className="bg-slate-950/80 border border-slate-800 rounded-xl p-5 space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <span className="text-xs font-semibold text-indigo-400 uppercase tracking-wider">
                  Extracted Organ Findings & Normalization
                </span>
                <span className="text-[10px] font-mono text-slate-400">
                  Pipeline: {result.pipeline_version}
                </span>
              </div>

              {/* Organ Findings */}
              <div className="space-y-2">
                {result.organ_findings?.map((f: any, idx: number) => {
                  const isAbsent = f.status === "ABSENT";
                  const isUncertain = f.status === "UNCERTAIN";
                  return (
                    <div
                      key={idx}
                      className="p-3 rounded-lg bg-slate-900 border border-slate-800 flex items-start justify-between gap-3 text-xs"
                    >
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="font-bold text-white">{f.organ}</span>
                          <span
                            className={`text-[10px] px-2 py-0.5 rounded font-mono font-medium ${
                              isAbsent
                                ? "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                                : isUncertain
                                ? "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                                : "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                            }`}
                          >
                            STATUS: {f.status}
                          </span>
                          <span className="text-[10px] text-slate-400">
                            (Certainty: {f.certainty})
                          </span>
                        </div>
                        <p className="text-[11px] text-slate-300 italic mb-1">
                          "{f.source_sentence}"
                        </p>
                        <p className="text-[10px] text-indigo-300/80">
                          {f.explanation}
                        </p>
                      </div>
                    </div>
                  );
                })}
              </div>

              {/* Named Entities */}
              {result.entities?.length > 0 && (
                <div className="pt-2">
                  <div className="text-[11px] font-semibold text-slate-400 mb-2">
                    Identified Clinical Named Entities:
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {result.entities.map((ent: any, idx: number) => (
                      <span
                        key={idx}
                        className="text-[10px] px-2 py-1 rounded bg-slate-900 text-slate-200 border border-slate-700/80 flex items-center gap-1.5"
                      >
                        <span className="font-mono text-indigo-400">{ent.entity_type}:</span>
                        <span>{ent.text}</span>
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
