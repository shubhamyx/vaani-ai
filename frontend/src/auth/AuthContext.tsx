import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import { api } from "../lib/api";
import type { User } from "../lib/types";

interface AuthState {
  user: User | null;
  loading: boolean; // true while we ask the server who we are on page load
  login: (email: string, password: string) => Promise<void>;
  signup: (companyName: string, email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  // JavaScript can't see httpOnly cookies, so we can't know if we're logged in
  // without asking. Always start in "loading".
  const [loading, setLoading] = useState(true);

  const loadMe = useCallback(async () => {
    try {
      setUser(await api<User>("/api/auth/me")); // refreshes the session itself if needed
    } catch {
      setUser(null);
    }
  }, []);

  useEffect(() => {
    loadMe().finally(() => setLoading(false));
  }, [loadMe]);

  const login = useCallback(async (email: string, password: string) => {
    await api("/api/auth/login", { method: "POST", body: { email, password } });
    await loadMe(); // the server set the cookies; now fetch the user
  }, [loadMe]);

  const signup = useCallback(async (companyName: string, email: string, password: string) => {
    await api("/api/auth/signup", {
      method: "POST",
      body: { company_name: companyName, email, password },
    });
    await loadMe();
  }, [loadMe]);

  const logout = useCallback(async () => {
    try {
      await api("/api/auth/logout", { method: "POST" }); // revokes the session server-side
    } catch {
      // Even if the server can't be reached, log out locally.
    }
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ user, loading, login, signup, logout, refresh: loadMe }),
    [user, loading, login, signup, logout, loadMe],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside <AuthProvider>");
  return ctx;
}