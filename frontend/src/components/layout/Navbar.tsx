"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useAuth } from "@/lib/auth";
import { Role } from "@/types";
import {
  Activity,
  Shield,
  User as UserIcon,
  LogOut,
  ChevronDown,
  Sparkles,
  Building2,
  Stethoscope,
  Scale
} from "lucide-react";

export function Navbar() {
  const { user, logout, switchDemoRole } = useAuth();
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const roles: { role: Role; label: string; icon: any }[] = [
    { role: "DOCTOR", label: "Doctor View (Dr. House)", icon: Stethoscope },
    { role: "REGULATOR", label: "Regulator View (Jane Vance)", icon: Scale },
    { role: "HOSPITAL_ADMIN", label: "Admin View (R. Sterling)", icon: Building2 },
    { role: "PATIENT", label: "Patient View (Sarah J.)", icon: UserIcon },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-slate-800 bg-slate-950/80 backdrop-blur-md">
      <div className="flex h-16 items-center justify-between px-4 sm:px-6">
        {/* Brand */}
        <div className="flex items-center gap-3">
          <Link href="/dashboard" className="flex items-center gap-2.5 group">
            <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-indigo-500 via-purple-500 to-pink-500 p-0.5 shadow-lg shadow-indigo-500/20">
              <div className="h-full w-full bg-slate-950 rounded-[10px] flex items-center justify-center">
                <Activity className="h-5 w-5 text-indigo-400 group-hover:scale-110 transition-transform" />
              </div>
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-bold text-lg tracking-tight bg-gradient-to-r from-white via-slate-200 to-slate-400 bg-clip-text text-transparent">
                  ORBIT
                </span>
                <span className="text-[10px] font-semibold tracking-wider uppercase px-1.5 py-0.5 rounded bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                  Phase 1
                </span>
              </div>
              <p className="text-[10px] text-slate-400 hidden sm:block">Health & Organ Traceability</p>
            </div>
          </Link>
        </div>

        {/* User profile & Demo Switcher */}
        <div className="flex items-center gap-3">
          {/* Demo Role Switcher Dropdown */}
          <div className="relative">
            <button
              onClick={() => setIsMenuOpen(!isMenuOpen)}
              className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-800 bg-slate-900/60 hover:bg-slate-800/80 text-xs font-medium text-slate-300 transition-colors shadow-sm"
            >
              <Sparkles className="h-3.5 w-3.5 text-amber-400" />
              <span className="hidden md:inline">Demo Switcher:</span>
              <span className="text-white font-semibold">{user?.role_name || "Guest"}</span>
              <ChevronDown className="h-3.5 w-3.5 text-slate-400" />
            </button>

            {isMenuOpen && (
              <div className="absolute right-0 mt-2 w-64 rounded-xl border border-slate-800 bg-slate-900 p-1.5 shadow-2xl z-50 animate-in fade-in zoom-in-95 duration-100">
                <div className="px-3 py-2 border-b border-slate-800 mb-1">
                  <p className="text-xs font-semibold text-slate-300">Switch Demo Role</p>
                  <p className="text-[11px] text-slate-500">Test RBAC & multi-stakeholder views</p>
                </div>
                <div className="space-y-0.5">
                  {roles.map(({ role, label, icon: Icon }) => (
                    <button
                      key={role}
                      onClick={() => {
                        switchDemoRole(role);
                        setIsMenuOpen(false);
                      }}
                      className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium transition-colors text-left ${
                        user?.role_name === role
                          ? "bg-indigo-600/20 text-indigo-300 border border-indigo-500/30"
                          : "text-slate-300 hover:bg-slate-800 hover:text-white"
                      }`}
                    >
                      <Icon className="h-4 w-4 text-slate-400" />
                      <span>{label}</span>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* User badge */}
          {user ? (
            <div className="flex items-center gap-2 pl-2 border-l border-slate-800">
              <div className="hidden lg:block text-right">
                <p className="text-xs font-semibold text-white leading-tight">{user.full_name}</p>
                <p className="text-[10px] text-slate-400 capitalize">{user.role_name.toLowerCase()}</p>
              </div>
              <button
                onClick={logout}
                title="Sign out"
                className="h-8 w-8 rounded-lg border border-slate-800 bg-slate-900 flex items-center justify-center text-slate-400 hover:text-rose-400 hover:border-rose-500/30 transition-colors"
              >
                <LogOut className="h-4 w-4" />
              </button>
            </div>
          ) : (
            <Link
              href="/login"
              className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white transition-colors"
            >
              Sign In
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}
