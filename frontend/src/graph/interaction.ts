import type { PositionedNode, Scene } from "./layout.js";

export function bindGraphInteraction(
  canvas: HTMLCanvasElement,
  currentScene: () => Scene | null,
  select: (node: PositionedNode | null) => void,
  open: (node: PositionedNode) => void,
) {
  function findNodeAtPointer(event: MouseEvent) {
    const scene = currentScene();
    if (!scene) return null;

    const box = canvas.getBoundingClientRect();
    const x = (event.clientX - box.left) * scene.width / box.width;
    const y = (event.clientY - box.top) * scene.height / box.height;

    return scene.nodes.find(node => Math.abs(node.x - x) <= 45 &&
      y >= node.y - 17 && y <= node.y + 29) ?? null;
  }

  canvas.addEventListener("click", event => select(findNodeAtPointer(event)));
  canvas.addEventListener("dblclick", event => {
    const node = findNodeAtPointer(event);
    if (node) open(node);
  });
}