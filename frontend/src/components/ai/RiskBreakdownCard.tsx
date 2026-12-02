"use client";

import React from "react";
import { AIAnalysisResult } from "@/types";
import { ShieldAlert, ShieldCheck, AlertTriangle, Cpu, FileText } from "lucide-react";

interface RiskBreakdownCardProps {
  analysis: AIAnalysisResult;
}

export function RiskBreakdownCard({ analysis }: RiskBreakdownCardProps) {
  const isHighRisk = analysis.risk_category === "HIGH_RISK";
  const isReview = analysis.risk_category === "REVIEW_REQUIRED";

  const badgeColor = isHighRisk
    ? "bg-rose-500/10 text-rose-400 border-rose-500/30"
    : isReview
    ? "bg-amber-500/10 text-amber-400 border-amber-500/30"
    : "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";

  const meterColor = isHighRisk
    ? "bg-rose-500"
    : isReview
    ? "bg-amber-500"
    : "bg-emerald-500";

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2.5">
          {isHighRisk ? (
            <ShieldAlert className="w-5 h-5 text-rose-400" />
          ) : isReview ? (
            <AlertTriangle className="w-5 h-5 text-amber-400" />
          ) : (
            <ShieldCheck className="w-5 h-5 text-emerald-400" />
          )}
          <h3 className="text-sm font-semibold text-white">
            ORBIT Hybrid Anomaly Risk Assessment
          </h3>
        </div>
        <span
          className={`text-xs px-2.5 py-1 rounded-full font-medium border ${badgeColor}`}
        >
          {analysis.classification.replace(/_/g, " ")}
        </span>
      </div>

      {/* Score Meter */}
      <div className="bg-slate-950/60 border border-slate-800/80 rounded-lg p-4 mb-4">
        <div className="flex items-end justify-between mb-2">
          <div>
            <div className="text-[11px] font-mono uppercase tracking-wider text-slate-400">
              Prototype Anomaly Risk Score
            </div>
            <div className="text-2xl font-bold text-white tracking-tight">
              {analysis.risk_score}
              <span className="text-xs font-normal text-slate-500 ml-1">/ 100</span>
            </div>
          </div>
          <div className="text-right">
            <div className="text-[11px] text-slate-400">Isolation Forest Signal</div>
            <div className="text-xs font-mono font-semibold text-indigo-400">
              {(analysis.ml_anomaly_score * 100).toFixed(1)}% anomaly probability
            </div>
          </div>
        </div>

        <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
          <div
            className={`h-full ${meterColor} transition-all duration-500 rounded-full`}
            style={{ width: `${Math.max(5, analysis.risk_score)}%` }}
          />
        </div>
      </div>

      {/* Itemized Contributing Factors */}
      <div className="space-y-2 mb-4">
        <div className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
          Explainable Factor Breakdown
        </div>
        {analysis.contributing_factors?.length ? (
          analysis.contributing_factors.map((f, idx) => (
            <div
              key={idx}
              className="flex items-start justify-between gap-3 text-xs bg-slate-950/40 border border-slate-800/60 p-2.5 rounded-lg"
            >
              <div className="flex items-start gap-2">
                <span className="text-indigo-400 mt-0.5">•</span>
                <span className="text-slate-300">{f.description}</span>
              </div>
              <span className="font-mono font-semibold text-rose-400 shrink-0 bg-rose-500/10 px-1.5 py-0.5 rounded border border-rose-500/20">
                +{f.weight}
              </span>
            </div>
          ))
        ) : (
          <div className="text-xs text-slate-400 italic">
            Zero anomalous contributing factors detected.
          </div>
        )}
      </div>

      {/* Recommendation */}
      <div className="bg-indigo-950/20 border border-indigo-500/20 rounded-lg p-3 text-xs text-slate-300 flex items-start gap-2.5">
        <Cpu className="w-4 h-4 text-indigo-400 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold text-indigo-300 mr-1">AI Recommendation:</span>
          {analysis.recommendation}
        </div>
      </div>
    </div>
  );
}
