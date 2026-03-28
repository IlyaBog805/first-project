"""Chat with Claude about your Obsidian notes."""

import os
from pathlib import Path
import anthropic


def load_notes(vault_path: str) -> dict[str, str]:
    """Load all markdown notes from the Obsidian vault."""
    vault = Path(vault_path)
    notes = {}
    for md_file in vault.glob("**/*.md"):
        relative = str(md_file.relative_to(vault))
        notes[relative] = md_file.read_text(encoding="utf-8")
    return notes


def build_context(notes: dict[str, str], max_chars: int = 50_000) -> str:
    """Build a context string from notes, respecting a character limit."""
    parts = []
    total = 0
    for name, content in notes.items():
        block = f"=== {name} ===\n{content}\n"
        if total + len(block) > max_chars:
            break
        parts.append(block)
        total += len(block)
    return "\n".join(parts)


def chat(vault_path: str | None = None, yandex_notes: list[str] | None = None) -> None:
    """Interactive chat session with Claude about your notes."""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    # Build note context
    notes: dict[str, str] = {}
    if vault_path and Path(vault_path).exists():
        notes.update(load_notes(vault_path))

    # Load any notes downloaded from Yandex Disk
    if yandex_notes:
        for path in yandex_notes:
            p = Path(path)
            if p.exists():
                notes[p.name] = p.read_text(encoding="utf-8")

    context = build_context(notes)
    system_prompt = (
        "You are a helpful assistant. The user's notes are provided below. "
        "Answer questions about them or help the user work with their knowledge base.\n\n"
        f"NOTES:\n{context}"
        if context
        else "You are a helpful assistant."
    )

    print("Claude готов к работе. Введите ваш вопрос (quit для выхода).\n")
    history: list[dict] = []

    while True:
        user_input = input("Вы: ").strip()
        if user_input.lower() in ("quit", "exit", "выход"):
            break
        if not user_input:
            continue

        history.append({"role": "user", "content": user_input})
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            system=system_prompt,
            messages=history,
        )
        reply = response.content[0].text
        history.append({"role": "assistant", "content": reply})
        print(f"\nClaude: {reply}\n")
