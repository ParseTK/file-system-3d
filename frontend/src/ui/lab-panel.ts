import type { LabProgress } from "../types/command-response.js";

export type LabElements = {
  panel: HTMLElement;
  progress: HTMLElement;
  title: HTMLElement;
  task: HTMLElement;
  hint: HTMLElement;
  hintButton: HTMLButtonElement;
};

export function renderLab(elements: LabElements, progress: LabProgress | null) {
  elements.panel.hidden = progress === null;
  if (!progress) return;

  const step = String(progress.completed);
  if (elements.panel.dataset.step !== step) {
    elements.hint.hidden = true;
    elements.hintButton.setAttribute("aria-expanded", "false");
  }
  elements.panel.dataset.step = step;
  elements.progress.textContent = progress.completed + " of " + progress.total + " complete";
  elements.title.textContent = progress.title;
  elements.task.textContent = progress.task;
  elements.hint.textContent = progress.hint;
  elements.hintButton.hidden = !progress.hint;
}