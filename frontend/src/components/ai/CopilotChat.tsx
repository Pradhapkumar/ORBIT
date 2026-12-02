"use client";

import React, { useState } from "react";
import { api } from "@/lib/api";
import { CopilotResponse } from "@/types";
import { Bot, Send, Sparkles, FileText, Building2, Calendar, ShieldCheck, Loader2 } from "lucide-react";

interface CopilotChatProps {
  patientId: string;
}

const QUICK_QUESTIONS = [
  "What changed in this patient's health?",
  "Why is this case high risk?",
  "Show kidney history.",
  "What evidence is missing?"
];

export function CopilotChat({ patientId }: CopilotChatProps) {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<CopilotResponse | null>(null);

  const handleAsk = async (questionText: string) => {
    if (!questionText.trim()) return;
    setLoading(true);
    setQuery(questionText);
    try {
      const res = await api.queryClinicalCopilot(patientId, questionText);
      setResponse(res);
    } catch (err: any) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2.5">
          <div className="p-1.5 rounded-lg bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
            <Bot className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-white">
              ORBIT Grounded Clinical Copilot
            </h3>
            <p className="text-[11px] text-slate-400">
              Grounded strictly in authorized multi-hospital longitudinal records
            </p>
          </div>
        </div>
        <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 flex items-center gap-1">
          <ShieldCheck className="w-3 h-3" /> Grounded & Verified
        </span>
      </div>

      {/* Suggested Quick Questions */}
      <div className="flex flex-wrap gap-1.5 mb-4">
        {QUICK_QUESTIONS.map((q) => (
          <button
            key={q}
            onClick={() => handleAsk(q)}
            disabled={loading}
            className="text-[11px] px-2.5 py-1 rounded-full bg-slate-800/80 hover:bg-indigo-600/20 text-slate-300 hover:text-indigo-300 border border-slate-700/60 hover:border-indigo-500/40 transition-colors flex items-center gap-1"
          >
            <Sparkles className="w-3 h-3 text-indigo-400" />
            {q}
          </button>
        ))}
      </div>

      {/* Answer Container */}
      {response && (
        <div className="bg-slate-950/60 border border-slate-800/80 rounded-lg p-4 mb-4 space-y-3">
          <div className="text-xs font-semibold text-indigo-400">
            Query: <span className="text-slate-300 font-normal">{response.query}</span>
          </div>

          <div className="text-xs text-slate-200 leading-relaxed whitespace-pre-line border-l-2 border-indigo-500/50 pl-3">
            {response.answer}
          </div>

          {/* Citations */}
          {response.citations?.length > 0 && (
            <div className="pt-2 border-t border-slate-800/60">
              <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                Retrieved Supporting Evidence
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {response.citations.map((c, idx) => (
                  <div
                    key={idx}
                    className="flex items-center gap-2 p-2 rounded bg-slate-900/80 border border-slate-800 text-[11px] text-slate-300"
                  >
                    <FileText className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
                    <div className="truncate flex-1">
                      <div className="font-medium text-white truncate">{c.title || "Clinical Record"}</div>
                      <div className="text-[10px] text-slate-400 flex items-center gap-2">
                        <span>{c.hospital}</span>
                        <span>•</span>
                        <span>{c.date}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Input Box */}
      <div className="flex gap-2">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleAsk(query)}
          placeholder="Ask a clinical question about this patient's history..."
          className="flex-1 bg-slate-950/80 border border-slate-700/80 rounded-lg px-3.5 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
        />
        <button
          onClick={() => handleAsk(query)}
          disabled={loading || !query.trim()}
          className="px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center gap-1.5 disabled:opacity-50 transition-colors"
        >
          {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
          Ask
        </button>
      </div>
    </div>
  );
}
