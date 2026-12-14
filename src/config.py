"""Конфигурация и маппинг расширений файлов."""
import json
from pathlib import Path

# Категории и их расширения
DEFAULT_CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx", ".ppt", ".pptx", ".md"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Installers": {".exe", ".msi", ".dmg", ".deb", ".rpm", ".pkg", ".AppImage"},
    "Audio": {".mp3", ".wav", ".flac", ".ogg", ".aac", ".m4a"},
    "Video": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"},
    "Code": {".py", ".js", ".html", ".css", ".c", ".cpp", ".h", ".java", ".go", ".rs", ".sh", ".bat"},
    "Misc": set()  # Всё остальное
}

CONFIG_DIR = Path.home() / ".config" / "flowsort"
CONFIG_FILE = CONFIG_DIR / "config.json"


def load_config() -> dict:
    """Загружает конфигурацию или создаёт дефолтную."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Преобразуем списки обратно в множества
                for cat in data.get("categories", {}):
                    data["categories"][cat] = set(data["categories"][cat])
                return data
        except Exception:
            pass

    # Дефолтная конфигурация
    default = {
        "categories": {k: list(v) for k, v in DEFAULT_CATEGORIES.items()},
        "last_folder": str(Path.home() / "Downloads"),
        "theme": "system"
    }
    save_config(default)
    return default


def save_config(config: dict):
    """Сохраняет конфигурацию в файл."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    # Преобразуем множества в списки для JSON
    serializable = {
        "categories": {k: list(v) for k, v in config.get("categories", {}).items()},
        "last_folder": config.get("last_folder", ""),
        "theme": config.get("theme", "system")
    }
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2, ensure_ascii=False)


def get_category_for_ext(ext: str, categories: dict) -> str:
    """Определяет категорию для расширения файла."""
    ext = ext.lower()
    for category, extensions in categories.items():
        if ext in extensions:
            return category
    return "Misc"
