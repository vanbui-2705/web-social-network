import axios from "axios";

const apiRoot = `${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/v1`;

export const api = axios.create({
  baseURL: apiRoot,
  withCredentials: true,
  timeout: 15000,
});
const sessionApi = axios.create({ baseURL: apiRoot, withCredentials: true, timeout: 15000 });
let refreshRequest: Promise<string> | null = null;

export function setApiToken(token: string | null) {
  if (token) api.defaults.headers.common.Authorization = `Bearer ${token}`;
  else delete api.defaults.headers.common.Authorization;
}

api.interceptors.response.use(undefined, async (error) => {
  const config = error.config as (typeof error.config & { _retry?: boolean }) | undefined;
  const isSessionRoute = String(config?.url ?? "").startsWith("/auth/");
  if (error.response?.status !== 401 || !config || config._retry || isSessionRoute) throw error;
  config._retry = true;
  try {
    refreshRequest ??= sessionApi.post<{ access_token: string }>("/auth/refresh", {}).then((response) => response.data.access_token).finally(() => { refreshRequest = null; });
    const token = await refreshRequest;
    setApiToken(token); config.headers.Authorization = `Bearer ${token}`;
    return api.request(config);
  } catch (refreshError) {
    setApiToken(null);
    if (typeof window !== "undefined") window.dispatchEvent(new Event("smm:session-expired"));
    throw refreshError;
  }
});

export function apiMessage(error: unknown) {
  if (axios.isAxiosError(error)) {
    return error.response?.data?.error?.message ?? error.message;
  }
  return "Không thể kết nối máy chủ";
}
