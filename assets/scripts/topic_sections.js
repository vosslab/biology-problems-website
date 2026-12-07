"use strict";

document.addEventListener("DOMContentLoaded", () => {
  const contents = document.querySelector(".topic-page .topic-contents");
  if (!contents) return;

  const page = contents.closest(".topic-page");
  const panels = page.querySelectorAll(".topic-section-banks");

  function fragmentTarget(hash) {
    try {
      return document.getElementById(decodeURIComponent(hash.slice(1)));
    } catch {
      return null;
    }
  }

  function panelFor(target) {
    return target?.closest(".topic-section")?.querySelector(".topic-section-banks");
  }

  const linkedPanel = panelFor(fragmentTarget(window.location.hash));
  panels.forEach((panel, index) => { panel.open = index === 0 || panel === linkedPanel; });

  contents.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", (event) => {
      if (event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
      const heading = fragmentTarget(link.hash);
      const panel = panelFor(heading);
      if (!panel) return;
      panel.open = true;
      heading.focus({ preventScroll: true });
    });
  });

  window.addEventListener("hashchange", () => {
    const target = fragmentTarget(window.location.hash);
    const panel = panelFor(target);
    if (panel && !panel.open) {
      panel.open = true;
      target.scrollIntoView();
    }
  });
});
