import { episodeChapters } from "./episode-feed.js?v=7";

function periodLabel(chapters) {
  const season = center => {
    const date = new Date(center), month = date.getUTCMonth() + 1;
    return { part: month <= 4 ? "early" : month <= 8 ? "mid" : "late", year: date.getUTCFullYear() };
  };
  const first = season(chapters[0].center), last = season(chapters.at(-1).center);
  return first.year === last.year && first.part === last.part ? `in ${first.part} ${first.year}`
    : first.year === last.year ? `from ${first.part} to ${last.part} ${first.year}`
      : `from ${first.part} ${first.year} to ${last.part} ${last.year}`;
}

export function installEpisodeNavigation(focus, episodes, assetId, { review = false, period = true } = {}) {
  if (!focus) return;
  focus.nextElementSibling?.classList.contains("episode-neighbors") && focus.nextElementSibling.remove();
  const rows = episodes.filter(row => /^(true|yes|1)$/i.test(row.Frontend || ""));
  try {
    const order = JSON.parse(localStorage.getItem("espl-episode-order-v1") || "null");
    if (Array.isArray(order) && order.length === rows.length &&
        new Set(order).size === rows.length && rows.every(row => order.includes(row.ID)))
      rows.sort((a, b) => order.indexOf(a.ID) - order.indexOf(b.ID));
  } catch (error) { console.warn("Could not restore episode sort order", error); }
  const index = rows.findIndex(row => row.ID === assetId);
  if (index < 0 || !rows.length) return;
  const current = rows[index], chapters = episodeChapters(current);
  const libraryLink = focus.querySelector(".episode-focus-link");
  if (libraryLink) {
    const destination = new URL("https://espl.ae.gatech.edu/research/tables/proximity/");
    destination.searchParams.set("episode", current["Episode ID"]);
    libraryLink.href = destination.href;
    libraryLink.target = "_top";
  }
  if (period && chapters.length && !focus.querySelector(".episode-focus-period")) {
    const label = focus.ownerDocument.createElement("span");
    label.className = "episode-focus-period"; label.textContent = periodLabel(chapters);
    focus.querySelector(".episode-focus-link")?.append(label);
  }
}
