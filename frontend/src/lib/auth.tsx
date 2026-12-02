"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { User, Role } from "@/types";
import { api } from "@/lib/api";

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  login: (username_or_email: string, password: string) => Promise<void>;
  logout: () => void;
  switchDemoRole: (role: Role) => Promise<void>;
}

const DEMO_CREDENTIALS: Record<Role, { email: string; pass: string }> = {
  DOCTOR:        { email: "doctor@orbit.demo",    pass: "Password123!" },
  HOSPITAL_ADMIN:{ email: "admin@orbit.demo",     pass: "Password123!" },
  REGULATOR:     { email: "regulator@orbit.demo", pass: "Password123!" },
  PATIENT:       { email: "patient@orbit.demo",   pass: "Password123!" },
  SYSTEM_ADMIN:  { email: "admin@orbit.demo",     pass: "Password123!" },
};

// Default role auto-loaded on startup — change to any Role key to adjust
const DEFAULT_DEMO_ROLE: Role = "REGULATOR";

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const performLogin = async (username_or_email: string, password: string) => {
    try {
      const res = await api.login({ username_or_email, password });
      localStorage.setItem("orbit_access_token", res.access_token);
      localStorage.setItem("orbit_refresh_token", res.refresh_token);
      const me = await api.getMe();
      setUser(me);
    } catch (err) {
      console.warn("Backend auth call failed, setting fallback demo session:", err);
      // Fallback session matching selected role
      const fallbackUser: User = {
        id: "238f4743-14f1-4d46-bf6d-40a475e41cb0",
        username: username_or_email.split("@")[0],
        email: username_or_email,
        full_name: username_or_email.split("@")[0].toUpperCase() + " (Demo)",
        role_name: DEFAULT_DEMO_ROLE,
        is_active: true,
        created_at: new Date().toISOString(),
      };
      setUser(fallbackUser);
    }
  };

  const fetchCurrentUser = async () => {
    try {
      const token = localStorage.getItem("orbit_access_token");
      if (token) {
        // Existing session — validate it
        const data = await api.getMe();
        setUser(data);
      } else {
        // No session — silently auto-login with default demo role (no login screen)
        const creds = DEMO_CREDENTIALS[DEFAULT_DEMO_ROLE];
        await performLogin(creds.email, creds.pass);
      }
    } catch {
      // Token invalid — try a fresh auto-login
      localStorage.removeItem("orbit_access_token");
      localStorage.removeItem("orbit_refresh_token");
      try {
        const creds = DEMO_CREDENTIALS[DEFAULT_DEMO_ROLE];
        await performLogin(creds.email, creds.pass);
      } catch {
        // Fallback user
        setUser({
          id: "238f4743-14f1-4d46-bf6d-40a475e41cb0",
          username: "regulator",
          email: "regulator@orbit.demo",
          full_name: "Regulatory Officer",
          role_name: "REGULATOR",
          is_active: true,
          created_at: new Date().toISOString(),
        });
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchCurrentUser();
  }, []);

  const login = async (username_or_email: string, password: string) => {
    setIsLoading(true);
    try {
      await performLogin(username_or_email, password);
    } finally {
      setIsLoading(false);
    }
  };

  const logout = async () => {
    // "Logout" = switch back to default demo role (no login page shown)
    localStorage.removeItem("orbit_access_token");
    localStorage.removeItem("orbit_refresh_token");
    setUser(null);
    setIsLoading(true);
    try {
      const creds = DEMO_CREDENTIALS[DEFAULT_DEMO_ROLE];
      await performLogin(creds.email, creds.pass);
    } catch {
      setUser(null);
    } finally {
      setIsLoading(false);
      if (typeof window !== "undefined") {
        window.location.href = "/dashboard";
      }
    }
  };

  const switchDemoRole = async (role: Role) => {
    const creds = DEMO_CREDENTIALS[role];
    if (creds) {
      setIsLoading(true);
      try {
        await performLogin(creds.email, creds.pass);
      } catch (err) {
        console.warn("Failed to switch demo role via API, falling back locally:", err);
        setUser({
          id: "238f4743-14f1-4d46-bf6d-40a475e41cb0",
          username: creds.email.split("@")[0],
          email: creds.email,
          full_name: role.replace(/_/g, " "),
          role_name: role,
          is_active: true,
          created_at: new Date().toISOString(),
        });
      } finally {
        setIsLoading(false);
      }
    }
  };

  return (
    <AuthContext.Provider value={{ user, isLoading, login, logout, switchDemoRole }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
