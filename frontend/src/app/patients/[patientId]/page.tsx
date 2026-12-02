"use client";

import React, { use } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";
import { getRiskBadgeClass, formatDate } from "@/lib/utils";
import {
  User,
  Activity,
  Calendar,
  Phone,
  Mail,
  MapPin,
  HeartPulse,
  Clock,
  FileText,
  ShieldCheck,
  AlertTriangle,
  FileCheck2,
  Stethoscope,
  ArrowRight,
  ChevronRight
} from "lucide-react";

export default function PatientProfilePage({ params }: { params: Promise<{ patientId: string }> }) {
  const resolvedParams = use(params);
  const patientId = decodeURIComponent(resolvedParams.patientId);

  const { data: patient, isLoading, error } = useQuery({
    queryKey: ["patient", patientId],
    queryFn: () => api.getPatient(patientId),
  });

  if (isLoading) {
    return (
      <AppShell>
        <div className="p-12 text-center">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent mx-auto mb-3" />
          <p className="text-xs text-slate-400">Loading patient profile from ledger...</p>
        </div>
      </AppShell>
    );
  }

  if (error || !patient) {
    return (
      <AppShell>
        <div className="rounded-2xl border border-rose-500/30 bg-rose-500/10 p-8 text-center">
          <AlertTriangle className="h-8 w-8 text-rose-400 mx-auto mb-2" />
          <h2 className="text-base font-bold text-white">Patient Record Not Found</h2>
          <p className="text-xs text-slate-400 mt-1">Could not locate ledger entries for identifier &quot;{patientId}&quot;.</p>
          <Link href="/patients" className="mt-4 inline-block px-4 py-2 rounded-xl bg-slate-800 text-xs font-semibold text-white">
            Return to Patients Directory
          </Link>
        </div>
      </AppShell>
    );
  }

  const isAnomaly = patient.risk_status === "HIGH_RISK";

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Breadcrumb */}
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Link href="/patients" className="hover:text-slate-300 transition-colors">
            Patients
          </Link>
          <ChevronRight className="h-3.5 w-3.5" />
          <span className="text-slate-300 font-mono">{patient.patient_id}</span>
        </div>

        {/* Patient Hero Card */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 backdrop-blur-md">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
            <div className="flex items-start gap-4">
              <div className="h-16 w-16 rounded-2xl bg-gradient-to-br from-indigo-500 to-purple-600 p-0.5 shadow-xl shrink-0">
                <div className="h-full w-full bg-slate-950 rounded-[14px] flex items-center justify-center">
                  <User className="h-8 w-8 text-indigo-400" />
                </div>
              </div>

              <div>
                <div className="flex flex-wrap items-center gap-2.5">
                  <h1 className="text-2xl font-bold text-white">
                    {patient.first_name} {patient.last_name}
                  </h1>
                  <span className="font-mono text-xs px-2.5 py-0.5 rounded-lg bg-slate-800 text-slate-300 border border-slate-700">
                    {patient.patient_id}
                  </span>
                  <span
                    className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-lg text-xs font-semibold border ${getRiskBadgeClass(
                      patient.risk_status
                    )}`}
                  >
                    {isAnomaly ? <AlertTriangle className="h-3 w-3" /> : <ShieldCheck className="h-3 w-3" />}
                    <span>{patient.risk_status.replace("_", " ")}</span>
                  </span>
                </div>

                <div className="flex flex-wrap items-center gap-x-4 gap-y-1.5 mt-2 text-xs text-slate-400">
                  <div className="flex items-center gap-1.5">
                    <Calendar className="h-3.5 w-3.5 text-slate-500" />
                    <span>DOB: {patient.date_of_birth}</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <span className="capitalize">{patient.gender.toLowerCase()}</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <span>Blood Group: <strong className="text-slate-200">{patient.blood_group}</strong></span>
                  </div>
                  {patient.current_hospital_name && (
                    <div className="flex items-center gap-1.5 text-indigo-300">
                      <span>Primary: {patient.current_hospital_name}</span>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Quick Action Navigation Tabs */}
            <div className="flex items-center gap-3">
              <Link
                href={`/patients/${patient.patient_id}/timeline`}
                className="px-4 py-2.5 rounded-xl border border-slate-700 bg-slate-800 hover:bg-slate-750 font-semibold text-xs text-white transition-colors flex items-center gap-2 shadow-sm"
              >
                <Clock className="h-4 w-4 text-indigo-400" />
                <span>Medical Timeline</span>
              </Link>
              <Link
                href={`/patients/${patient.patient_id}/organs`}
                className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 font-semibold text-xs text-white transition-all shadow-lg shadow-indigo-600/20 flex items-center gap-2"
              >
                <HeartPulse className="h-4 w-4" />
                <span>Organ Health Matrix</span>
              </Link>
            </div>
          </div>
        </div>

        {/* Highlight Anomaly Notice if high risk */}
        {isAnomaly && (
          <div className="rounded-2xl border border-rose-500/40 bg-rose-950/20 p-5 space-y-2">
            <div className="flex items-center gap-2 text-rose-400 font-bold text-sm">
              <AlertTriangle className="h-4 w-4" />
              <span>Unexplained Organ Traceability Anomaly Detected</span>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              Longitudinal tracking detected an organ-state transition from <strong className="text-emerald-400">PRESENT (2024–2025)</strong> to <strong className="text-rose-400">ABSENT (2026)</strong> at Pacific Surgical Care without corresponding CPT procedure code or signed surgical authorization.
            </p>
            <div className="pt-2 flex items-center gap-3">
              <Link
                href={`/patients/${patient.patient_id}/organs`}
                className="text-xs font-semibold text-rose-400 hover:text-rose-300 underline flex items-center gap-1"
              >
                <span>Inspect Anomaly Evidence & Organ Ledger</span>
                <ArrowRight className="h-3 w-3" />
              </Link>
            </div>
          </div>
        )}

        {/* Stats Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4">
            <p className="text-[11px] font-medium text-slate-400">Total Encounters</p>
            <p className="text-xl font-bold text-white mt-1">{patient.total_encounters ?? 3}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4">
            <p className="text-[11px] font-medium text-slate-400">Documented Procedures</p>
            <p className="text-xl font-bold text-white mt-1">{patient.total_procedures ?? 1}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4">
            <p className="text-[11px] font-medium text-slate-400">Diagnostic Reports</p>
            <p className="text-xl font-bold text-white mt-1">{patient.total_reports ?? 3}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4">
            <p className="text-[11px] font-medium text-slate-400">Active Consents</p>
            <p className="text-xl font-bold text-emerald-400 mt-1">{patient.active_consents_count ?? 1}</p>
          </div>
        </div>

        {/* Clinical Summary Panels */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Key Medical Conditions */}
          <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 space-y-4">
            <div className="flex items-center gap-2">
              <Activity className="h-4 w-4 text-indigo-400" />
              <h2 className="text-sm font-bold text-white">Documented Clinical Conditions</h2>
            </div>
            <div className="flex flex-wrap gap-2">
              {patient.key_conditions?.length ? (
                patient.key_conditions.map((c: string) => (
                  <span
                    key={c}
                    className="px-3 py-1.5 rounded-xl bg-slate-800/80 border border-slate-700 text-xs font-medium text-slate-200"
                  >
                    {c}
                  </span>
                ))
              ) : (
                <p className="text-xs text-slate-500">No active chronic conditions documented.</p>
              )}
            </div>
          </div>

          {/* Allergies & Sensitivities */}
          <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 space-y-4">
            <div className="flex items-center gap-2">
              <AlertTriangle className="h-4 w-4 text-amber-400" />
              <h2 className="text-sm font-bold text-white">Known Allergies & Sensitivities</h2>
            </div>
            <div className="flex flex-wrap gap-2">
              {patient.allergies?.length ? (
                patient.allergies.map((a: string) => (
                  <span
                    key={a}
                    className="px-3 py-1.5 rounded-xl bg-amber-500/10 border border-amber-500/30 text-xs font-medium text-amber-300"
                  >
                    {a}
                  </span>
                ))
              ) : (
                <p className="text-xs text-slate-500">No known drug or environmental allergies.</p>
              )}
            </div>
          </div>
        </div>

        {/* Contact & Demographics */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 space-y-4">
          <h2 className="text-sm font-bold text-white">Contact & Demographics</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs text-slate-300">
            <div className="flex items-center gap-2.5">
              <Phone className="h-4 w-4 text-slate-500" />
              <span>{patient.phone || "Not specified"}</span>
            </div>
            <div className="flex items-center gap-2.5">
              <Mail className="h-4 w-4 text-slate-500" />
              <span>{patient.email || "Not specified"}</span>
            </div>
            <div className="flex items-center gap-2.5">
              <MapPin className="h-4 w-4 text-slate-500" />
              <span>{patient.address || "Springfield"}</span>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
