export type Entry = {
        name: string;
        kind: "folder" | "file";
        purpose: string | null;
    };

export type CommandResponse = {
        cwd: string;
        view: string;
        entries: Entry[];
        output: string;
        error: boolean;
    }

function isRecord(value: unknown): value is Record<string, unknown> {
        return typeof value === "object" && value !== null;
    }

function isEntry(value: unknown): value is Entry {
        return (
            isRecord(value) &&
            typeof value.name === "string" &&
            (value.kind === "folder" || value.kind === "file") &&
            (typeof value.purpose === "string" || value.purpose === null)
            );
    }

export function isCommandResponse(value: unknown): value is CommandResponse {
        return isRecord(value) &&
            typeof value.cwd === "string" &&
            typeof value.view === "string" &&
            typeof value.output === "string" &&
            typeof value.error === "boolean" &&
            Array.isArray(value.entries) && value.entries.every(isEntry);
    }