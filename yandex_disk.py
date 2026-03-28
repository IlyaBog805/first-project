"""Yandex Disk WebDAV client for reading/writing notes."""

import os
from pathlib import Path
from webdav3.client import Client


def get_client() -> Client:
    login = os.environ["YANDEX_LOGIN"]
    password = os.environ["YANDEX_APP_PASSWORD"]
    options = {
        "webdav_hostname": "https://webdav.yandex.ru",
        "webdav_login": login,
        "webdav_password": password,
    }
    return Client(options)


def list_notes(remote_folder: str) -> list[str]:
    """Return list of .md file paths on Yandex Disk."""
    client = get_client()
    try:
        items = client.list(remote_folder)
    except Exception as e:
        raise RuntimeError(f"Cannot list Yandex Disk folder '{remote_folder}': {e}")
    return [
        f"{remote_folder.rstrip('/')}/{item}"
        for item in items
        if item.endswith(".md")
    ]


def download_note(remote_path: str, local_path: str) -> None:
    """Download a single note from Yandex Disk to a local path."""
    client = get_client()
    Path(local_path).parent.mkdir(parents=True, exist_ok=True)
    client.download_sync(remote_path=remote_path, local_path=local_path)


def upload_note(local_path: str, remote_path: str) -> None:
    """Upload a local note to Yandex Disk."""
    client = get_client()
    remote_dir = str(Path(remote_path).parent)
    if remote_dir and remote_dir != "/":
        client.mkdir(remote_dir)
    client.upload_sync(remote_path=remote_path, local_path=local_path)


def pull_all(remote_folder: str, local_folder: str) -> list[str]:
    """Download all .md notes from Yandex Disk into a local folder."""
    paths = list_notes(remote_folder)
    downloaded = []
    for remote_path in paths:
        filename = Path(remote_path).name
        local_path = str(Path(local_folder) / filename)
        download_note(remote_path, local_path)
        downloaded.append(local_path)
    return downloaded


def push_all(local_folder: str, remote_folder: str) -> list[str]:
    """Upload all .md notes from a local folder to Yandex Disk."""
    local_folder_path = Path(local_folder)
    uploaded = []
    for md_file in local_folder_path.glob("**/*.md"):
        relative = md_file.relative_to(local_folder_path)
        remote_path = f"{remote_folder.rstrip('/')}/{relative}"
        upload_note(str(md_file), remote_path)
        uploaded.append(str(relative))
    return uploaded
