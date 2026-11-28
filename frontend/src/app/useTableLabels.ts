import { RefObject, useEffect } from "react";

/** Copies each column header onto its cells (data-label) so tables can reflow into cards on phones. */
export function useTableLabels(root: RefObject<HTMLElement>) {
  useEffect(() => {
    const el = root.current;
    if (!el || typeof MutationObserver === "undefined") return;
    let queued = false;
    const label = () => {
      queued = false;
      el.querySelectorAll("table").forEach(t => {
        const heads = Array.from(t.querySelectorAll("thead th")).map(th => th.textContent?.trim() ?? "");
        if (!heads.length) { t.classList.add("ptable"); return; }
        t.classList.add("rtable");
        t.querySelectorAll("tbody tr").forEach(tr => {
          let col = 0;
          Array.from(tr.children).forEach(td => {
            const h = heads[col] ?? "";
            if (td.getAttribute("data-label") !== h) td.setAttribute("data-label", h);
            col += Number((td as HTMLTableCellElement).colSpan || 1);
          });
        });
      });
    };
    const obs = new MutationObserver(() => { if (!queued) { queued = true; requestAnimationFrame(label); } });
    obs.observe(el, { childList: true, subtree: true });
    label();
    return () => obs.disconnect();
  }, [root]);
}
