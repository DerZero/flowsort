"""Основная логика: сортировка, поиск дубликатов, режим фокуса."""
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Callable, List, Tuple

from . import config


def _file_hash(path: Path, chunk_size: int = 8192) -> str:
    """Вычисляет SHA-256 хеш файла."""
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            while chunk := f.read(chunk_size):
                h.update(chunk)
        return h.hexdigest()
    except (OSError, PermissionError):
        return ""


def sort_folder(
    folder: str,
    categories: dict,
    dry_run: bool = False,
    progress_callback: Callable[[int, int, str], None] = None,
    log_callback: Callable[[str], None] = None,
) -> Tuple[int, int]:
    """
    Сортирует файлы в указанной папке по категориям.
    Возвращает (перемещено_файлов, всего_файлов).
    """
    folder_path = Path(folder).expanduser()
    if not folder_path.is_dir():
        raise ValueError(f"Папка не найдена: {folder}")

    # Собираем все файлы (без рекурсии в подпапки категорий)
    files = [f for f in folder_path.iterdir() if f.is_file()]
    total = len(files)
    moved = 0

    for i, file in enumerate(files):
        if progress_callback:
            progress_callback(i, total, file.name)

        category = config.get_category_for_ext(file.suffix, categories)
        target_dir = folder_path / category
        target_path = target_dir / file.name

        # Избегаем перезаписи
        if target_path.exists():
            stem = file.stem
            suffix = file.suffix
            counter = 1
            while target_path.exists():
                target_path = target_dir / f"{stem}_{counter}{suffix}"
                counter += 1

        if not dry_run:
            target_dir.mkdir(exist_ok=True)
            try:
                shutil.move(str(file), str(target_path))
                moved += 1
                if log_callback:
                    log_callback(f"✓ {file.name} → {category}/")
            except Exception as e:
                if log_callback:
                    log_callback(f"✗ Ошибка: {file.name}: {e}")
        else:
            moved += 1
            if log_callback:
                log_callback(f"[DRY] {file.name} → {category}/")

    if progress_callback:
        progress_callback(total, total, "Готово")

    return moved, total


def find_duplicates(
    folder: str,
    progress_callback: Callable[[int, int, str], None] = None,
) -> List[List[Path]]:
    """
    Ищет дубликаты файлов по хешу.
    Возвращает список групп дубликатов.
    """
    folder_path = Path(folder).expanduser()
    if not folder_path.is_dir():
        raise ValueError(f"Папка не найдена: {folder}")

    files = [f for f in folder_path.rglob("*") if f.is_file()]
    total = len(files)

    # Сначала группируем по размеру (быстрая предварительная фильтрация)
    size_groups = {}
    for i, file in enumerate(files):
        if progress_callback:
            progress_callback(i, total, file.name)
        try:
            size = file.stat().st_size
            if size > 0:  # пропускаем пустые файлы
                size_groups.setdefault(size, []).append(file)
        except OSError:
            continue

    # Теперь хешируем только файлы с одинаковым размером
    duplicates = []
    candidates = [f for group in size_groups.values() if len(group) > 1 for f in group]
    total_candidates = len(candidates)

    hash_groups = {}
    for i, file in enumerate(candidates):
        if progress_callback:
            progress_callback(i, total_candidates, f"Хеширование: {file.name}")
        h = _file_hash(file)
        if h:
            hash_groups.setdefault(h, []).append(file)

    # Фильтруем группы, оставляя только те, где >1 файла
    duplicates = [group for group in hash_groups.values() if len(group) > 1]

    if progress_callback:
        progress_callback(total_candidates, total_candidates, "Готово")

    return duplicates


def delete_duplicates(groups: List[List[Path]], log_callback: Callable[[str], None] = None) -> int:
    """Удаляет дубликаты, оставляя первый файл в каждой группе."""
    deleted = 0
    for group in groups:
        # Сортируем по времени создания, оставляем самый старый
        group_sorted = sorted(group, key=lambda p: p.stat().st_mtime)
        for dup in group_sorted[1:]:
            try:
                dup.unlink()
                deleted += 1
                if log_callback:
                    log_callback(f"✗ Удалён: {dup}")
            except Exception as e:
                if log_callback:
                    log_callback(f"✗ Ошибка удаления {dup}: {e}")
    return deleted


def toggle_focus_mode(enable: bool, desktop_path: str = None) -> bool:
    """
    Включает/выключает режим фокуса.
    На Linux: скрывает иконки на рабочем столе (через gsettings/pcmanfm).
    На Windows: скрывает иконки через реестр.
    Возвращает True при успехе.
    """
    if desktop_path is None:
        desktop_path = str(Path.home() / "Desktop")

    desktop = Path(desktop_path)
    archive = desktop.parent / ".flowsort_focus_archive"

    if enable:
        # Перемещаем все файлы с рабочего стола в архив
        if not desktop.is_dir():
            return False
        archive.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        session_dir = archive / f"session_{timestamp}"
        session_dir.mkdir(exist_ok=True)

        moved = 0
        for item in desktop.iterdir():
            if item.name.startswith("."):
                continue
            try:
                shutil.move(str(item), str(session_dir / item.name))
                moved += 1
            except Exception:
                pass
        return moved > 0
    else:
        # Возвращаем файлы из последней сессии
        if not archive.is_dir():
            return False
        sessions = sorted([d for d in archive.iterdir() if d.is_dir()], reverse=True)
        if not sessions:
            return False
        last_session = sessions[0]
        restored = 0
        for item in last_session.iterdir():
            try:
                shutil.move(str(item), str(desktop / item.name))
                restored += 1
            except Exception:
                pass
        # Удаляем пустую папку сессии
        try:
            last_session.rmdir()
        except Exception:
            pass
        return restored > 0
