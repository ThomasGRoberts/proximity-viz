const author = "Engineering Space Policy Laboratory, Georgia Institute of Technology";
const series = "Episodes of Concerning Satellite Proximity";
const published = "November 23, 2026";
const accessed = () => new Intl.DateTimeFormat("en-US", { year: "numeric", month: "long", day: "numeric" }).format(new Date());

export const citationStyles = [
  ["chicago", "Chicago"], ["apa", "APA"], ["mla", "MLA"], ["un", "UN"],
];

export function citationText(title, url, style) {
  const date = accessed();
  const sameAsSeries = title.trim().replace(/\s+/g, " ").toLowerCase() === series.toLowerCase();
  if (style === "apa") return `${author}. (2026, November 23). ${title}.${sameAsSeries ? "" : ` ${series}.`} Retrieved ${date}, from ${url}`;
  if (style === "mla") return `${author}. “${title}.” ${sameAsSeries ? "" : `${series}, `}Georgia Institute of Technology, 23 Nov. 2026, ${url}. Accessed ${date}.`;
  if (style === "un") return `${author}, “${title}”${sameAsSeries ? "" : `, ${series}`} (Atlanta, Georgia, Georgia Institute of Technology, 23 November 2026). Available at ${url} (accessed ${date}).`;
  return `${author}, “${title},”${sameAsSeries ? "" : ` ${series},`} published ${published}, accessed ${date}, ${url}.`;
}

// Synchronous fallback matters inside the lab site's cross-origin iframe.
export async function copyText(value) {
  const legacyCopy = () => {
    const input = document.createElement("textarea");
    input.value = value;
    input.readOnly = true;
    input.style.cssText = "position:fixed;left:-9999px;top:0;opacity:0";
    const focused = document.activeElement;
    document.body.append(input);
    input.focus(); input.select();
    let copied = false;
    try { copied = document.execCommand("copy"); } catch { /* Clipboard access may be restricted. */ }
    input.remove(); focused?.focus?.({ preventScroll: true });
    return copied;
  };
  if (window.parent !== window && legacyCopy()) return true;
  if (navigator.clipboard?.writeText) {
    try { await navigator.clipboard.writeText(value); return true; } catch { /* Use selection fallback. */ }
  }
  return legacyCopy();
}

export function citationMenu({ title, url, onCopy, label = "Cite" }) {
  const host = document.createElement("div"); host.className = "citation-menu";
  const trigger = document.createElement("button"); trigger.type = "button"; trigger.className = "episode-utility citation-trigger";
  trigger.setAttribute("aria-haspopup", "true"); trigger.setAttribute("aria-expanded", "false");
  trigger.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3.5h11l3 3v14H5zM16 3.5v3h3M8 11h8M8 14h8M8 17h5"/></svg><span>${label}</span>`;
  const options = document.createElement("div"); options.className = "citation-options"; options.hidden = true;
  for (const [style, label] of citationStyles) {
    const item = document.createElement("button"); item.type = "button"; item.textContent = label;
    item.addEventListener("click", () => { options.hidden = true; trigger.setAttribute("aria-expanded", "false"); onCopy(citationText(title, url, style)); });
    options.append(item);
  }
  trigger.addEventListener("click", () => { options.hidden = !options.hidden; trigger.setAttribute("aria-expanded", String(!options.hidden)); });
  document.addEventListener("pointerdown", event => { if (!host.contains(event.target)) { options.hidden = true; trigger.setAttribute("aria-expanded", "false"); } });
  host.append(trigger, options);
  return host;
}
