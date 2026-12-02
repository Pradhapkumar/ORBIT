"use client";

import React, { use, useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";
import { TimelineEvent } from "@/types";
import { formatDate } from "@/lib/utils";
import {
  Clock,
  ChevronRight,
  Stethoscope,
  Pill,
  FileText,
  Scan,
  Scissors,
  Activity,
  HeartPulse,
  Building2,
  Filter,
  CheckCircle2,
  Calendar,
  AlertCircle
} from "lucide-react";

export default function PatientTimelinePage({ params }: { params: Promise<{ patientId: string }> }) {
  const resolvedParams = use(params);
  const patientId = decodeURIComponent(resolvedParams.patientId);

  const [filterType, setFilterType] = useState<string>("ALL");

  const { data: patient } = useQuery({
    queryKey: ["patient", patientId],
    queryFn: () => api.getPatient(patientId),
  });

  const { data: timeline, isLoading, error } = useQuery<TimelineEvent[]>({
    queryKey: ["timeline", patientId],
    queryFn: () => api.getPatientTimeline(patientId),
  });

  const filterOptions = [
    { type: "ALL", label: "All Events" },
    { type: "VISIT", label: "Encounters" },
    { type: "DIAGNOSIS", label: "Diagnoses" },
    { type: "MEDICATION", label: "Medications" },
    { type: "LAB", label: "Labs & Vitals" },
    { type: "IMAGING", label: "Imaging & Scans" },
    { type: "PROCEDURE", label: "Procedures" },
    { type: "ORGAN_STATUS", label: "Organ Traces" },
  ];

  const filteredEvents = timeline?.filter((e) => {
    if (filterType === "ALL") return true;
    return e.type === filterType;
  });

  const getEventIcon = (type: string) => {
    switch (type) {
      case "VISIT":
        return <Stethoscope className="h-4 w-4 text-indigo-400" />;
      case "DIAGNOSIS":
        return <FileText className="h-4 w-4 text-amber-400" />;
      case "MEDICATION":
        return <Pill className="h-4 w-4 text-emerald-400" />;
      case "LAB":
        return <Activity className="h-4 w-4 text-cyan-400" />;
      case "IMAGING":
        return <Scan className="h-4 w-4 text-purple-400" />;
      case "PROCEDURE":
        return <Scissors className="h-4 w-4 text-rose-400" />;
      case "ORGAN_STATUS":
        return <HeartPulse className="h-4 w-4 text-pink-400" />;
      default:
        return <Calendar className="h-4 w-4 text-slate-400" />;
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Breadcrumb & Navigation */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-5">
          <div>
            <div className="flex items-center gap-2 text-xs text-slate-500 mb-1">
              <Link href="/patients" className="hover:text-slate-300 transition-colors">
                Patients
              </Link>
              <ChevronRight className="h-3.5 w-3.5" />
              <Link href={`/patients/${patientId}`} className="hover:text-slate-300 transition-colors font-mono">
                {patientId}
              </Link>
              <ChevronRight className="h-3.5 w-3.5" />
              <span className="text-slate-300">Longitudinal Timeline</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2.5">
              <span>Medical History Timeline</span>
              {patient && (
                <span className="text-sm font-normal text-slate-400">
                  — {patient.first_name} {patient.last_name}
                </span>
              )}
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Aggregated chronological clinical milestones from all connected hospitals.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Link
              href={`/patients/${patientId}/organs`}
              className="px-3.5 py-2 rounded-xl bg-slate-900 border border-slate-800 hover:border-indigo-500/30 text-xs font-semibold text-indigo-400 hover:text-indigo-300 transition-colors flex items-center gap-1.5"
            >
              <HeartPulse className="h-4 w-4" />
              <span>Switch to Organ Matrix</span>
            </Link>
          </div>
        </div>

        {/* Category Filters */}
        <div className="flex flex-wrap items-center gap-2">
          {filterOptions.map((opt) => (
            <button
              key={opt.type}
              onClick={() => setFilterType(opt.type)}
              className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-all ${
                filterType === opt.type
                  ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/20"
                  : "bg-slate-900/80 border border-slate-800 text-slate-400 hover:bg-slate-800 hover:text-slate-200"
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>

        {/* Timeline Stream */}
        <div className="space-y-4">
          {isLoading ? (
            <div className="p-12 text-center">
              <div className="h-8 w-8 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent mx-auto mb-3" />
              <p className="text-xs text-slate-400">Compiling multi-hospital timeline...</p>
            </div>
          ) : filteredEvents?.length === 0 ? (
            <div className="p-12 text-center rounded-2xl border border-slate-800 bg-slate-900/40">
              <Clock className="h-8 w-8 text-slate-600 mx-auto mb-2" />
              <p className="text-sm font-semibold text-slate-300">No events for selected category</p>
              <p className="text-xs text-slate-500 mt-1">Select &quot;All Events&quot; to view complete chronological history</p>
            </div>
          ) : (
            <div className="relative pl-6 sm:pl-8 space-y-6 before:absolute before:left-3 sm:before:left-4 before:top-3 before:bottom-3 before:w-0.5 before:bg-slate-800">
              {filteredEvents?.map((event, idx) => (
                <div key={event.id || idx} className="relative group">
                  {/* Timeline bullet node */}
                  <div className="absolute -left-6 sm:-left-8 top-1.5 h-6 w-6 rounded-full bg-slate-950 border-2 border-slate-800 group-hover:border-indigo-500 flex items-center justify-center transition-colors">
                    <div className="h-2 w-2 rounded-full bg-indigo-400" />
                  </div>

                  {/* Event Card */}
                  <div className="rounded-2xl border border-slate-800/80 bg-slate-900/50 p-4 sm:p-5 hover:border-slate-700 hover:bg-slate-900/80 transition-all shadow-md">
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
                      <div className="flex items-center gap-2">
                        <div className="p-1.5 rounded-lg bg-slate-800 border border-slate-700">
                          {getEventIcon(event.type)}
                        </div>
                        <span className="font-bold text-sm text-white">{event.title}</span>
                        <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">
                          {event.type}
                        </span>
                      </div>

                      <div className="flex items-center gap-2 text-xs text-slate-400 font-mono">
                        <Calendar className="h-3.5 w-3.5 text-slate-500" />
                        <span>{formatDate(event.date)}</span>
                      </div>
                    </div>

                    <p className="text-xs text-slate-300 leading-relaxed">{event.description}</p>

                    <div className="mt-3 pt-3 border-t border-slate-800/60 flex flex-wrap items-center justify-between gap-2 text-[11px]">
                      <div className="flex items-center gap-1.5 text-slate-400">
                        <Building2 className="h-3.5 w-3.5 text-indigo-400" />
                        <span className="font-medium text-slate-300">{event.hospital_name}</span>
                        <span className="font-mono text-[10px] text-slate-500">({event.hospital_code})</span>
                      </div>

                      {event.reference_id && (
                        <span className="font-mono text-[10px] text-slate-500">
                          Ref: {event.reference_id}
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}
