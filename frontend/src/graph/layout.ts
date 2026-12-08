import type { TreeNode } from "../types/command-response.js";

export type PositionedNode = TreeNode & { x: number; y: number };

export type Scene = {
  width: number;
  height: number;
  nodes: PositionedNode[];
};

const COLUMN_GAP = 105;
const ROW_GAP = 92;
const PADDING = 55;

export function layoutTree(tree: TreeNode[]): Scene {
  const levels = new Map<number, TreeNode[]>();

  for (const node of tree) {
    const level = levels.get(node.depth) ?? [];
    level.push(node);
    levels.set(node.depth, level);
  }

  const widest = Math.max(1, ...Array.from(levels.values(), row => row.length));
  const maxDepth = Math.max(0, ...levels.keys());
  const width = Math.max(540, (widest - 1) * COLUMN_GAP + 2 * PADDING);
  const nodes: PositionedNode[] = [];

  for (const [depth, row] of levels) {
    row.forEach((node, index) => {
      nodes.push({
        ...node,
        x: width / 2 + (index - (row.length - 1) / 2) * COLUMN_GAP,
        y: PADDING + depth * ROW_GAP,
      });
    });
  }

  return { width, height: 2 * PADDING + maxDepth * ROW_GAP, nodes };
}