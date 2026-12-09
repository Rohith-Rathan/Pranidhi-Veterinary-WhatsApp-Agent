import { useEffect, useState } from "react";
import { api, type AppConfig } from "@/api";
import Chat from "@/pages/Chat";
import Home from "@/pages/Home";

type Page = "home" | "chat";
const pageFromPath = (): Page => (window.location.pathname.startsWith("/chat") ? "chat" : "home");

export default function App() {
  const [page, setPage] = useState<Page>(pageFromPath());
  const [config, setConfig] = useState<AppConfig | null>(null);

  useEffect(() => {
    api.config().then(setConfig).catch(() => setConfig(null)); // pages fall back to defaults
    const onPop = () => setPage(pageFromPath());
    window.addEventListener("popstate", onPop);
    return () => window.removeEventListener("popstate", onPop);
  }, []);

  const go = (next: Page) => {
    window.history.pushState({}, "", next === "chat" ? "/chat" : "/");
    setPage(next);
    window.scrollTo(0, 0);
  };

  return page === "chat" ? <Chat config={config} onBack={() => go("home")} /> : <Home config={config} onChat={() => go("chat")} />;
}
