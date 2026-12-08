import { sendCommand } from "./api/api.js";
import { bindGraphInteraction } from "./graph/interaction.js";
import { layoutTree, type Scene } from "./graph/layout.js";
import { renderTree } from "./graph/render.js";
import {
  isModelId,
  type CommandResponse,
  type ModelId,
  type TreeNode,
} from "./types/command-response.js";
import { showDetails } from "./ui/details.js";

function requireElement<T extends Element>(
  selector: string,
  elementType: new () => T,
): T {
  const element = document.querySelector(selector);

  if (!(element instanceof elementType)) {
    throw new Error(`Missing or incorrect element: ${selector}`);
  }

  return element;
}

const terminalElements = {
  form: requireElement("#terminal", HTMLFormElement),
  input: requireElement("#line", HTMLInputElement),
  runButton: requireElement("#run", HTMLButtonElement),
  workingDirectory: requireElement("#cwd", HTMLElement),
  displayedDirectory: requireElement("#view", HTMLElement),
  output: requireElement("#output", HTMLPreElement),
  directoryHeading: requireElement("#directory-contents-title", HTMLHeadingElement),
  entries: requireElement("#entries", HTMLUListElement),
};

const graphElements = {
  canvas: requireElement("#graph", HTMLCanvasElement),
  detailsPanel: requireElement("#details", HTMLElement),
  zoomInButton: requireElement("#zoom-in", HTMLButtonElement),
  zoomOutButton: requireElement("#zoom-out", HTMLButtonElement),
};

const modelSelector = requireElement("#filesystem", HTMLSelectElement);
const token = location.hash.slice(1);
const MIN_ZOOM = 0.55;
const MAX_ZOOM = 1.75;
const ZOOM_STEP = 0.15;

let currentModel: ModelId = "ubuntu";
let scene: Scene | null = null;
let activeNode: TreeNode | null = null;
let selectedNode: TreeNode | null = null;
let zoom = 1;

function repaintGraph(): void {
  if (scene) {
    renderTree(graphElements.canvas, scene, selectedNode?.path ?? null, zoom);
  }
}

function selectNode(node: TreeNode | null): void {
  selectedNode = node;
  showDetails(graphElements.detailsPanel, selectedNode ?? activeNode);
  repaintGraph();
}

async function openFolder(node: TreeNode): Promise<void> {
  if (node.kind !== "folder") return;

  const quotedPath = "'" + node.path.replaceAll("'", "'\"'\"'") + "'";
  const result = await runCommand("cd " + quotedPath);

  if (result !== null) {
    terminalElements.directoryHeading.focus();
  }
}

function updateDirectory(result: CommandResponse): void {
  scene = layoutTree(result.tree);
  activeNode = result.tree.find(node => node.role === "active") ?? null;
  selectNode(null);

  const children = result.tree.filter(node => node.role === "child");
  const items = children.map(node => {
    const item = document.createElement("li");

    const selectButton = document.createElement("button");
    selectButton.type = "button";
    selectButton.textContent = node.name;
    selectButton.addEventListener("click", () => selectNode(node));
    item.append(selectButton);

    if (node.kind === "folder") {
      const openButton = document.createElement("button");
      openButton.type = "button";
      openButton.textContent = "Open";
      openButton.setAttribute("aria-label", `Open ${node.name}`);
      openButton.addEventListener("click", () => {
        void openFolder(node);
      });
      item.append(" ", openButton);
    }

    return item;
  });

  terminalElements.entries.replaceChildren(...items);
}

async function runCommand(
  line: string,
  requestedModel: ModelId = currentModel,
): Promise<CommandResponse | null> {
  if (terminalElements.runButton.disabled) return null;

  terminalElements.runButton.disabled = true;
  modelSelector.disabled = true;

  try {
    const result = await sendCommand(line, token, requestedModel);
    currentModel = result.model;

    terminalElements.workingDirectory.textContent = result.cwd;
    terminalElements.displayedDirectory.textContent = result.view;
    terminalElements.output.textContent = result.error
      ? `Error: ${result.output}`
      : result.output;

    updateDirectory(result);
    return result;
  } catch (error) {
    terminalElements.output.textContent =
      error instanceof Error ? error.message : "Request failed.";
    return null;
  } finally {
    terminalElements.runButton.disabled = false;
    modelSelector.value = currentModel;
    modelSelector.disabled = false;
  }
}

bindGraphInteraction(
  graphElements.canvas,
  () => scene,
  selectNode,
  node => {
    void openFolder(node);
  },
);

graphElements.zoomInButton.addEventListener("click", () => {
  zoom = Math.min(MAX_ZOOM, zoom + ZOOM_STEP);
  repaintGraph();
});

graphElements.zoomOutButton.addEventListener("click", () => {
  zoom = Math.max(MIN_ZOOM, zoom - ZOOM_STEP);
  repaintGraph();
});

modelSelector.addEventListener("change", () => {
  const choice = modelSelector.value;

  if (isModelId(choice) && choice !== currentModel) {
    void runCommand("", choice);
  }
});

terminalElements.form.addEventListener("submit", async event => {
  event.preventDefault();

  const input = terminalElements.input;
  const submittedText = input.value;
  const line = submittedText.trim();

  if (!line || terminalElements.runButton.disabled) return;

  const result = await runCommand(line);

  if (result !== null && input.value === submittedText) {
    input.value = "";
  }

  input.focus();
});

void runCommand("");