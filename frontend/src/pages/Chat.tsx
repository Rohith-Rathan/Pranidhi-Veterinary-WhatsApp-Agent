import { useCallback, useEffect, useRef, useState } from "react";
import { ArrowLeft, Loader2, MessageSquarePlus, Paperclip, PawPrint, Phone, SendHorizontal, X } from "lucide-react";
import { api, ApiError, type AppConfig, type ChatMessage, type Lang, type LangMode } from "@/api";
import { BookingFlow } from "@/components/BookingFlow";
import { MessageBubble, TypingBubble } from "@/components/MessageBubble";
import { Button } from "@/components/ui/button";
import { browserLang, tr } from "@/i18n";
import { cn } from "@/lib/utils";

const SESSION_KEY = "pranidhi.chat.session";
const ACCEPT = ["image/jpeg", "image/png", "image/webp"];

interface Session { id: string; token: string }

function loadSession(): Session | null {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    const s = raw ? JSON.parse(raw) : null;
    return s && typeof s.id === "string" && typeof s.token === "string" ? s : null;
  } catch {
    return null;
  }
}

function localMessage(role: "user" | "assistant", text: string, extra: Partial<ChatMessage> = {}): ChatMessage {
  return { id: `local-${crypto.randomUUID?.() ?? Math.random()}`, role, text, kind: "text", quick_replies: [], ui: null,
    image_id: null, created_at: new Date().toISOString(), ...extra };
}

export default function Chat({ config, onBack }: { config: AppConfig | null; onBack: () => void }) {
  const [session, setSession] = useState<Session | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [lang, setLang] = useState<Lang>(browserLang());
  const [mode, setMode] = useState<LangMode>("auto");
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const [booting, setBooting] = useState(true);
  const [bootError, setBootError] = useState(false);
  const [inputError, setInputError] = useState<string | null>(null);
  const [bookedForms, setBookedForms] = useState<Set<string>>(new Set());
  const listRef = useRef<HTMLDivElement>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const maxMb = config?.max_upload_mb ?? 5;
  const maxChars = config?.max_message_chars ?? 2000;

  const start = useCallback(async (forceNew = false) => {
    setBooting(true);
    setBootError(false);
    try {
      const saved = forceNew ? null : loadSession();
      if (saved) {
        try {
          const conv = await api.getConversation(saved.id, saved.token);
          setSession(saved);
          setMessages(conv.messages);
          setLang(conv.language);
          setMode(conv.language_mode);
          return;
        } catch (e) {
          if (!(e instanceof ApiError && e.status === 404)) throw e;
        }
      }
      const conv = await api.createConversation(browserLang());
      const s = { id: conv.conversation_id, token: conv.session_token };
      localStorage.setItem(SESSION_KEY, JSON.stringify(s));
      setSession(s);
      setMessages(conv.messages);
      setLang(conv.language);
      setMode(conv.language_mode);
      setBookedForms(new Set());
    } catch {
      setBootError(true);
    } finally {
      setBooting(false);
    }
  }, []);

  useEffect(() => { void start(); }, [start]);

  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, sending]);

  function pickFile(f: File | undefined) {
    setInputError(null);
    if (!f) return;
    if (!ACCEPT.includes(f.type) || f.size > maxMb * 1024 * 1024 || f.size === 0) {
      setInputError(tr("bad_file", lang, { mb: maxMb }));
      if (fileRef.current) fileRef.current.value = "";
      return;
    }
    if (preview) URL.revokeObjectURL(preview); // replacing an unsent photo
    setFile(f);
    setPreview(URL.createObjectURL(f));
  }

  function clearFile() {
    if (preview) URL.revokeObjectURL(preview); // sent photos keep their URL for the bubble
    setFile(null);
    setPreview(null);
    if (fileRef.current) fileRef.current.value = "";
  }

  async function deliver(pendingId: string, body: { text: string; action?: string }, attach: File | null, previewUrl?: string) {
    if (!session) return;
    setSending(true);
    try {
      let image_id: string | undefined;
      if (attach) image_id = (await api.upload(session.id, session.token, attach)).image_id;
      const res = await api.send(session.id, session.token, { ...body, image_id });
      const [userMsg, ...replies] = res.messages;
      setMessages((list) => [
        ...list.filter((m) => m.id !== pendingId),
        { ...userMsg, local: previewUrl ? { previewUrl } : undefined },
        ...replies,
      ]);
      setLang(res.language);
      setMode(res.language_mode);
    } catch (e) {
      const err = e instanceof ApiError ? e : null;
      if (err?.status === 404) { // session expired or removed: start fresh
        localStorage.removeItem(SESSION_KEY);
        await start(true);
        return;
      }
      setMessages((list) => list.map((m) => (m.id === pendingId ? { ...m, local: { ...m.local, pending: false, failed: true } } : m)));
      const message = err && err.status >= 400 && err.status < 500 && err.code !== "network" ? err.message : tr("network_error", lang);
      setMessages((list) => [...list, localMessage("assistant", message, { kind: "error" })]);
      retryRef.current[pendingId] = () => deliver(pendingId, body, attach, previewUrl);
    } finally {
      setSending(false);
    }
  }

  const retryRef = useRef<Record<string, () => void>>({});

  function send(e?: React.FormEvent, action?: { label: string; action: string }) {
    e?.preventDefault();
    if (sending || !session) return;
    const body = action ? { text: action.label, action: action.action } : { text: text.trim() };
    if (!body.text && !file) return;
    if (body.text.length > maxChars) { setInputError(tr("too_long", lang)); return; }
    const attach = action ? null : file;
    const previewUrl = attach && preview ? preview : undefined;
    const pending = localMessage("user", body.text, { local: { pending: true, previewUrl } });
    setMessages((list) => [...list, pending]);
    if (!action) { setText(""); setFile(null); setPreview(null); if (fileRef.current) fileRef.current.value = ""; }
    setInputError(null);
    void deliver(pending.id, body, attach, previewUrl);
    inputRef.current?.focus();
  }

  function retry(id: string) {
    const fn = retryRef.current[id];
    if (!fn) return;
    setMessages((list) => list.filter((m) => !(m.kind === "error" && m.id.startsWith("local-")))
      .map((m) => (m.id === id ? { ...m, local: { ...m.local, failed: false, pending: true } } : m)));
    delete retryRef.current[id];
    fn();
  }

  async function changeLanguage(next: LangMode) {
    setMode(next);
    if (next !== "auto") setLang(next);
    if (session) {
      try {
        const res = await api.setLanguage(session.id, session.token, next);
        setLang(res.language);
        setMode(res.language_mode);
      } catch { /* keep the local choice; the next message retries */ }
    }
  }

  const last = messages[messages.length - 1];
  // Only the newest booking form is interactive, and only until a booking is confirmed after it.
  const formIndex = messages.map((m) => m.ui?.type).lastIndexOf("booking_form");
  const bookedAfter = formIndex >= 0 && messages.slice(formIndex).some((m) => m.kind === "booking_confirmation");
  const lastBookingFormId = formIndex >= 0 && !bookedAfter ? messages[formIndex].id : undefined;
  const clinic = config?.clinic;

  return (
    <div className="flex h-[100dvh] flex-col bg-wa-bg sm:items-center sm:justify-center sm:bg-slate-200 sm:p-4" data-testid="chat-page">
      <div className="flex h-full w-full flex-col overflow-hidden sm:h-[min(860px,100%)] sm:max-w-3xl sm:rounded-2xl sm:shadow-2xl">
        <header className="flex items-center gap-2 bg-wa-dark px-2 py-2 text-white sm:px-4">
          <Button variant="ghost" size="icon" onClick={onBack} aria-label={tr("back", lang)} title={tr("back", lang)} data-testid="back">
            <ArrowLeft className="h-5 w-5" />
          </Button>
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-white/15"><PawPrint className="h-5 w-5" /></div>
          <div className="min-w-0 flex-1">
            <h1 className="truncate text-base font-semibold leading-tight">
              <span className="sm:hidden">Pranidhi Vet</span><span className="hidden sm:inline">Pranidhi Veterinary Diagnostics</span>
            </h1>
            <p className="truncate text-xs text-emerald-100">{sending ? tr("typing", lang) : `${tr("online", lang)} · ${tr("assistant", lang)}`}</p>
          </div>
          <label className="sr-only" htmlFor="lang-select">{tr("language", lang)}</label>
          <select id="lang-select" data-testid="lang-select" value={mode} onChange={(e) => changeLanguage(e.target.value as LangMode)}
            className="h-9 w-[92px] shrink-0 rounded-full border border-white/30 bg-wa-teal px-2 text-xs text-white outline-none focus:ring-2 focus:ring-white">
            <option value="auto">🌐 {tr("auto", lang)}</option>
            <option value="en">English</option>
            <option value="hi">हिंदी</option>
            <option value="te">తెలుగు</option>
            <option value="bn">বাংলা</option>
          </select>
          {clinic && (
            <a href={`tel:${clinic.phone_primary.replace(/\s/g, "")}`} className="hidden h-11 w-11 items-center justify-center rounded-full hover:bg-white/10 sm:flex" aria-label="Call clinic">
              <Phone className="h-5 w-5" />
            </a>
          )}
          <Button variant="ghost" size="icon" onClick={() => start(true)} aria-label={tr("new_chat", lang)} title={tr("new_chat", lang)} data-testid="new-chat">
            <MessageSquarePlus className="h-5 w-5" />
          </Button>
        </header>

        <main ref={listRef} className="chat-wallpaper flex-1 space-y-2 overflow-y-auto px-3 py-4 sm:px-6" aria-live="polite" data-testid="message-list">
          {booting && <div className="flex justify-center py-10"><Loader2 className="h-8 w-8 animate-spin text-wa-teal" /></div>}
          {bootError && (
            <div className="mx-auto max-w-sm rounded-lg bg-white p-4 text-center text-sm shadow" data-testid="boot-error">
              <p>{tr("network_error", lang)}</p>
              {clinic && <p className="mt-2 font-semibold"><a className="text-wa-teal underline" href={`tel:${clinic.phone_primary.replace(/\s/g, "")}`}>{clinic.phone_primary}</a></p>}
              <Button className="mt-3" onClick={() => start()}>{tr("retry", lang)}</Button>
            </div>
          )}
          {session && messages.map((m) => (
            <div key={m.id} className="space-y-2">
              <MessageBubble message={m} conversationId={session.id} token={session.token} lang={lang} onRetry={() => retry(m.id)} />
              {m.ui?.type === "booking_form" && m.id === lastBookingFormId && !bookedForms.has(m.id) && (
                <BookingFlow conversationId={session.id} token={session.token} lang={lang} prefill={m.ui.prefill}
                  onBooked={(confirmation) => {
                    setBookedForms((s) => new Set(s).add(m.id));
                    setMessages((list) => [...list, confirmation]);
                  }} />
              )}
              {m === last && m.role === "assistant" && m.quick_replies.length > 0 && !sending && (
                <div className="flex flex-wrap gap-2 pl-1" data-testid="quick-replies">
                  {m.quick_replies.map((q) =>
                    q.action === "call" && q.value ? (
                      <a key={q.label} href={q.value} className="inline-flex h-9 items-center gap-1.5 rounded-full border border-red-300 bg-white px-3 text-sm font-semibold text-red-700 shadow-sm">
                        <Phone className="h-3.5 w-3.5" /> {q.label}
                      </a>
                    ) : (
                      <button key={q.label} onClick={() => send(undefined, q)} data-testid={`qr-${q.action}`}
                        className="h-9 rounded-full border border-wa-teal/40 bg-white px-3 text-sm font-semibold text-wa-dark shadow-sm hover:bg-emerald-50">
                        {q.label}
                      </button>
                    ),
                  )}
                </div>
              )}
            </div>
          ))}
          {sending && <TypingBubble lang={lang} />}
        </main>

        <footer className="bg-[#F0F2F5] px-2 pb-[max(0.5rem,env(safe-area-inset-bottom))] pt-2 sm:px-4">
          {inputError && <p className="mb-1 px-2 text-xs font-medium text-red-600" role="alert" data-testid="input-error">{inputError}</p>}
          {preview && (
            <div className="mb-2 flex items-center gap-2 rounded-lg bg-white p-2 shadow-sm" data-testid="photo-preview">
              <img src={preview} alt="" className="h-14 w-14 rounded object-cover" />
              <span className="min-w-0 flex-1 truncate text-xs text-slate-600">{file?.name}</span>
              <button onClick={clearFile} aria-label={tr("remove_photo", lang)} className="rounded-full p-2 hover:bg-slate-100"><X className="h-4 w-4" /></button>
            </div>
          )}
          <form onSubmit={send} className="flex items-end gap-2">
            <input ref={fileRef} type="file" accept={ACCEPT.join(",")} className="hidden" data-testid="file-input"
              onChange={(e) => pickFile(e.target.files?.[0])} />
            <button type="button" onClick={() => fileRef.current?.click()} disabled={!session || sending}
              aria-label={tr("attach", lang)} title={tr("attach", lang)} data-testid="attach"
              className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-slate-600 hover:bg-slate-200 disabled:opacity-40">
              <Paperclip className="h-5 w-5" />
            </button>
            <textarea ref={inputRef} rows={1} value={text} data-testid="chat-input"
              onChange={(e) => setText(e.target.value)} maxLength={maxChars + 200}
              onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); send(); } }}
              placeholder={tr("placeholder", lang)} aria-label={tr("placeholder", lang)} disabled={!session}
              className="max-h-32 min-h-[44px] flex-1 resize-none rounded-3xl border-0 bg-white px-4 py-2.5 text-[15px] shadow-sm outline-none focus:ring-2 focus:ring-wa-teal/40" />
            <button type="submit" disabled={!session || sending || (!text.trim() && !file)} aria-label={tr("send", lang)} data-testid="send"
              className={cn("flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-wa-teal text-white shadow transition-opacity disabled:opacity-40")}>
              {sending ? <Loader2 className="h-5 w-5 animate-spin" /> : <SendHorizontal className="h-5 w-5" />}
            </button>
          </form>
        </footer>
      </div>
    </div>
  );
}
