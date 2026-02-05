import sys
from dataclasses import dataclass

import yaml
from crewai import Agent, Task, Crew, LLM
from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QLineEdit,
    QPushButton,
)


@dataclass
class AppConfig:
    ollama_base_url: str
    model: str


def load_config(path: str) -> AppConfig:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return AppConfig(
        ollama_base_url=str(data.get("ollama_base_url", "http://localhost:11434")),
        model=str(data.get("model", "ollama/llama3.1")),
    )


class ChatWorker(QThread):
    finished = Signal(str)
    failed = Signal(str)

    def __init__(self, config: AppConfig, user_message: str):
        super().__init__()
        self._config = config
        self._user_message = user_message

    def run(self) -> None:
        try:
            llm = LLM(
                model=self._config.model,
                base_url=self._config.ollama_base_url,
            )
            agent = Agent(
                role="Helpful assistant",
                goal="Answer the user clearly and briefly.",
                backstory="A friendly assistant for beginners.",
                llm=llm,
                verbose=False,
            )
            task = Task(
                description="Answer the user message: {user_input}",
                expected_output="A short helpful reply.",
                agent=agent,
            )
            crew = Crew(agents=[agent], tasks=[task], verbose=False)
            result = crew.kickoff(inputs={"user_input": self._user_message})
            self.finished.emit(str(result).strip())
        except Exception as exc:  # pragma: no cover - UI display
            self.failed.emit(str(exc))


class ChatWindow(QWidget):
    def __init__(self, config: AppConfig):
        super().__init__()
        self._config = config
        self._worker = None

        self.setWindowTitle("Simple CrewAI + Ollama Chat")
        self.resize(720, 520)

        self.history = QTextEdit()
        self.history.setReadOnly(True)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Type your message...")

        self.send_btn = QPushButton("Send")
        self.send_btn.clicked.connect(self._on_send)

        input_row = QHBoxLayout()
        input_row.addWidget(self.input)
        input_row.addWidget(self.send_btn)

        layout = QVBoxLayout()
        layout.addWidget(self.history)
        layout.addLayout(input_row)
        self.setLayout(layout)

    def _append(self, who: str, message: str) -> None:
        self.history.append(f"<b>{who}:</b> {message}")

    def _on_send(self) -> None:
        message = self.input.text().strip()
        if not message:
            return
        self.input.clear()
        self._append("You", message)
        self._set_busy(True)

        self._worker = ChatWorker(self._config, message)
        self._worker.finished.connect(self._on_reply)
        self._worker.failed.connect(self._on_error)
        self._worker.start()

    def _on_reply(self, reply: str) -> None:
        self._append("Bot", reply)
        self._set_busy(False)

    def _on_error(self, error: str) -> None:
        self._append("Error", error)
        self._set_busy(False)

    def _set_busy(self, busy: bool) -> None:
        self.send_btn.setEnabled(not busy)
        self.input.setEnabled(not busy)


def main() -> int:
    config = load_config("config.yaml")
    app = QApplication(sys.argv)
    window = ChatWindow(config)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())