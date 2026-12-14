"""Сборка AppImage для Debian и других Linux-дистрибутивов."""
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path


def build():
    project_root = Path(__file__).parent.parent
    build_dir = project_root / "build" / "AppDir"
    dist_dir = project_root / "dist" / "linux"
    dist_dir.mkdir(parents=True, exist_ok=True)

    # Чистим старую сборку
    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True)

    # Структура AppDir
    (build_dir / "usr" / "bin").mkdir(parents=True)
    (build_dir / "usr" / "share" / "applications").mkdir(parents=True)
    (build_dir / "usr" / "share" / "flowsort").mkdir(parents=True)
    (build_dir / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps").mkdir(parents=True)

    # Устанавливаем Python-зависимости локально
    print("Установка зависимостей...")
    subprocess.run([
        sys.executable, "-m", "pip", "install",
        "--target", str(build_dir / "usr" / "share" / "flowsort" / "lib"),
        "-r", str(project_root / "requirements.txt"),
    ], check=True)

    # Копируем исходники
    shutil.copytree(project_root / "src", build_dir / "usr" / "share" / "flowsort" / "src")
    pdf_guide = project_root / "docs" / "guide.pdf"
    if pdf_guide.exists():
        shutil.copy(pdf_guide, build_dir / "usr" / "share" / "flowsort" / "guide.pdf")

    # Создаём launcher-скрипт
    launcher = build_dir / "usr" / "bin" / "flowsort"
    launcher.write_text(
        "#!/bin/bash\n"
        'HERE="$(dirname "$(readlink -f "${0}")")"\n'
        'export PYTHONPATH="${HERE}/../share/flowsort/lib:${PYTHONPATH}"\n'
        'exec python3 "${HERE}/../share/flowsort/src/main.py" "$@"\n'
    )
    launcher.chmod(launcher.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)

    # Desktop-файл
    desktop_src = project_root / "build" / "flowsort.desktop"
    desktop_dst = build_dir / "usr" / "share" / "applications" / "flowsort.desktop"
    shutil.copy(desktop_src, desktop_dst)
    # Также в корень AppDir (требование appimagetool)
    shutil.copy(desktop_src, build_dir / "flowsort.desktop")

    # Иконка
    icon_src = project_root / "assets" / "icon.png"
    if icon_src.exists():
        shutil.copy(icon_src, build_dir / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps" / "flowsort.png")
        shutil.copy(icon_src, build_dir / "flowsort.png")

    # Скачиваем appimagetool, если нужно
    appimagetool = build_dir.parent / "appimagetool"
    if not appimagetool.exists():
        print("Скачивание appimagetool...")
        import urllib.request
        url = "https://github.com/AppImage/AppImageKit/releases/download/13/appimagetool-x86_64.AppImage"
        urllib.request.urlretrieve(url, str(appimagetool))
        appimagetool.chmod(appimagetool.stat().st_mode | stat.S_IEXEC)

    # Собираем AppImage
    output = dist_dir / "FlowSort-x86_64.AppImage"
    env = os.environ.copy()
    env["ARCH"] = "x86_64"
    subprocess.run([
        str(appimagetool), "--appimage-extract-and-run",
        str(build_dir), str(output),
    ], env=env, check=True)

    print(f"✓ AppImage создан: {output}")


if __name__ == "__main__":
    build()
