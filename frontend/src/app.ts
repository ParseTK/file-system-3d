import { sendCommand } from "./api/api.ts"

const form = document.querySelector("#terminal");
const input = document.querySelector("#line");
const button = document.querySelector("#run");
const cwd = document.querySelector("#cwd");
const view = document.querySelector("#view");
const output = document.querySelector("#output");
const entries = document.querySelector("#entries");

if ( !(form instanceof HTMLFormElement) ||
    !(input instanceof HTMLInputElement) ||
    !(button instanceof HTMLButtonElement) ||
    !cwd || !view || !output || !entries) {
  throw new Error("Terminal markup is incomplete.");
}

const token = location.hash.slice(1);

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const line = input.value.trim();
    if (!line || button.disabled)
    {
        return;
    }

    button.disabled = true;
    try {
        const result = await sendCommand(line, token);
        cwd.textContent = result.cwd;
        view.textContent = result.view;
        output.textContent = result.error ?
            "Error: " + result.output : result.output;

        entries.replaceChildren(...result.entries.map((entry) => {
            const item = document.createElement("li");
            item.textContent = entry.name + (
                entry.kind === "folder" ? "/" : "");
            return item;
            }));
        input.value = "";
    } catch (error) {
        output.textContent = error instanceof Error ? error.message : "Request failed.";
        } finally {
            button.disabled = false;
            input.focus();
            }
    });

