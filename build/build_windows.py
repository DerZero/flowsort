"""Сборка FlowSort в .exe для Windows через PyInstaller."""
import subprocess
import sys
from pathlib import Path


def build():
    project_root = Path(__file__).parent.parent
    src_dir = project_root / "src"
    assets_dir = project_root / "assets"
    docs_dir = project_root / "docs"
    dist_dir = project_root / "dist" / "windows"
    dist_dir.mkdir(parents=True, exist_ok=True)

    # Проверяем наличие иконки
    icon_path = assets_dir / "icon.ico"
    icon_arg = ["--icon", str(icon_path)] if icon_path.exists() else []

    # Собираем данные для включения (PDF-инструкция)
    add_data = []
    pdf_guide = docs_dir / "guide.pdf"
    if pdf_guide.exists():
        add_data.extend(["--add-data", f"{pdf_guide}{';' if sys.platform == 'win32' else ':'}docs"])

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "FlowSort",
        "--onefile",
        "--windowed",
        "--noconfirm",
        "--clean",
        "--paths", str(src_dir.parent),
        *icon_arg,
        *add_data,
        str(src_dir / "main.py"),
    ]

    print("Запуск PyInstaller...")
    print(" ".join(cmd))
    result = subprocess.run(cmd, cwd=str(project_root))

    if result.returncode == 0:
        print(f"✓ Готово! Файл: {dist_dir / 'FlowSort.exe'}")
    else:
        print("✗ Ошибка сборки")
        sys.exit(1)


if __name__ == "__main__":
    build()
