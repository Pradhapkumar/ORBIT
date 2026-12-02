import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(dateString?: string): string {
  if (!dateString) return "N/A";
  try {
    const d = new Date(dateString);
    if (isNaN(d.getTime())) return dateString;
    return d.toLocaleDateString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric"
    });
  } catch {
    return dateString;
  }
}

export function getOrganStatusBadge(status: string): { label: string; className: string; bg: string; text: string } {
  switch (status?.toUpperCase()) {
    case "PRESENT":
      return {
        label: "Present & Verified",
        className: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
        bg: "bg-emerald-500/10",
        text: "text-emerald-400"
      };
    case "ABSENT":
      return {
        label: "Absent",
        className: "bg-rose-500/10 text-rose-400 border-rose-500/30",
        bg: "bg-rose-500/10",
        text: "text-rose-400"
      };
    case "ABNORMAL":
    case "POST_OPERATIVE":
    case "NEEDS_REVIEW":
      return {
        label: status.replace("_", " "),
        className: "bg-amber-500/10 text-amber-400 border-amber-500/30",
        bg: "bg-amber-500/10",
        text: "text-amber-400"
      };
    case "TRANSPLANTED":
      return {
        label: "Transplanted",
        className: "bg-cyan-500/10 text-cyan-400 border-cyan-500/30",
        bg: "bg-cyan-500/10",
        text: "text-cyan-400"
      };
    default:
      return {
        label: "Unknown / Unverified",
        className: "bg-slate-500/10 text-slate-400 border-slate-500/30",
        bg: "bg-slate-500/10",
        text: "text-slate-400"
      };
  }
}

export function getRiskBadgeClass(risk: string): string {
  switch (risk?.toUpperCase()) {
    case "NORMAL":
      return "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
    case "REVIEW_REQUIRED":
      return "bg-amber-500/10 text-amber-400 border-amber-500/30";
    case "HIGH_RISK":
      return "bg-rose-500/10 text-rose-400 border-rose-500/30 animate-pulse";
    default:
      return "bg-slate-500/10 text-slate-400 border-slate-500/30";
  }
}
