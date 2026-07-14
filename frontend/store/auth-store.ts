import { create } from "zustand";

interface AuthState {
  user: { id: string; email: string; role: string } | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  login: async (_email: string, _password: string) => {
    // placeholder — connect to real API
    set({ user: { id: "1", email: _email, role: "admin" }, token: "fake-token" });
  },
  logout: () => set({ user: null, token: null }),
}));
