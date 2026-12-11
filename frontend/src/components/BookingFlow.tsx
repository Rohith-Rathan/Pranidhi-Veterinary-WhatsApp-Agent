import { useEffect, useMemo, useRef, useState } from "react";
import { CalendarDays, Clock, Loader2, Pencil } from "lucide-react";
import { api, ApiError, type Availability, type BookingDetails, type ChatMessage, type Lang } from "@/api";
import { Button } from "@/components/ui/button";
import { tr, type UIKey } from "@/i18n";
import { cn } from "@/lib/utils";

const SPECIES: { key: UIKey; value: string }[] = [
  { key: "sp_dog", value: "Dog" }, { key: "sp_cat", value: "Cat" }, { key: "sp_bird", value: "Bird" },
  { key: "sp_rabbit", value: "Rabbit" }, { key: "sp_other", value: "Other" },
];

type Errors = Partial<Record<keyof BookingDetails | "form", string>>;

export function validateDetails(d: BookingDetails, lang: Lang): Errors {
  const e: Errors = {};
  if (d.owner_name.trim().length < 2) e.owner_name = tr("b_bad_name", lang);
  const phone = d.owner_phone.replace(/[\s\-().]/g, "");
  if (!/^((\+?91|0)?[6-9]\d{9}|\+\d{8,15})$/.test(phone)) e.owner_phone = tr("b_bad_phone", lang);
  if (!d.pet_name.trim()) e.pet_name = tr("b_required", lang);
  if (d.animal_species.trim().length < 2) e.animal_species = tr("b_required", lang);
  if (d.appointment_reason.trim().length < 3) e.appointment_reason = tr("b_short_reason", lang);
  return e;
}

/**
 * Workflow v2 booking: details first, then only open dates and slots, then the
 * backend re-checks the slot and saves the booking before anything is confirmed.
 */
export function BookingFlow({ conversationId, token, lang, prefill, onBooked }: {
  conversationId: string; token: string; lang: Lang; prefill?: Record<string, string>;
  onBooked: (m: ChatMessage) => void;
}) {
  const initialSpecies = prefill?.animal_species ?? "";
  const known = SPECIES.some((s) => s.value === initialSpecies);
  const [step, setStep] = useState<"details" | "slots" | "done">("details");
  const [details, setDetails] = useState<BookingDetails>({
    owner_name: "", owner_phone: "", pet_name: "", animal_species: initialSpecies, pet_age: "", appointment_reason: "",
  });
  const [speciesChoice, setSpeciesChoice] = useState(known ? initialSpecies : initialSpecies ? "Other" : "");
  const [errors, setErrors] = useState<Errors>({});
  const [availability, setAvailability] = useState<Availability | null>(null);
  const [date, setDate] = useState<string | null>(null);
  const [slotId, setSlotId] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  const set = (k: keyof BookingDetails) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) =>
    setDetails((d) => ({ ...d, [k]: e.target.value }));

  const openDays = useMemo(() => availability?.days ?? [], [availability]);
  const selectedDay = openDays.find((d) => d.date === date);
  const selectedSlot = selectedDay?.slots.find((s) => s.slot_id === slotId);

  async function loadSlots(keepNotice = false) {
    setBusy(true);
    if (!keepNotice) setNotice(null);
    try {
      const a = await api.availability();
      setAvailability(a);
      const first = a.days.find((d) => d.available);
      setDate((cur) => (cur && a.days.find((d) => d.date === cur && d.available) ? cur : first?.date ?? null));
      setSlotId(null);
      if (!first) setNotice(tr("b_none", lang));
    } catch {
      setNotice(tr("b_calendar_error", lang));
    } finally {
      setBusy(false);
    }
  }

  function submitDetails(e: React.FormEvent) {
    e.preventDefault();
    const errs = validateDetails(details, lang);
    setErrors(errs);
    if (Object.keys(errs).length) return;
    setStep("slots");
    void loadSlots();
  }

  async function confirm() {
    if (!slotId || busy) return;
    setBusy(true);
    setNotice(null);
    try {
      const res = await api.book(token, {
        ...details, pet_age: details.pet_age?.trim() || undefined, slot_id: slotId, conversation_id: conversationId,
      });
      setStep("done");
      onBooked(res.message);
    } catch (err) {
      if (err instanceof ApiError && err.code === "slot_taken") {
        setNotice(err.message);
        setBusy(false);
        await loadSlots(true); // keep the owner's details; show only what is still open
        return;
      }
      if (err instanceof ApiError && err.status === 422) {
        const fields = (err.body.fields ?? {}) as Record<string, string>;
        setErrors(Object.fromEntries(Object.entries(fields).map(([k, v]) => [k, v])));
        setStep("details");
      }
      setNotice(err instanceof ApiError && err.code !== "network" ? err.message : tr("network_error", lang));
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => { setSlotId(null); }, [date]);
  const rootRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const t = setTimeout(() => rootRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" }), 150);
    return () => clearTimeout(t);
  }, [step]);

  if (step === "done") {
    return (
      <div className="rounded-lg bg-white/80 px-3 py-2 text-sm font-semibold text-emerald-700" data-testid="booking-done">
        ✓ {tr("b_done", lang)}
      </div>
    );
  }

  const field = "mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-[15px] outline-none focus:border-wa-teal focus:ring-2 focus:ring-wa-teal/30";
  const err = (k: keyof Errors) => errors[k] && <p className="mt-0.5 text-xs text-red-600">{errors[k]}</p>;

  return (
    <div ref={rootRef} className="w-full max-w-md scroll-mb-4 rounded-xl border border-emerald-200 bg-white p-4 shadow-sm" data-testid="booking-flow">
      <div className="mb-3 flex items-center gap-2 text-sm font-bold text-wa-dark">
        <CalendarDays className="h-4 w-4" /> {tr("b_title", lang)}
      </div>

      {step === "details" && (
        <form onSubmit={submitDetails} noValidate className="space-y-3" data-testid="booking-details">
          <label className="block text-sm font-medium">{tr("b_owner", lang)}
            <input name="owner_name" className={field} value={details.owner_name} onChange={set("owner_name")} autoComplete="name" maxLength={80} />
            {err("owner_name")}
          </label>
          <label className="block text-sm font-medium">{tr("b_phone", lang)}
            <input name="owner_phone" className={field} value={details.owner_phone} onChange={set("owner_phone")} inputMode="tel" autoComplete="tel" placeholder="98765 43210" maxLength={20} />
            {err("owner_phone")}
          </label>
          <div className="grid grid-cols-2 gap-3">
            <label className="block text-sm font-medium">{tr("b_pet", lang)}
              <input name="pet_name" className={field} value={details.pet_name} onChange={set("pet_name")} maxLength={60} />
              {err("pet_name")}
            </label>
            <label className="block text-sm font-medium">{tr("b_age", lang)}
              <input name="pet_age" className={field} value={details.pet_age} onChange={set("pet_age")} maxLength={30} />
            </label>
          </div>
          <fieldset>
            <legend className="text-sm font-medium">{tr("b_species", lang)}</legend>
            <div className="mt-1 flex flex-wrap gap-2">
              {SPECIES.map((s) => (
                <button type="button" key={s.value} data-testid={`species-${s.value}`}
                  onClick={() => { setSpeciesChoice(s.value); setDetails((d) => ({ ...d, animal_species: s.value === "Other" ? "" : s.value })); }}
                  className={cn("rounded-full border px-3 py-1.5 text-sm", speciesChoice === s.value ? "border-wa-teal bg-wa-teal text-white" : "border-slate-300 bg-white hover:border-wa-teal")}>
                  {tr(s.key, lang)}
                </button>
              ))}
            </div>
            {speciesChoice === "Other" && (
              <input name="animal_species" className={field} placeholder={tr("b_species_other", lang)} value={details.animal_species} onChange={set("animal_species")} maxLength={40} />
            )}
            {err("animal_species")}
          </fieldset>
          <label className="block text-sm font-medium">{tr("b_reason", lang)}
            <textarea name="appointment_reason" rows={2} className={field} value={details.appointment_reason} onChange={set("appointment_reason")} maxLength={500} />
            {err("appointment_reason")}
          </label>
          {notice && <p className="rounded-md bg-amber-50 p-2 text-sm text-amber-800" role="alert">{notice}</p>}
          <Button type="submit" className="w-full" data-testid="see-slots">{tr("b_next", lang)}</Button>
        </form>
      )}

      {step === "slots" && (
        <div className="space-y-3" data-testid="booking-slots">
          <div className="flex items-start justify-between gap-2 rounded-md bg-emerald-50 px-3 py-2 text-xs text-slate-700">
            <span><strong>{details.owner_name}</strong> · {details.owner_phone} · {details.pet_name} ({details.animal_species})</span>
            <button className="flex shrink-0 items-center gap-1 font-semibold text-wa-teal" onClick={() => setStep("details")} data-testid="edit-details">
              <Pencil className="h-3 w-3" /> {tr("b_edit", lang)}
            </button>
          </div>
          {notice && <p className="rounded-md bg-amber-50 p-2 text-sm text-amber-800" role="alert" data-testid="booking-notice">{notice}</p>}
          {busy && !availability && <Loader2 className="mx-auto h-6 w-6 animate-spin text-wa-teal" />}
          {availability && (
            <>
              <div>
                <p className="mb-1 text-sm font-medium">{tr("b_pick_date", lang)}</p>
                <div className="grid grid-cols-3 gap-2">
                  {openDays.map((d) => {
                    const dt = new Date(d.date + "T00:00:00");
                    return (
                      <button key={d.date} disabled={!d.available} onClick={() => setDate(d.date)} data-testid={`date-${d.date}`}
                        className={cn("rounded-lg border px-2 py-2 text-center text-xs leading-tight",
                          !d.available && "cursor-not-allowed border-dashed border-slate-200 bg-slate-50 text-slate-400 line-through",
                          d.available && date !== d.date && "border-slate-300 bg-white hover:border-wa-teal",
                          date === d.date && "border-wa-teal bg-wa-teal text-white")}>
                        <div className="font-semibold">{dt.toLocaleDateString(lang === "en" ? "en-IN" : `${lang}-IN`, { weekday: "short" })}</div>
                        <div className="text-base font-bold">{dt.getDate()}</div>
                        <div>{d.available ? dt.toLocaleDateString(lang === "en" ? "en-IN" : `${lang}-IN`, { month: "short" }) : tr("b_full", lang)}</div>
                      </button>
                    );
                  })}
                </div>
              </div>
              {selectedDay && (
                <div>
                  <p className="mb-1 flex items-center gap-1 text-sm font-medium"><Clock className="h-3.5 w-3.5" /> {tr("b_pick_time", lang)}</p>
                  <div className="grid grid-cols-3 gap-2">
                    {selectedDay.slots.map((s) => (
                      <button key={s.slot_id} onClick={() => setSlotId(s.slot_id)} data-testid={`slot-${s.slot_id}`}
                        className={cn("rounded-full border px-2 py-2 text-sm font-semibold",
                          slotId === s.slot_id ? "border-wa-teal bg-wa-teal text-white" : "border-slate-300 bg-white hover:border-wa-teal")}>
                        {s.time}
                      </button>
                    ))}
                  </div>
                </div>
              )}
              {selectedDay && selectedSlot && (
                <p className="rounded-md bg-emerald-50 px-3 py-2 text-sm" data-testid="selected-summary">
                  {tr("b_selected", lang)}: <strong>{selectedDay.label}, {selectedSlot.time}</strong>
                </p>
              )}
              <Button className="w-full" disabled={!slotId || busy} onClick={confirm} data-testid="confirm-booking">
                {busy ? <><Loader2 className="h-4 w-4 animate-spin" /> {tr("b_booking", lang)}</> : tr("b_confirm", lang)}
              </Button>
            </>
          )}
        </div>
      )}
    </div>
  );
}
