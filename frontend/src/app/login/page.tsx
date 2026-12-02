"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";
import { Role } from "@/types";
import {
  Activity,
  Shield,
  Stethoscope,
  Scale,
  Building2,
  User as UserIcon,
  Sparkles,
  ArrowRight,
  Lock,
  Mail,
  AlertCircle
} from "lucide-react";

export default function LoginPage() {
  const router = useRouter();
  const { login, switchDemoRole, isLoading } = useAuth();
  
  const [usernameOrEmail, setUsernameOrEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleManualLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(usernameOrEmail, password);
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message || "Failed to log in. Please check credentials.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleDemoLogin = async (role: Role) => {
    setError(null);
    setSubmitting(true);
    try {
      await switchDemoRole(role);
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message || "Demo login failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const demoAccounts: { role: Role; label: string; name: string; desc: string; icon: any; color: string }[] = [
    {
      role: "DOCTOR",
      label: "Clinical Doctor",
      name: "Dr. Christopher House",
      desc: "Full patient timeline, encounter entry & organ matrix view",
      icon: Stethoscope,
      color: "border-indigo-500/30 hover:border-indigo-500 bg-indigo-500/5 hover:bg-indigo-500/10 text-indigo-400"
    },
    {
      role: "REGULATOR",
      label: "Regulatory Officer",
      name: "Officer Jane Vance",
      desc: "Cross-hospital compliance dashboard, audits & anomaly reviews",
      icon: Scale,
      color: "border-amber-500/30 hover:border-amber-500 bg-amber-500/5 hover:bg-amber-500/10 text-amber-400"
    },
    {
      role: "HOSPITAL_ADMIN",
      label: "Hospital Admin",
      name: "Richard Sterling",
      desc: "Hospital registry, clinical metadata & institutional audit logs",
      icon: Building2,
      color: "border-cyan-500/30 hover:border-cyan-500 bg-cyan-500/5 hover:bg-cyan-500/10 text-cyan-400"
    },
    {
      role: "PATIENT",
      label: "Patient",
      name: "Sarah Jenkins (PAT-1001)",
      desc: "Self-service health profile, organ status & consent management",
      icon: UserIcon,
      color: "border-emerald-500/30 hover:border-emerald-500 bg-emerald-500/5 hover:bg-emerald-500/10 text-emerald-400"
    },
  ];

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col justify-center py-12 sm:px-6 lg:px-8 relative overflow-hidden">
      {/* Background glow effects */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-96 h-96 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute bottom-1/4 right-1/4 w-80 h-80 bg-purple-500/10 rounded-full blur-3xl pointer-events-none" />

      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center z-10">
        <div className="inline-flex h-14 w-14 rounded-2xl bg-gradient-to-br from-indigo-500 via-purple-500 to-pink-500 p-0.5 shadow-2xl shadow-indigo-500/30 mb-4">
          <div className="h-full w-full bg-slate-950 rounded-[14px] flex items-center justify-center">
            <Activity className="h-8 w-8 text-indigo-400" />
          </div>
        </div>
        <h2 className="text-3xl font-bold tracking-tight bg-gradient-to-r from-white via-slate-100 to-slate-300 bg-clip-text text-transparent">
          ORBIT
        </h2>
        <p className="mt-1 text-sm font-medium text-indigo-400">
          AI-Powered Patient Health & Organ Traceability System
        </p>
        <p className="mt-2 text-xs text-slate-400 max-w-sm mx-auto">
          Phase 1 Foundation • Multi-Hospital Longitudinal Ledger & Organ Continuity
        </p>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-2xl px-4 z-10">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-6 sm:p-8 backdrop-blur-xl shadow-2xl space-y-6">
          {error && (
            <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-3.5 flex items-center gap-3 text-xs text-rose-300">
              <AlertCircle className="h-4 w-4 shrink-0 text-rose-400" />
              <span>{error}</span>
            </div>
          )}

          {/* 1-Click Quick Demo Switcher */}
          <div>
            <div className="flex items-center gap-2 mb-3">
              <Sparkles className="h-4 w-4 text-amber-400" />
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-300">
                1-Click Quick Demo Logins
              </h3>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {demoAccounts.map((demo) => {
                const Icon = demo.icon;
                return (
                  <button
                    key={demo.role}
                    type="button"
                    disabled={submitting}
                    onClick={() => handleDemoLogin(demo.role)}
                    className={`p-3.5 rounded-xl border text-left transition-all group flex flex-col justify-between ${demo.color}`}
                  >
                    <div>
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <Icon className="h-4 w-4" />
                          <span className="font-semibold text-xs text-white">{demo.label}</span>
                        </div>
                        <ArrowRight className="h-3.5 w-3.5 opacity-0 group-hover:opacity-100 group-hover:translate-x-0.5 transition-all" />
                      </div>
                      <p className="text-xs font-medium text-slate-300 mt-1">{demo.name}</p>
                      <p className="text-[11px] text-slate-500 mt-0.5 leading-snug">{demo.desc}</p>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="relative flex items-center justify-center">
            <div className="border-t border-slate-800 w-full" />
            <span className="bg-slate-900 px-3 text-[11px] font-medium text-slate-500 uppercase tracking-wider">
              Or Custom Sign In
            </span>
          </div>

          {/* Standard Form */}
          <form onSubmit={handleManualLogin} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Username or Email
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                <input
                  type="text"
                  required
                  placeholder="doctor@orbit.demo or doctor"
                  value={usernameOrEmail}
                  onChange={(e) => setUsernameOrEmail(e.target.value)}
                  className="w-full rounded-xl border border-slate-800 bg-slate-950/60 pl-9 pr-4 py-2 text-xs text-white placeholder-slate-500 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-colors"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Password
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                <input
                  type="password"
                  required
                  placeholder="••••••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full rounded-xl border border-slate-800 bg-slate-950/60 pl-9 pr-4 py-2 text-xs text-white placeholder-slate-500 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-colors"
                />
              </div>
              <p className="text-[11px] text-slate-500 mt-1">Default demo password: <code className="text-slate-400">Password123!</code></p>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="w-full py-2.5 px-4 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 font-semibold text-xs text-white transition-all shadow-lg shadow-indigo-500/20 disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {submitting ? (
                <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
              ) : (
                <>
                  <span>Authenticate Session</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </>
              )}
            </button>
          </form>
        </div>

        <p className="text-center text-[11px] text-slate-600 mt-6">
          ORBIT Phase 1 Synthetic Data Environment • Built for Hackathon Demo
        </p>
      </div>
    </div>
  );
}
