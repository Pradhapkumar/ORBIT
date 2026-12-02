"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/lib/auth";
import {
  LayoutDashboard,
  Users,
  Building2,
  FileCheck2,
  ScrollText,
  Scale,
  HeartPulse,
  Clock,
  ShieldAlert,
  Bell,
  Shield,
  Sliders,
  Cpu,
} from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

export function Sidebar() {
  const pathname = usePathname();
  const { user } = useAuth();

  const isPatient = user?.role_name === "PATIENT";
  const isRegulator = user?.role_name === "REGULATOR" || user?.role_name === "SYSTEM_ADMIN";

  const { data: alertSummary } = useQuery({
    queryKey: ["alert-summary"],
    queryFn: () => api.getAlertSummary(),
    enabled: isRegulator,
    refetchInterval: 30000,
    retry: false,
  });

  const navigation = [
    {
      name: "Dashboard",
      href: "/dashboard",
      icon: LayoutDashboard,
      show: true
    },
    {
      name: "AI Intelligence Hub",
      href: "/ai",
      icon: HeartPulse,
      show: true
    },
    {
      name: isPatient ? "My Health Profile" : "Patients Registry",
      href: isPatient ? `/patients/${user?.patient_id || "PAT-2026-000001"}` : "/patients",
      icon: Users,
      show: true
    },
    {
      name: "Connected Hospitals",
      href: "/hospitals",
      icon: Building2,
      show: !isPatient
    },
    {
      name: "Consent Center",
      href: "/consents",
      icon: FileCheck2,
      show: true
    },
    {
      name: "Audit Trail",
      href: "/audit",
      icon: ScrollText,
      show: !isPatient || user?.role_name === "SYSTEM_ADMIN"
    },
    {
      name: "Regulatory & Compliance",
      href: "/regulatory",
      icon: Scale,
      show: isRegulator
    },
    {
      name: "AI Simulator",
      href: "/simulator",
      icon: Sliders,
      show: true
    },
    {
      name: "Advanced AI Hub",
      href: "/ai/advanced",
      icon: Cpu,
      show: true
    },
    {
      name: "Clinical Alerts",
      href: "/alerts",
      icon: Bell,
      show: isRegulator,
      badge: alertSummary?.unread_count > 0 ? alertSummary.unread_count : undefined,
    },
  ];

  return (
    <aside className="w-64 border-r border-slate-800 bg-slate-950 flex flex-col justify-between p-4 hidden md:flex min-h-[calc(100vh-4rem)]">
      <div className="space-y-6">
        <div>
          <p className="px-3 text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-2">
            Navigation
          </p>
          <nav className="space-y-1">
            {navigation
              .filter((item) => item.show)
              .map((item) => {
                const isActive = pathname === item.href || (item.href !== "/dashboard" && pathname.startsWith(item.href));
                const Icon = item.icon;
                return (
                  <Link
                    key={item.name}
                    href={item.href}
                    className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-medium transition-all ${
                      isActive
                        ? "bg-indigo-600/15 text-indigo-400 border border-indigo-500/30 shadow-sm"
                        : "text-slate-400 hover:bg-slate-900 hover:text-slate-200"
                    }`}
                  >
                    <Icon className={`h-4 w-4 ${isActive ? "text-indigo-400" : "text-slate-500"}`} />
                    <span className="flex-1">{item.name}</span>
                    {(item as any).badge && (
                      <span className="text-[9px] min-w-[18px] h-[18px] flex items-center justify-center rounded-full bg-rose-500 text-white font-bold px-1">
                        {(item as any).badge}
                      </span>
                    )}
                  </Link>
                );
              })}
          </nav>
        </div>

        {/* Target Core Scenarios Quick Bar */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-3">
          <p className="text-[11px] font-semibold text-slate-400 mb-2 flex items-center gap-1.5">
            <HeartPulse className="h-3.5 w-3.5 text-indigo-400" />
            Quick Scenarios
          </p>
          <div className="space-y-1.5">
            <Link
              href="/patients/PAT-2026-000001"
              className="block p-2 rounded-lg bg-slate-950/60 border border-slate-800/80 hover:border-emerald-500/40 transition-colors"
            >
              <div className="flex items-center justify-between text-[11px]">
                <span className="font-semibold text-slate-300">PAT-1001</span>
                <span className="text-[9px] px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">Normal</span>
              </div>
              <p className="text-[10px] text-slate-500 mt-0.5">Sarah J. (Multi-year intact)</p>
            </Link>

            <Link
              href="/patients/PAT-2026-000002"
              className="block p-2 rounded-lg bg-slate-950/60 border border-slate-800/80 hover:border-cyan-500/40 transition-colors"
            >
              <div className="flex items-center justify-between text-[11px]">
                <span className="font-semibold text-slate-300">PAT-1002</span>
                <span className="text-[9px] px-1.5 py-0.5 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">Verified</span>
              </div>
              <p className="text-[10px] text-slate-500 mt-0.5">Michael V. (Nephrectomy CPT)</p>
            </Link>

            <Link
              href="/patients/PAT-2026-000003"
              className="block p-2 rounded-lg bg-slate-950/60 border border-slate-800/80 hover:border-rose-500/40 transition-colors"
            >
              <div className="flex items-center justify-between text-[11px]">
                <span className="font-semibold text-slate-300">PAT-1003</span>
                <span className="text-[9px] px-1.5 py-0.5 rounded bg-rose-500/10 text-rose-400 border border-rose-500/20">Anomaly</span>
              </div>
              <p className="text-[10px] text-slate-500 mt-0.5">David M. (Unexplained absence)</p>
            </Link>
          </div>
        </div>
      </div>

      {/* Footer / Info */}
      <div className="pt-4 border-t border-slate-900">
        <div className="rounded-lg bg-slate-900/60 p-2.5 border border-slate-800/60 text-[11px]">
          <div className="flex items-center gap-1.5 text-slate-400">
            <ShieldAlert className="h-3.5 w-3.5 text-amber-400" />
            <span className="font-semibold text-slate-300">Synthetic Node</span>
          </div>
          <p className="text-[10px] text-slate-500 mt-1">
            5 connected hospitals • 20 patient ledger records active.
          </p>
        </div>
      </div>
    </aside>
  );
}
