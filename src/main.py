"""Точка входа FlowSort."""
import sys
from pathlib import Path

# Добавляем путь для корректного импорта при запуске из PyInstaller
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys._MEIPASS)
else:
    BASE_DIR = Path(__file__).parent.parent

sys.path.insert(0, str(BASE_DIR))

from src.gui import FlowSortApp


def main():
    app = FlowSortApp()
    app.mainloop()


if __name__ == "__main__":
    main()
