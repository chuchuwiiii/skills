// Run in the page, then call: markChanges([[selector, "New" | "Changed" | "Removed", row, note]])
// Calling it again replaces the previous boxes; markChanges([]) clears them.
window.markChanges = (targets) => {
  const colors = { New: "#16a34a", Changed: "#ea580c", Removed: "#dc2626" };
  document.querySelectorAll("[data-cook-it-mark]").forEach((box) => box.remove());

  for (const [selector, kind, row, note] of targets) {
    const color = colors[kind];
    if (!color) throw new Error(`Unknown kind: ${kind}`);
    const target = document.querySelector(selector);
    if (!target) throw new Error(`No match: ${selector}`);
    const rect = target.getBoundingClientRect();
    if (!rect.width || !rect.height) throw new Error(`Not visible: ${selector}`);

    const box = document.createElement("div");
    box.dataset.cookItMark = "";
    // Popovers render in the top layer, so boxes show over modals and are not clipped by overflow.
    box.popover = "manual";
    box.style.cssText = `position:absolute;inset:auto;margin:0;padding:0;overflow:visible;background:none;pointer-events:none;box-sizing:border-box;left:${rect.left + scrollX - 6}px;top:${rect.top + scrollY - 6}px;width:${rect.width + 12}px;height:${rect.height + 12}px;border:3px solid ${color};border-radius:6px`;

    const label = document.createElement("b");
    label.textContent = `${row} ${kind}: ${note}`;
    // Above the box, or below it when there is no room at the top of the page.
    const side = rect.top + scrollY < 32 ? "top" : "bottom";
    label.style.cssText = `position:absolute;left:-3px;${side}:100%;padding:2px 8px;background:${color};color:#fff;font:600 13px system-ui;white-space:nowrap`;

    box.append(label);
    document.body.append(box);
    box.showPopover();
  }
};
