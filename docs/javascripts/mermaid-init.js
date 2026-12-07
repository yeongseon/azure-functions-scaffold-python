(function () {
  if (typeof mermaid === "undefined") return;

  let rendering = false;
  let pending = false;

  const renderMermaid = async function () {
    pending = true;
    if (rendering) return;
    rendering = true;

    try {
      // Serialize palette changes that arrive while Mermaid is rendering.
      while (pending) {
        pending = false;
        const nodes = Array.from(document.querySelectorAll(".mermaid"));
        if (nodes.length === 0) continue;
        const scheme = document.body.dataset.mdColorScheme;
        const dark = scheme === "slate";
        const ink = dark ? "#eceff4" : "#24262d";
        const surface = dark ? "#1e2129" : "#ffffff";
        const nodeFill = dark ? "#303644" : "#f0f2f5";
        const border = dark ? "#c5cbd6" : "#515b6b";
        mermaid.initialize({
          startOnLoad: false,
          theme: "base",
          themeVariables: {
            darkMode: dark,
            background: surface,
            primaryColor: nodeFill,
            secondaryColor: nodeFill,
            tertiaryColor: nodeFill,
            primaryTextColor: ink,
            secondaryTextColor: ink,
            tertiaryTextColor: ink,
            primaryBorderColor: border,
            secondaryBorderColor: border,
            tertiaryBorderColor: border,
            textColor: ink,
            lineColor: ink,
            edgeLabelBackground: surface,
            actorBkg: nodeFill,
            actorBorder: border,
            actorTextColor: ink,
            actorLineColor: border,
            signalColor: ink,
            signalTextColor: ink,
            labelBoxBkgColor: nodeFill,
            labelBoxBorderColor: border,
            labelTextColor: ink,
            loopTextColor: ink,
            noteBkgColor: nodeFill,
            noteTextColor: ink,
            noteBorderColor: border,
          },
        });
        for (const node of nodes) {
          // Mermaid replaces the source with SVG; preserve source before the first run.
          if (node.dataset.mermaidSource === undefined) {
            node.dataset.mermaidSource = node.textContent;
          }
          node.textContent = node.dataset.mermaidSource;
          node.removeAttribute("data-processed");
          node.tabIndex = 0;
          node.setAttribute("role", "region");
          node.setAttribute("aria-label", "Diagram; use arrow keys to scroll horizontally");
        }
        await mermaid.run({ nodes });
        for (const node of nodes) {
          const svg = node.querySelector("svg");
          if (svg) svg.style.width = `${svg.viewBox.baseVal.width}px`;
          node.dataset.renderedScheme = scheme;
        }
      }
    } finally {
      rendering = false;
    }
  };

  new MutationObserver(renderMermaid).observe(document.body, {
    attributes: true,
    attributeFilter: ["data-md-color-scheme"],
  });

  if (typeof document$ !== "undefined") {
    document$.subscribe(renderMermaid);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", renderMermaid);
  } else {
    renderMermaid();
  }
})();
