// The camera button shows the view a click will open, on both phone and desktop.
const button = document.getElementById("modeBtn");
if (button) {
  const icons = {
    relative: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="m15.3 15.3 5 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="8.1" cy="8.4" r="1.3" fill="currentColor"/><circle cx="12.8" cy="11.8" r="1.3" fill="currentColor"/></svg>',
    eci: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M4 12h16M12 4c-3 3-3 13 0 16M12 4c3 3 3 13 0 16" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
  };
  const sync = () => {
    const destination = /relative/i.test(button.getAttribute("aria-label") || button.title) ? "relative" : "eci";
    button.innerHTML = icons[destination];
    button.dataset.destination = destination;
  };
  new MutationObserver(sync).observe(button, { attributes: true, attributeFilter: ["aria-label"] });
  sync();
}
