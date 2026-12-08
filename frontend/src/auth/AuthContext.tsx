import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import { api, tokenStore } from "../lib/api";
import type { User } from "../lib/types";

interface AuthState {
  user: User | null;
  loading: boolean; // true while we check a saved token on page load
  login: (email: string, password: string) => Promise<void>;
  signup: (companyName: string, email: string, password: string) => Promise<void>;
  logout: () => void;
  refresh: () => Promise<void>;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  // Only "loading" if there's a token to check.
  const [loading, setLoading] = useState(() => tokenStore.get() !== null);

  const loadMe = useCallback(async () => {
    try {
      setUser(await api<User>("/api/auth/me"));
    } catch {
      tokenStore.clear(); // expired or invalid token
      setUser(null);
    }
  }, []);

  // On first load: if a token was saved, find out who it belongs to.
  useEffect(() => {
    if (tokenStore.get()) loadMe().finally(() => setLoading(false));
  }, [loadMe]);

  const login = useCallback(async (email: string, password: string) => {
    const { access_token } = await api<{ access_token: string }>("/api/auth/login", {
      method: "POST",
      body: { email, password },
    });
    tokenStore.set(access_token);
    await loadMe();
  }, [loadMe]);

  const signup = useCallback(async (companyName: string, email: string, password: string) => {
    const { access_token } = await api<{ access_token: string }>("/api/auth/signup", {
      method: "POST",
      body: { company_name: companyName, email, password },
    });
    tokenStore.set(access_token);
    await loadMe();
  }, [loadMe]);

  const logout = useCallback(() => {
    tokenStore.clear();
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