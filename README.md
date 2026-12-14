# 🌊 FlowSort

**Цифровая гигиена за 15 минут в неделю.**

FlowSort — легковесный кроссплатформенный инструмент для наведения порядка в файлах. Никакой телеметрии, никаких облаков — только локальная обработка.

## ✨ Возможности

- **📁 Умная сортировка** — раскладывает файлы по категориям (изображения, документы, архивы и т.д.)
- **🔍 Поиск дубликатов** — находит одинаковые файлы по SHA-256 хешу
- **🎯 Фокус-режим** — временно очищает рабочий стол для концентрации
- **📖 Встроенная инструкция** — PDF-гайд по цифровой гигиене

## 🚀 Установка

### Arch Linux (из AUR)
```bash
yay -S flowsort
```

### Debian / Ubuntu (AppImage)
```bash
wget https://github.com/DerZero/flowsort/releases/latest/download/FlowSort-x86_64.AppImage
chmod +x FlowSort-x86_64.AppImage
./FlowSort-x86_64.AppImage
```

### Windows
Скачайте `FlowSort.exe` из раздела [Releases](https://github.com/DerZero/flowsort/Realeses).
Скачать версию для Windows без всего репозитория можно https://github.com/DerZero/flowsort/blob/main/Realeses/Windows/FlowSort.exe
### Из исходников
```bash
git clone https://github.com/DerZero/flowsort.git
cd flowsort
pip install -r requirements.txt
python -m src.main
```

## 🛠️ Сборка из исходников

### Для Windows (из-под Arch Linux через cross-compile)
```bash
# Требуется Wine + Windows Python (см. документацию PyInstaller)
python build/build_windows.py
```

### Для Linux (AppImage)
```bash
python build/build_appimage.py
```

### Для Arch Linux (локальный пакет)
```bash
cd build
makepkg -si
```

## 📄 Лицензия

MIT © 2026 DerZero
