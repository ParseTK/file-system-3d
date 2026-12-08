import type { PositionedNode, Scene } from "./layout.js";

export function renderTree(
  canvas: HTMLCanvasElement,
  scene: Scene,
  selectedPath: string | null,
  zoom = 1,
) {
  const drawingContext = canvas.getContext("2d");
  if (!drawingContext) return;

  const pixelRatio = Math.min(2, window.devicePixelRatio || 1);
  const scale = zoom * pixelRatio;
  canvas.width = Math.round(scene.width * scale);
  canvas.height = Math.round(scene.height * scale);
  canvas.style.width = (scene.width * zoom) + "px";
  canvas.style.height = (scene.height * zoom) + "px";
  drawingContext.setTransform(scale, 0, 0, scale, 0, 0);

  const byPath = new Map(scene.nodes.map(node => [node.path, node]));
  for (const node of scene.nodes) {
    const parent = node.parentPath === null ? undefined : byPath.get(node.parentPath);
    if (!parent) continue;

    const isEdgeHighlighted = node.role === "active" ||
        node.role === "ancestor" ||
        node.path === selectedPath;
    const fromY = parent.y + 28;
    const toY = node.y - 12;
    const bendY = (fromY + toY) / 2;
    drawingContext.globalAlpha = node.role === "sibling" && !isEdgeHighlighted ? 0.35 : 1;
    drawingContext.strokeStyle = isEdgeHighlighted ? "#65f1ca" : "#476a84";
    drawingContext.lineWidth = isEdgeHighlighted ? 2 : 1;
    drawingContext.beginPath();
    drawingContext.moveTo(parent.x, fromY);
    drawingContext.bezierCurveTo(parent.x, bendY, node.x, bendY, node.x, toY);
    drawingContext.stroke();
  }

  for (const node of scene.nodes) {
    drawNode(drawingContext, node, node.path === selectedPath);
  }
  drawingContext.globalAlpha = 1;
}

function drawNode(
  drawingContext: CanvasRenderingContext2D,
  node: PositionedNode,
  selected: boolean,
) {
  const { x, y, role, kind } = node;
  const folder = kind === "folder";

  drawingContext.save();
  drawingContext.translate(x, y);
  drawingContext.globalAlpha = role === "sibling" && !selected ? 0.46 : 1;
  drawingContext.fillStyle = folder ? "#65f1ca" : "#81a8ff";
  drawingContext.beginPath();

  if (folder) {
    drawingContext.moveTo(-12, -8);
    drawingContext.lineTo(-3, -8);
    drawingContext.lineTo(0, -5);
    drawingContext.lineTo(12, -5);
    drawingContext.lineTo(12, 8);
    drawingContext.lineTo(-12, 8);
  } else {
    drawingContext.moveTo(-8, -10);
    drawingContext.lineTo(2, -10);
    drawingContext.lineTo(8, -4);
    drawingContext.lineTo(8, 10);
    drawingContext.lineTo(-8, 10);
  }

  drawingContext.closePath();
  drawingContext.fill();
  if (!folder) {
    drawingContext.strokeStyle = "#132536";
    drawingContext.beginPath();
    drawingContext.moveTo(2, -10);
    drawingContext.lineTo(2, -4);
    drawingContext.lineTo(8, -4);
    drawingContext.stroke();
  }

  if (selected || role === "active") {
    drawingContext.strokeStyle = "#e2fff7";
    drawingContext.strokeRect(-16, -15, 32, 30);
  }

  drawingContext.fillStyle = "#dbe9f4";
  drawingContext.font = "12px monospace";
  drawingContext.textAlign = "center";
  drawingContext.fillText(node.name.length > 15 ? node.name.slice(0, 14) + "…" : node.name, 0, 25);
  drawingContext.restore();
}