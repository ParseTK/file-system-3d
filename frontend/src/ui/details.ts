import type { TreeNode } from "../types/command-response.js";

export function showDetails(panel: HTMLElement, node: TreeNode | null) {
  const name = document.createElement("strong");
  const purpose = document.createElement("p");
  name.textContent = node?.path ?? "No entry selected";
  purpose.textContent = node?.purpose ??
    (node?.kind === "folder" ? "A folder in this model." : "");
  panel.replaceChildren(name, purpose);
}