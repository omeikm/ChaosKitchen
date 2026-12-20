from pathlib import Path
from threading import Lock
from typing import Literal


GAILogTarget = Literal["顧客需求", "顧客回饋", "評分理由", "料理方法"]


class GAILog:
    TARGETS = frozenset(
        {"顧客需求", "顧客回饋", "評分理由", "料理方法"}
    )

    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)
        self._lock = Lock()

    def record(self, target: GAILogTarget, text: str) -> str:
        return self.record_many([(target, text)])[0]

    def record_many(
        self,
        entries: list[tuple[GAILogTarget, str]],
    ) -> list[str]:
        lines = []
        visible_texts = []
        for target, text in entries:
            if target not in self.TARGETS:
                raise ValueError(f"Unsupported GAI log target: {target}")

            visible_text = " ".join(text.split())
            if not visible_text:
                raise ValueError("GAI log text cannot be empty")
            visible_texts.append(visible_text)
            lines.append(f"[{target}] {visible_text}\n")

        if not lines:
            return []

        with self._lock:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            with self.file_path.open(
                "a",
                encoding="utf-8",
                newline="\n",
            ) as log_file:
                log_file.writelines(lines)

        return visible_texts
