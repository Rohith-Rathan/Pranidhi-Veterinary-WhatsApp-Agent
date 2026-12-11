import { Bird, Dna, FlaskConical, Mail, MapPin, MessageCircle, Microscope, PawPrint, Phone, ShieldCheck, Stethoscope, TestTubes } from "lucide-react";
import type { AppConfig } from "@/api";
import { Button } from "@/components/ui/button";

const SERVICES = [
  { icon: Dna, title: "Avian DNA sexing", text: "Find out whether a bird is male or female when outward signs aren't enough." },
  { icon: Bird, title: "PBFD testing", text: "Helps vets investigate suspected Psittacine Beak and Feather Disease in parrots." },
  { icon: Microscope, title: "Parasitology", text: "Looks for parasites and parasite-related findings in suitable samples." },
  { icon: FlaskConical, title: "Bacteriology", text: "Helps check whether bacteria are involved in a health problem." },
  { icon: TestTubes, title: "Biochemistry", text: "Avian and general biochemical tests to evaluate selected body functions." },
  { icon: Stethoscope, title: "PCR-based testing", text: "Detects specific genetic material from selected organisms." },
];
const PRODUCTS = ["Bird rings & leg bands", "Bird harnesses", "Incubators", "Brooders", "Egg heartbeat monitors", "Bird toys", "Seed mixes"];

const FALLBACK = {
  name: "Pranidhi Veterinary Diagnostics",
  address: "#204, Jackie Classic Apartments, Suryanagar Colony, Sainikpuri, Secunderabad, Telangana 500094, India",
  phone_primary: "+91 96185 87722", phone_secondary: "+91 95738 77272", email: "pranidhivet@gmail.com", website: "https://pranidhi.in",
};

export default function Home({ config, onChat }: { config: AppConfig | null; onChat: () => void }) {
  const clinic = config?.clinic ?? FALLBACK;
  return (
    <div className="min-h-screen bg-white" data-testid="home-page">
      <header className="sticky top-0 z-20 border-b border-slate-100 bg-white/90 backdrop-blur">
        <nav className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
          <a href="/" className="flex items-center gap-2 font-bold text-wa-dark">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-wa-dark text-white"><PawPrint className="h-5 w-5" /></span>
            <span className="leading-tight">Pranidhi<span className="block text-xs font-medium text-slate-500">Veterinary Diagnostics</span></span>
          </a>
          <div className="hidden items-center gap-6 text-sm font-medium text-slate-600 md:flex">
            <a href="#services" className="hover:text-wa-dark">Services</a>
            <a href="#products" className="hover:text-wa-dark">Products</a>
            <a href="#contact" className="hover:text-wa-dark">Contact</a>
          </div>
          <Button size="sm" onClick={onChat} data-testid="nav-chat"><MessageCircle className="h-4 w-4" /> Chat with us</Button>
        </nav>
      </header>

      <section className="bg-gradient-to-br from-emerald-50 via-white to-teal-50">
        <div className="mx-auto grid max-w-6xl items-center gap-10 px-4 py-14 md:grid-cols-2 md:py-20">
          <div>
            <p className="mb-3 inline-flex items-center gap-2 rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-800">
              Sainikpuri, Secunderabad
            </p>
            <h1 className="text-4xl font-extrabold leading-tight tracking-tight text-slate-900 md:text-5xl">
              Veterinary diagnostics you can trust, with help a message away.
            </h1>
            <p className="mt-4 text-lg text-slate-600">
              Laboratory testing for birds and companion animals, and an AI assistant that answers your questions in
              English, हिंदी, తెలుగు and বাংলা, any time.
            </p>
            <div className="mt-7 flex flex-wrap gap-3">
              <Button size="lg" variant="accent" onClick={onChat} data-testid="hero-chat"><MessageCircle className="h-5 w-5" /> Chat with us</Button>
              <a href={`tel:${clinic.phone_primary.replace(/\s/g, "")}`} className="inline-flex h-12 items-center gap-2 rounded-full border border-wa-teal px-6 font-semibold text-wa-dark hover:bg-emerald-50">
                <Phone className="h-5 w-5" /> {clinic.phone_primary}
              </a>
            </div>
            <p className="mt-4 text-xs text-slate-500">The assistant gives preliminary information, not a diagnosis. In an emergency, contact a veterinarian immediately.</p>
          </div>
          <div className="relative mx-auto w-full max-w-sm">
            <div className="rounded-3xl bg-wa-dark p-3 shadow-2xl">
              <div className="rounded-2xl bg-wa-bg p-4">
                <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-wa-dark"><PawPrint className="h-4 w-4" /> Pranidhi AI assistant</div>
                <div className="space-y-2 text-sm">
                  <div className="w-4/5 rounded-lg rounded-tl-none bg-white p-2 shadow-sm">Hello! How can I help your pet today?</div>
                  <div className="ml-auto w-4/5 rounded-lg rounded-tr-none bg-wa-bubble p-2 shadow-sm">My parrot is losing feathers. Do you test for PBFD?</div>
                  <div className="w-4/5 rounded-lg rounded-tl-none bg-white p-2 shadow-sm">PBFD testing helps a vet investigate… The vet decides if a test is needed.</div>
                  <div className="ml-auto w-3/5 rounded-lg rounded-tr-none bg-wa-bubble p-2 shadow-sm">Can I book a visit?</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section id="services" className="mx-auto max-w-6xl px-4 py-16">
        <h2 className="text-3xl font-bold text-slate-900">Diagnostic services</h2>
        <p className="mt-2 max-w-2xl text-slate-600">A veterinarian decides which test is right for your animal. Contact us for availability, sample requirements and pricing.</p>
        <div className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {SERVICES.map(({ icon: Icon, title, text }) => (
            <div key={title} className="rounded-2xl border border-slate-100 p-6 shadow-sm transition hover:shadow-md">
              <Icon className="h-8 w-8 text-wa-teal" />
              <h3 className="mt-4 font-semibold text-slate-900">{title}</h3>
              <p className="mt-1 text-sm text-slate-600">{text}</p>
            </div>
          ))}
        </div>
      </section>

      <section id="products" className="bg-slate-50">
        <div className="mx-auto max-w-6xl px-4 py-16">
          <h2 className="text-3xl font-bold text-slate-900">Bird care products</h2>
          <p className="mt-2 text-slate-600">Ask our assistant about fit and suitability for your bird.</p>
          <div className="mt-6 flex flex-wrap gap-3">
            {PRODUCTS.map((p) => <span key={p} className="rounded-full bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm">{p}</span>)}
          </div>
        </div>
      </section>

      <section id="contact" className="mx-auto max-w-6xl px-4 py-16">
        <h2 className="text-3xl font-bold text-slate-900">Visit or contact us</h2>
        <div className="mt-6 grid gap-5 md:grid-cols-3" data-testid="clinic-info">
          <div className="rounded-2xl border border-slate-100 p-6 shadow-sm">
            <MapPin className="h-6 w-6 text-wa-teal" />
            <p className="mt-3 font-semibold">{clinic.name}</p>
            <p className="mt-1 text-sm text-slate-600">{clinic.address}</p>
          </div>
          <div className="rounded-2xl border border-slate-100 p-6 shadow-sm">
            <Phone className="h-6 w-6 text-wa-teal" />
            <p className="mt-3 font-semibold">Phone</p>
            <p className="mt-1 text-sm"><a className="text-wa-dark underline" href={`tel:${clinic.phone_primary.replace(/\s/g, "")}`}>{clinic.phone_primary}</a></p>
            <p className="text-sm"><a className="text-wa-dark underline" href={`tel:${clinic.phone_secondary.replace(/\s/g, "")}`}>{clinic.phone_secondary}</a></p>
          </div>
          <div className="rounded-2xl border border-slate-100 p-6 shadow-sm">
            <Mail className="h-6 w-6 text-wa-teal" />
            <p className="mt-3 font-semibold">Email & web</p>
            <p className="mt-1 text-sm"><a className="text-wa-dark underline" href={`mailto:${clinic.email}`}>{clinic.email}</a></p>
            <p className="text-sm"><a className="text-wa-dark underline" href={clinic.website} target="_blank" rel="noreferrer">{clinic.website.replace(/^https?:\/\//, "")}</a></p>
          </div>
        </div>
      </section>

      <section id="privacy" className="border-t border-slate-100 bg-slate-50">
        <div className="mx-auto max-w-6xl px-4 py-10 text-sm text-slate-600">
          <h2 className="flex items-center gap-2 text-base font-semibold text-slate-900"><ShieldCheck className="h-5 w-5 text-wa-teal" /> Privacy</h2>
          <p className="mt-2 max-w-3xl">
            Chat messages, photos and appointment details are stored securely to provide the service and are not shared with other
            pet owners. Photos are kept in private storage. The assistant asks only for information it needs. The AI assistant
            provides preliminary information and is not a substitute for examination by a veterinarian.
          </p>
        </div>
      </section>

      <footer className="bg-wa-dark py-6 text-center text-sm text-emerald-100">© {new Date().getFullYear()} {clinic.name}</footer>

      <button onClick={onChat} aria-label="Chat with us" data-testid="fab-chat"
        className="fixed bottom-5 right-5 z-30 flex h-14 items-center gap-2 rounded-full bg-wa-green px-5 font-semibold text-white shadow-xl transition hover:scale-105">
        <MessageCircle className="h-6 w-6" /> <span className="hidden sm:inline">Chat with us</span>
      </button>
    </div>
  );
}
