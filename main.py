"""Entry point: sync notes and chat with Claude."""

import os
import sys
import tempfile
from dotenv import load_dotenv

import yandex_disk
import claude_chat

load_dotenv()


def main() -> None:
    vault_path = os.getenv("OBSIDIAN_VAULT_PATH", "")
    remote_folder = os.getenv("YANDEX_DISK_FOLDER", "/Obsidian")
    use_yandex = os.getenv("YANDEX_LOGIN") and os.getenv("YANDEX_APP_PASSWORD")

    yandex_notes: list[str] = []

    if use_yandex:
        print(f"Загружаю заметки с Yandex Disk ({remote_folder})...")
        try:
            with tempfile.TemporaryDirectory() as tmp:
                yandex_notes = yandex_disk.pull_all(remote_folder, tmp)
                print(f"  Скачано: {len(yandex_notes)} заметок")
                # Start chat with the temp notes loaded into memory before cleanup
                claude_chat.chat(vault_path=vault_path, yandex_notes=yandex_notes)
                return
        except Exception as e:
            print(f"Ошибка Yandex Disk: {e}", file=sys.stderr)
            print("Продолжаю без Yandex Disk...\n")

    claude_chat.chat(vault_path=vault_path)


if __name__ == "__main__":
    main()
