import { create } from "zustand";
import { api, setApiToken } from "@/lib/api";
import type { User } from "@/types/api";

type Status = "booting" | "authenticated" | "anonymous";
type AuthState = {
  status: Status; user: User | null; token: string | null; activeChannelId: string | null;
  bootstrap: () => Promise<void>; login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>; setActiveChannel: (id: string) => void;
  expire: () => void;
};

async function loadMe(token: string) {
  setApiToken(token);
  return (await api.get<User>("/auth/me")).data;
}

export const useAuthStore = create<AuthState>((set) => ({
  status: "booting", user: null, token: null, activeChannelId: null,
  bootstrap: async () => {
    try {
      const { data } = await api.post<{ access_token: string }>("/auth/refresh", {});
      const user = await loadMe(data.access_token);
      set({ status: "authenticated", user, token: data.access_token, activeChannelId: user.active_channel_id });
    } catch {
      setApiToken(null); set({ status: "anonymous", user: null, token: null, activeChannelId: null });
    }
  },
  login: async (email, password) => {
    const { data } = await api.post<{ access_token: string }>("/auth/login", { email, password });
    const user = await loadMe(data.access_token);
    set({ status: "authenticated", user, token: data.access_token, activeChannelId: user.active_channel_id });
  },
  logout: async () => {
    try { await api.post("/auth/logout"); } finally {
      setApiToken(null); set({ status: "anonymous", user: null, token: null, activeChannelId: null });
    }
  },
  setActiveChannel: (id) => set({ activeChannelId: id }),
  expire: () => set({ status: "anonymous", user: null, token: null, activeChannelId: null }),
}));
