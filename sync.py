"""One-way sync: push Obsidian vault to Yandex Disk."""

import os
import sys
from dotenv import load_dotenv
import yandex_disk

load_dotenv()


def main() -> None:
    vault_path = os.getenv("OBSIDIAN_VAULT_PATH", "")
    remote_folder = os.getenv("YANDEX_DISK_FOLDER", "/Obsidian")

    if not vault_path:
        print("Укажите OBSIDIAN_VAULT_PATH в файле .env", file=sys.stderr)
        sys.exit(1)

    print(f"Загружаю заметки из '{vault_path}' на Yandex Disk ({remote_folder})...")
    uploaded = yandex_disk.push_all(vault_path, remote_folder)
    print(f"Загружено: {len(uploaded)} файлов")
    for f in uploaded:
        print(f"  + {f}")


if __name__ == "__main__":
    main()
