/* Shared panel and playback geometry for every full episode, including E-002. */
const GAP = 14;
const panel = () => document.getElementById("ui");
const dock = () => document.getElementById("playbackDock");
let dockObserver;
let dockMutationObserver;
let activeDock;
let frame = 0;
const tableIcon = '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="8" y="9" width="32" height="8" rx="2" fill="#edcc73"/><rect x="8" y="19" width="32" height="8" rx="1" fill="#eaaa00" opacity=".45"/><path d="M8 17h32M8 28h32M8 39h32M20 17v22M30 17v22M8 17v22h32V17" fill="none" stroke="#76664b" stroke-width="1.3"/></svg>';

function updateSharedControls(ui, playback) {
  const focus = ui.querySelector(".episode-focus-link");
  if (focus && !focus.querySelector(".episode-choose-icon")) {
    const choose = document.createElement("span");
    choose.className = "episode-choose-icon";
    choose.innerHTML = `<span class="episode-choose-mark">${tableIcon}</span><span>Choose another episode</span><span class="episode-choose-arrow" aria-hidden="true">→</span>`;
    focus.append(choose);
  }
  const period = focus?.querySelector(".episode-focus-period");
  const title = focus?.querySelector(".titleEpisode");
  if (period && title && period.parentElement !== title) title.append(" ", period);
  const time = ui.querySelector("#timeDisplay");
  const row = playback.querySelector(".playbackRow");
  if (time && row && document.body.matches(".e001-shared,.e002-shared") && time.parentElement !== row) { time.hidden = false; row.append(time); }
  const abbreviate = node => {
    if (!node) return;
    const value = node.textContent.trim();
    const match = value.match(/^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+(\d{1,2}),?\s+(\d{4}),?\s+(?:at\s+)?(\d{2}:\d{2})/i);
    if (match) {
      const next = `${match[1]}. ${match[2]}, ${match[3]} at ${match[4]}`;
      if (value !== next) node.textContent = next;
    }
  };
  abbreviate(time);
  abbreviate(playback.querySelector("#sliderNow"));

  const sticky = ui.querySelector("#pairSticky, #e001PairSticky");
  if (sticky) {
    const names = [...sticky.querySelectorAll("b")].filter(node => !node.closest("[hidden]"))
      .map(node => node.textContent.trim()).filter(Boolean);
    if (names.length >= 2) {
      let pair = sticky.querySelector(".episode-pair-names");
      if (!pair) { pair = document.createElement("span"); pair.className = "episode-pair-names"; sticky.append(pair); }
      const label = `${names[0]} + ${names.at(-1)}`;
      if (pair.dataset.label !== label) {
        pair.dataset.label = label;
        pair.replaceChildren();
        for (const [index, name] of [names[0], names.at(-1)].entries()) {
          if (index) pair.append(document.createTextNode(" + "));
          const dot = document.createElement("i"); dot.className = `episode-pair-dot episode-pair-dot-${index + 1}`; dot.setAttribute("aria-hidden", "true");
          pair.append(dot, document.createTextNode(name));
        }
      }
    }
  }

  let toggle = document.getElementById("panelToggleBtn") || document.getElementById("episodePanelToggle");
  if (!toggle) {
    toggle = document.createElement("button");
    toggle.id = "episodePanelToggle";
    toggle.type = "button";
    toggle.addEventListener("click", () => {
      const collapsed = document.body.classList.toggle("episode-panel-collapsed");
      toggle.setAttribute("aria-expanded", String(!collapsed));
      toggle.setAttribute("aria-label", collapsed ? "Show control panel" : "Hide control panel");
      toggle.textContent = collapsed ? "›" : "‹";
      schedule();
    });
    document.body.append(toggle);
  }
  if (toggle.id === "episodePanelToggle") {
    const collapsed = document.body.classList.contains("episode-panel-collapsed");
    toggle.setAttribute("aria-expanded", String(!collapsed));
    toggle.setAttribute("aria-label", collapsed ? "Show control panel" : "Hide control panel");
    toggle.style.top = `${Math.max(12, ui.offsetTop + 32)}px`;
    toggle.style.left = collapsed ? "0px" : `${ui.offsetLeft + ui.offsetWidth - 1}px`;
  }
}

function update() {
  frame = 0;
  const ui = panel(), playback = dock();
  if (!ui || !playback) return;
  updateSharedControls(ui, playback);
  if (playback !== activeDock) {
    dockObserver?.disconnect();
    dockMutationObserver?.disconnect();
    activeDock = playback;
    dockObserver = new ResizeObserver(schedule);
    dockObserver.observe(playback);
    dockMutationObserver = new MutationObserver(schedule);
    dockMutationObserver.observe(playback, { childList: true, subtree: true });
  }

  const chapters = playback.querySelector(".chapter-switch, .e001-chapters, [class$='-chapters']");
  if (chapters) {
    const single = chapters.querySelectorAll("button").length === 1;
    document.body.classList.toggle("episode-single-chapter", single);
    if (chapters.hidden !== single) chapters.hidden = single;
  }

  if (innerWidth <= 760) {
    ui.style.removeProperty("max-height");
    ui.style.removeProperty("min-height");
    return;
  }
  const top = ui.getBoundingClientRect().top;
  const inFlow = ui.parentElement === playback.parentElement && getComputedStyle(playback).position !== "fixed";
  const available = inFlow
    ? innerHeight - top - playback.offsetHeight - 18 - GAP
    : playback.getBoundingClientRect().top - top - GAP;
  const next = `${Math.max(120, Math.floor(available))}px`;
  if (ui.style.maxHeight !== next) ui.style.setProperty("max-height", next, "important");
  if (document.body.classList.contains("episode-single-chapter")) {
    if (ui.style.minHeight !== next) ui.style.setProperty("min-height", next, "important");
  } else ui.style.removeProperty("min-height");
}

function schedule() {
  if (!frame) frame = requestAnimationFrame(update);
}

const attach = setInterval(() => {
  if (!panel() || !dock()) return;
  clearInterval(attach);
  schedule();
}, 100);
addEventListener("resize", schedule);
setInterval(() => { const ui = panel(), playback = dock(); if (ui && playback) updateSharedControls(ui, playback); }, 500);
schedule();
