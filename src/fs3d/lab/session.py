from ..commands import CommandResult, CommandSession, build_command_registry
from ..models.ubuntu import create_ubuntu
from .steps import STEPS


def new_session() -> CommandSession:
    return CommandSession(create_ubuntu(), build_command_registry())


class GuidedLab:
    def __init__(self) -> None:
        self.session = new_session()
        self.completed = 0

    def execute(self, line: str) -> CommandResult:
        result = self.session.execute(line)
        if not result.error and self.completed < len(STEPS):
            step = STEPS[self.completed]
            if step.passes(result):
                self.completed += 1
        return result

    def retry_step(self) -> CommandResult:
        restored = new_session()
        for step in STEPS[:self.completed]:
            result = restored.execute(step.example_command)
            if result.error or not step.passes(result):
                raise RuntimeError(f"Invalid lab example for {step.title}")

        result = restored.execute("")
        self.session = restored
        return result

    def progress(self) -> dict[str, str | int]:
        if self.completed == len(STEPS):
            return {
                "completed": self.completed, "total": len(STEPS),
                "title": "Lab complete",
                "task": "You practiced creating, moving, and removing a file.",
                "hint": "",
            }

        step = STEPS[self.completed]
        return {
            "completed": self.completed, "total": len(STEPS),
            "title": step.title, "task": step.task, "hint": step.hint,
        }