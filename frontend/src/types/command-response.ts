export type Entry = {
        name: string;
        kind: "folder" | "file";
        purpose: string | null;
    };

export type CommandResponse = {
        model: ModelId;
        cwd: string;
        view: string;
        entries: Entry[];
        output: string;
        error: boolean;
        tree: TreeNode[];
    };

export type TreeNode = Entry & {
  path: string;
  parentPath: string | null;
  depth: number;
  role: "active" | "ancestor" | "sibling" | "child";
    };

export type ModelId = "ubuntu" | "windows" | "macos";

function isRecord(value: unknown): value is Record<string, unknown> {
        return typeof value === "object" && value !== null;
    }

export function isModelId(value: unknown): value is ModelId {
  return value === "ubuntu" ||
  value === "windows" ||
  value === "macos";
}

function isEntry(value: unknown): value is Entry {
        return (
            isRecord(value) &&
            typeof value.name === "string" &&
            (value.kind === "folder" || value.kind === "file") &&
            (typeof value.purpose === "string" || value.purpose === null)
            );
    }

function isTreeNode(value: unknown): value is TreeNode {
  return (
    isRecord(value) &&
    typeof value.path === "string" &&
    (typeof value.parentPath === "string" || value.parentPath === null) &&
    typeof value.depth === "number" &&
    Number.isInteger(value.depth) &&
    value.depth >= 0 &&
    (
      value.role === "active" ||
      value.role === "ancestor" ||
      value.role === "sibling" ||
      value.role === "child"
    ) &&
    isEntry(value)
  );
}

export function isCommandResponse(value: unknown): value is CommandResponse {
        return isRecord(value) &&
            typeof value.cwd === "string" &&
            typeof value.view === "string" &&
            typeof value.output === "string" &&
            typeof value.error === "boolean" &&
            Array.isArray(value.entries) &&
            value.entries.every(isEntry) &&
            Array.isArray(value.tree) &&
            value.tree.every(isTreeNode);
    }