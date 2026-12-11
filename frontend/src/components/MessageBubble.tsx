import { useEffect, useState } from "react";
import { AlertTriangle, CalendarCheck, Check, ImageIcon, Phone, RotateCw } from "lucide-react";
import type { ChatMessage, Lang } from "@/api";
import { api } from "@/api";
import { tr } from "@/i18n";
import { cn } from "@/lib/utils";

const PHONE = /(\+91[\s-]?\d{5}[\s-]?\d{5})/g;

// Renders *bold* and makes phone numbers tappable. Text is never injected as HTML.
function RichText({ text }: { text: string }) {
  return (
    <>
      {text.split(/(\*[^*\n]+\*)/g).map((chunk, i) => {
        if (/^\*[^*\n]+\*$/.test(chunk)) return <strong key={i}>{chunk.slice(1, -1)}</strong>;
        return chunk.split(PHONE).map((part, j) =>
          /^\+91/.test(part) ? (
            <a key={`${i}-${j}`} href={`tel:${part.replace(/[\s-]/g, "")}`} className="font-semibold text-wa-teal underline underline-offset-2">
              {part}
            </a>
          ) : (
            <span key={`${i}-${j}`}>{part}</span>
          ),
        );
      })}
    </>
  );
}

function Photo({ conversationId, token, imageId, previewUrl, lang }: {
  conversationId: string; token: string; imageId: string | null; previewUrl?: string; lang: Lang;
}) {
  const [url, setUrl] = useState<string | undefined>(previewUrl);
  useEffect(() => {
    if (previewUrl || !imageId) return;
    let revoked: string | undefined;
    api.imageBlob(conversationId, token, imageId).then((blob) => {
      revoked = URL.createObjectURL(blob);
      setUrl(revoked);
    }).catch(() => setUrl(undefined));
    return () => { if (revoked) URL.revokeObjectURL(revoked); };
  }, [conversationId, token, imageId, previewUrl]);
  if (!url) {
    return (
      <div className="mb-1 flex h-24 w-40 items-center justify-center gap-2 rounded-md bg-black/5 text-xs text-slate-500">
        <ImageIcon className="h-4 w-4" /> {tr("photo", lang)}
      </div>
    );
  }
  return <img src={url} alt={tr("photo", lang)} className="mb-1 max-h-64 w-full max-w-[260px] rounded-md object-cover" />;
}

export function MessageBubble({ message, conversationId, token, lang, onRetry }: {
  message: ChatMessage; conversationId: string; token: string; lang: Lang; onRetry?: () => void;
}) {
  const mine = message.role === "user";
  const emergency = message.kind === "emergency";
  const confirmed = message.kind === "booking_confirmation";
  const time = new Date(message.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  return (
    <div className={cn("flex w-full", mine ? "justify-end" : "justify-start")} data-testid={`msg-${message.role}`} data-kind={message.kind}>
      <div
        className={cn(
          "relative max-w-[85%] rounded-lg px-3 pb-1.5 pt-2 text-[15px] leading-relaxed shadow-sm sm:max-w-[70%]",
          mine ? "rounded-tr-none bg-wa-bubble" : "rounded-tl-none bg-white",
          emergency && "border-2 border-red-500 bg-red-50",
          confirmed && "border-2 border-wa-green",
          message.local?.failed && "opacity-70",
        )}
      >
        {emergency && (
          <div className="mb-1 flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-red-700">
            <AlertTriangle className="h-4 w-4" /> {tr("urgent", lang)}
          </div>
        )}
        {confirmed && (
          <div className="mb-1 flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-emerald-700">
            <CalendarCheck className="h-4 w-4" /> {tr("b_done", lang)}
          </div>
        )}
        {(message.image_id || message.local?.previewUrl) && (
          <Photo conversationId={conversationId} token={token} imageId={message.image_id} previewUrl={message.local?.previewUrl} lang={lang} />
        )}
        {message.text && <div className="whitespace-pre-wrap break-words"><RichText text={message.text} /></div>}
        <div className="mt-0.5 flex items-center justify-end gap-1 text-[11px] text-slate-500">
          {message.local?.failed ? (
            <button onClick={onRetry} className="flex items-center gap-1 font-semibold text-red-600" data-testid="retry">
              <RotateCw className="h-3 w-3" /> {tr("not_sent", lang)} · {tr("retry", lang)}
            </button>
          ) : (
            <>
              {time}
              {mine && <Check className={cn("h-3.5 w-3.5", message.local?.pending ? "text-slate-400" : "text-sky-500")} />}
            </>
          )}
        </div>
        {emergency && (
          <div className="mt-1 flex items-center gap-1 text-xs text-red-700">
            <Phone className="h-3 w-3" /> {tr("tap_call", lang)}
          </div>
        )}
      </div>
    </div>
  );
}

export function TypingBubble({ lang }: { lang: Lang }) {
  return (
    <div className="flex justify-start" data-testid="typing" aria-label={tr("typing", lang)}>
      <div className="rounded-lg rounded-tl-none bg-white px-4 py-3 shadow-sm">
        <span className="typing-dot mx-0.5 inline-block h-2 w-2 rounded-full bg-slate-400" />
        <span className="typing-dot mx-0.5 inline-block h-2 w-2 rounded-full bg-slate-400" />
        <span className="typing-dot mx-0.5 inline-block h-2 w-2 rounded-full bg-slate-400" />
      </div>
    </div>
  );
}
