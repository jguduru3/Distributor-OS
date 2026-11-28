import { useEffect, useState } from "react";

export type Theme = "auto" | "light" | "dark";
const KEY = "dos.theme";

function read(): Theme {
  try { const v = localStorage.getItem(KEY); return v === "light" || v === "dark" ? v : "auto"; } catch { return "auto"; }
}

/** Appearance: follows the device unless the user picks light or dark; remembered on this browser. */
export function useTheme(): [Theme, (t: Theme) => void] {
  const [theme, setTheme] = useState<Theme>(read);
  useEffect(() => {
    const root = document.documentElement;
    if (theme === "auto") delete root.dataset.theme; else root.dataset.theme = theme;
    try { if (theme === "auto") localStorage.removeItem(KEY); else localStorage.setItem(KEY, theme); } catch { /* storage blocked */ }
  }, [theme]);
  return [theme, setTheme];
}
