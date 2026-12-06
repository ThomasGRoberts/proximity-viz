import { citationMenu, copyText } from "./citation-utils.js?v=4";

export function installWebsiteCitation(root = document) {
  const meta = root.querySelector(".espl-episodes-page .repo-meta");
  if (!meta || meta.querySelector(".citation-menu")) return;
  const url = "https://espl.ae.gatech.edu/research/tables/proximity/";
  const manual = document.createElement("textarea");
  manual.className = "website-citation-manual";
  manual.setAttribute("aria-label", "Select and copy the table citation");
  manual.readOnly = true;
  manual.hidden = true;
  const copy = async value => {
    manual.hidden = true;
    if (await copyText(value)) return;
    manual.value = value;
    manual.hidden = false;
    manual.focus(); manual.select();
  };
  const cite = citationMenu({ title: "Episodes of Concerning Satellite Proximity", url, onCopy: copy, label: "Cite this data repository" });
  cite.classList.add("website-citation");
  meta.append(document.createElement("span"), cite, manual);
  cite.previousElementSibling.className = "repo-meta-divider";
  cite.previousElementSibling.textContent = "•";
}

installWebsiteCitation();
