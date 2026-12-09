import {
    isCommandResponse,
    type CommandResponse,
    type ModelId,
} from "../types/command-response.js";

const COMMAND_URL = "/command";
// change to enum at some point
const HTTP_FORBIDDEN = 403;

async function requestDirectory(
    url: string,
    token: string,
    payload: Record<string, string>,
): Promise<CommandResponse> {
    let response: Response;

    try {
        response = await fetch(url, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-FS3D-Token": token,
          },
          body: JSON.stringify(payload),
        });
    } catch (error) {
        throw new Error("Unable to connect to server.", { cause: error});
    }

    if (response.status === HTTP_FORBIDDEN) {
        throw new Error(
            "Access denied. Open the full URL printed by fs3d",
        );
    }

    if (!response.ok) {
        throw new Error(`Request failed (${response.status}).`);
    }

    let body: unknown;

    try {
        body = await response.json();
    } catch (error) {
        throw new Error("Invalid response from server.", { cause: error, });
    }

    if (!isCommandResponse(body)) {
        throw new Error("Unexpected server response.");
    }

    return body;
}

export function sendCommand(line: string, token: string, model: ModelId) {
  return requestDirectory(COMMAND_URL, token, { line, model });
}

export async function sendLabCommand(
  action: "start" | "restart" | "retry" | "run", line: string, token: string,
): Promise<CommandResponse> {
  const result = await requestDirectory("/lab", token, { action, line });
  if (!result.lab) throw new Error("Lab progress was missing from the response.");
  return result;
}