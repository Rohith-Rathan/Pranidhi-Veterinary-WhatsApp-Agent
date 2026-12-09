// Typed client for the FastAPI backend. All secrets stay on the server.
export type Lang = "en" | "hi" | "te" | "bn";
export type LangMode = Lang | "auto";

export interface QuickReply { label: string; action: string; value?: string }
export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  text: string;
  kind: string;
  quick_replies: QuickReply[];
  ui: { type: string; prefill?: Record<string, string>; appointment_id?: string } | null;
  image_id: string | null;
  created_at: string;
  local?: { pending?: boolean; failed?: boolean; previewUrl?: string };
}
export interface Clinic { name: string; address: string; phone_primary: string; phone_secondary: string; email: string; website: string }
export interface AppConfig {
  clinic: Clinic;
  languages: { code: Lang; label: string }[];
  welcome: Record<Lang, string>;
  max_upload_mb: number;
  max_message_chars: number;
  upload_types: string[];
}
export interface Slot { slot_id: string; time: string; time_24h: string }
export interface Day { date: string; label: string; weekday: string; available: boolean; slots: Slot[] }
export interface Availability { timezone: string; duration_minutes: number; days: Day[] }
export interface BookingDetails {
  owner_name: string; owner_phone: string; pet_name: string; animal_species: string; pet_age?: string; appointment_reason: string;
}

const BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, "") ?? "";

export class ApiError extends Error {
  constructor(public status: number, public code: string, message: string, public body: Record<string, unknown> = {}) {
    super(message);
  }
}

async function request<T>(path: string, init: RequestInit & { token?: string } = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.token) headers.set("X-Session-Token", init.token);
  if (init.body && !(init.body instanceof FormData)) headers.set("Content-Type", "application/json");
  let res: Response;
  try {
    res = await fetch(BASE + path, { ...init, headers });
  } catch {
    throw new ApiError(0, "network", "network");
  }
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new ApiError(res.status, body.code ?? "error", body.message ?? "error", body);
  return body as T;
}

export const api = {
  config: () => request<AppConfig>("/api/config"),
  createConversation: (language: string) =>
    request<{ conversation_id: string; session_token: string; language: Lang; language_mode: LangMode; messages: ChatMessage[] }>(
      "/api/conversations", { method: "POST", body: JSON.stringify({ language }) }),
  getConversation: (id: string, token: string) =>
    request<{ conversation_id: string; language: Lang; language_mode: LangMode; messages: ChatMessage[] }>(
      `/api/conversations/${id}`, { token }),
  setLanguage: (id: string, token: string, mode: LangMode) =>
    request<{ language: Lang; language_mode: LangMode }>(`/api/conversations/${id}/language`,
      { method: "PUT", token, body: JSON.stringify({ mode }) }),
  send: (id: string, token: string, body: { text: string; image_id?: string; action?: string }) =>
    request<{ messages: ChatMessage[]; language: Lang; language_mode: LangMode }>(`/api/conversations/${id}/messages`,
      { method: "POST", token, body: JSON.stringify(body) }),
  upload: (id: string, token: string, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<{ image_id: string }>(`/api/conversations/${id}/images`, { method: "POST", token, body: form });
  },
  imageBlob: async (id: string, token: string, imageId: string) => {
    const res = await fetch(`${BASE}/api/conversations/${id}/images/${imageId}`, { headers: { "X-Session-Token": token } });
    if (!res.ok) throw new ApiError(res.status, "image", "image");
    return res.blob();
  },
  availability: () => request<Availability>("/api/calendar/availability"),
  book: (token: string, body: BookingDetails & { slot_id: string; conversation_id: string }) =>
    request<{ booking: Record<string, string>; message: ChatMessage }>("/api/bookings",
      { method: "POST", token, body: JSON.stringify(body) }),
};
