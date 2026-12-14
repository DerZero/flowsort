"""Графический интерфейс FlowSort на CustomTkinter."""
import os
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from . import config, core

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")


class FlowSortApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("FlowSort — Цифровая гигиена")
        self.geometry("780x620")
        self.minsize(700, 550)

        self.cfg = config.load_config()
        self._build_ui()

    # ---------- Построение интерфейса ----------
    def _build_ui(self):
        # Заголовок
        self.header = ctk.CTkLabel(
            self, text="🌊 FlowSort", font=ctk.CTkFont(size=24, weight="bold")
        )
        self.header.pack(pady=(15, 5))

        self.subtitle = ctk.CTkLabel(
            self, text="Порядок в файлах за один клик",
            font=ctk.CTkFont(size=13), text_color="gray"
        )
        self.subtitle.pack(pady=(0, 10))

        # Вкладки
        self.tabview = ctk.CTkTabview(self, width=740, height=480)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)

        self.tab_sort = self.tabview.add("Сортировка")
        self.tab_dup = self.tabview.add("Дубликаты")
        self.tab_focus = self.tabview.add("Фокус-режим")
        self.tab_guide = self.tabview.add("Инструкция")

        self._build_sort_tab()
        self._build_dup_tab()
        self._build_focus_tab()
        self._build_guide_tab()

        # Строка состояния
        self.status = ctk.CTkLabel(self, text="Готов к работе", anchor="w")
        self.status.pack(side="bottom", fill="x", padx=20, pady=(0, 10))

    # ---------- Вкладка: Сортировка ----------
    def _build_sort_tab(self):
        frame = self.tab_sort
        frame.pack_propagate(False)

        # Выбор папки
        path_frame = ctk.CTkFrame(frame)
        path_frame.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(path_frame, text="Папка:").pack(side="left", padx=(10, 5))
        self.sort_path_var = tk.StringVar(value=self.cfg.get("last_folder", ""))
        self.sort_path_entry = ctk.CTkEntry(path_frame, textvariable=self.sort_path_var, width=400)
        self.sort_path_entry.pack(side="left", padx=5, fill="x", expand=True)

        ctk.CTkButton(path_frame, text="Обзор", width=80, command=self._browse_sort_folder).pack(side="left", padx=5)

        # Опции
        opt_frame = ctk.CTkFrame(frame)
        opt_frame.pack(fill="x", padx=15, pady=5)

        self.dry_run_var = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(opt_frame, text="Тестовый режим (без перемещения файлов)",
                        variable=self.dry_run_var).pack(side="left", padx=15, pady=10)

        # Кнопка запуска
        self.sort_btn = ctk.CTkButton(frame, text="▶ Начать сортировку", height=40,
                                      font=ctk.CTkFont(size=14, weight="bold"),
                                      command=self._run_sort)
        self.sort_btn.pack(pady=10)

        # Прогресс
        self.sort_progress = ctk.CTkProgressBar(frame)
        self.sort_progress.pack(fill="x", padx=20, pady=5)
        self.sort_progress.set(0)

        # Лог
        self.sort_log = ctk.CTkTextbox(frame, height=200, state="disabled")
        self.sort_log.pack(fill="both", expand=True, padx=15, pady=10)

    # ---------- Вкладка: Дубликаты ----------
    def _build_dup_tab(self):
        frame = self.tab_dup

        path_frame = ctk.CTkFrame(frame)
        path_frame.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(path_frame, text="Папка:").pack(side="left", padx=(10, 5))
        self.dup_path_var = tk.StringVar(value=self.cfg.get("last_folder", ""))
        ctk.CTkEntry(path_frame, textvariable=self.dup_path_var, width=400).pack(side="left", padx=5, fill="x", expand=True)
        ctk.CTkButton(path_frame, text="Обзор", width=80, command=self._browse_dup_folder).pack(side="left", padx=5)

        btn_frame = ctk.CTkFrame(frame)
        btn_frame.pack(fill="x", padx=15, pady=5)

        self.dup_scan_btn = ctk.CTkButton(btn_frame, text="🔍 Найти дубликаты", command=self._run_find_duplicates)
        self.dup_scan_btn.pack(side="left", padx=10, pady=10)

        self.dup_delete_btn = ctk.CTkButton(btn_frame, text="🗑 Удалить дубликаты", fg_color="red",
                                            hover_color="darkred", command=self._run_delete_duplicates, state="disabled")
        self.dup_delete_btn.pack(side="left", padx=10, pady=10)

        self.dup_progress = ctk.CTkProgressBar(frame)
        self.dup_progress.pack(fill="x", padx=20, pady=5)
        self.dup_progress.set(0)

        self.dup_log = ctk.CTkTextbox(frame, height=250, state="disabled")
        self.dup_log.pack(fill="both", expand=True, padx=15, pady=10)

        self._dup_groups = []

    # ---------- Вкладка: Фокус-режим ----------
    def _build_focus_tab(self):
        frame = self.tab_focus

        info = ctk.CTkLabel(
            frame,
            text="🎯 Фокус-режим\n\n"
                 "Временно убирает все файлы с рабочего стола,\n"
                 "чтобы вы могли сосредоточиться на задаче.\n"
                 "Все файлы будут сохранены в архиве и возвращены\n"
                 "при отключении режима.",
            font=ctk.CTkFont(size=13), justify="center"
        )
        info.pack(pady=30)

        path_frame = ctk.CTkFrame(frame)
        path_frame.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(path_frame, text="Путь к рабочему столу:").pack(anchor="w", padx=10, pady=(10, 0))
        default_desktop = str(Path.home() / "Desktop")
        self.focus_path_var = tk.StringVar(value=default_desktop)
        ctk.CTkEntry(path_frame, textvariable=self.focus_path_var).pack(fill="x", padx=10, pady=(5, 10))

        btn_frame = ctk.CTkFrame(frame)
        btn_frame.pack(pady=20)

        self.focus_on_btn = ctk.CTkButton(btn_frame, text="✅ Включить фокус", width=180, height=40,
                                          command=lambda: self._toggle_focus(True))
        self.focus_on_btn.pack(side="left", padx=10)

        self.focus_off_btn = ctk.CTkButton(btn_frame, text="❌ Выключить фокус", width=180, height=40,
                                           fg_color="gray", command=lambda: self._toggle_focus(False))
        self.focus_off_btn.pack(side="left", padx=10)

        self.focus_status = ctk.CTkLabel(frame, text="", text_color="green")
        self.focus_status.pack(pady=10)

    # ---------- Вкладка: Инструкция ----------
    def _build_guide_tab(self):
        frame = self.tab_guide

        ctk.CTkLabel(frame, text="📖 Краткая инструкция",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        guide_text = (
            "1. СОРТИРОВКА\n"
            "   • Выберите папку (обычно «Загрузки»)\n"
            "   • Нажмите «Тестовый режим», чтобы посмотреть, что произойдёт\n"
            "   • Запустите сортировку — файлы разложатся по категориям\n\n"
            "2. ДУБЛИКАТЫ\n"
            "   • Укажите папку для поиска\n"
            "   • Нажмите «Найти дубликаты»\n"
            "   • Проверьте список и удалите ненужные копии\n\n"
            "3. ФОКУС-РЕЖИМ\n"
            "   • Включите перед важной работой\n"
            "   • Рабочий стол очистится, архивная копия сохранится\n"
            "   • Выключите, когда задача выполнена\n\n"
            "4. ПРАВИЛА ЦИФРОВОЙ ГИГИЕНЫ\n"
            "   • Раз в неделю — сортировка «Загрузок»\n"
            "   • Раз в месяц — поиск дубликатов\n"
            "   • Имя файла = дата + проект + версия (2026-12-14_project_v2.pdf)\n"
            "   • Не храните файлы на рабочем столе — это витрина, не склад\n\n"
            "Полная PDF-инструкция находится в папке docs/guide.pdf"
        )

        textbox = ctk.CTkTextbox(frame, height=350, font=ctk.CTkFont(size=13))
        textbox.pack(fill="both", expand=True, padx=20, pady=10)
        textbox.insert("1.0", guide_text)
        textbox.configure(state="disabled")

        ctk.CTkButton(frame, text="📄 Открыть полную PDF-инструкцию",
                      command=self._open_pdf_guide).pack(pady=10)

    # ---------- Действия ----------
    def _browse_sort_folder(self):
        folder = filedialog.askdirectory(initialdir=self.sort_path_var.get())
        if folder:
            self.sort_path_var.set(folder)

    def _browse_dup_folder(self):
        folder = filedialog.askdirectory(initialdir=self.dup_path_var.get())
        if folder:
            self.dup_path_var.set(folder)

    def _log_to(self, textbox: ctk.CTkTextbox, message: str):
        def _append():
            textbox.configure(state="normal")
            textbox.insert("end", message + "\n")
            textbox.see("end")
            textbox.configure(state="disabled")
        self.after(0, _append)

    def _run_sort(self):
        folder = self.sort_path_var.get()
        if not folder or not Path(folder).is_dir():
            messagebox.showerror("Ошибка", "Укажите существующую папку")
            return

        self.cfg["last_folder"] = folder
        config.save_config(self.cfg)

        self.sort_btn.configure(state="disabled", text="Работает...")
        self.sort_log.configure(state="normal")
        self.sort_log.delete("1.0", "end")
        self.sort_log.configure(state="disabled")

        def worker():
            try:
                moved, total = core.sort_folder(
                    folder,
                    self.cfg["categories"],
                    dry_run=self.dry_run_var.get(),
                    progress_callback=lambda i, t, n: self.after(0, lambda: self._update_progress(self.sort_progress, i, t)),
                    log_callback=lambda msg: self._log_to(self.sort_log, msg),
                )
                self.after(0, lambda: self.status.configure(text=f"Готово! Перемещено: {moved}/{total}"))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Ошибка", str(e)))
            finally:
                self.after(0, lambda: self.sort_btn.configure(state="normal", text="▶ Начать сортировку"))

        threading.Thread(target=worker, daemon=True).start()

    def _run_find_duplicates(self):
        folder = self.dup_path_var.get()
        if not folder or not Path(folder).is_dir():
            messagebox.showerror("Ошибка", "Укажите существующую папку")
            return

        self.dup_scan_btn.configure(state="disabled")
        self.dup_log.configure(state="normal")
        self.dup_log.delete("1.0", "end")
        self.dup_log.configure(state="disabled")

        def worker():
            try:
                groups = core.find_duplicates(
                    folder,
                    progress_callback=lambda i, t, n: self.after(0, lambda: self._update_progress(self.dup_progress, i, t)),
                )
                self._dup_groups = groups
                self.after(0, lambda: self._show_duplicates(groups))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Ошибка", str(e)))
            finally:
                self.after(0, lambda: self.dup_scan_btn.configure(state="normal"))

        threading.Thread(target=worker, daemon=True).start()

    def _show_duplicates(self, groups):
        self.dup_log.configure(state="normal")
        if not groups:
            self.dup_log.insert("end", "✅ Дубликаты не найдены!\n")
            self.dup_delete_btn.configure(state="disabled")
        else:
            total_dups = sum(len(g) - 1 for g in groups)
            self.dup_log.insert("end", f"⚠ Найдено групп дубликатов: {len(groups)}\n")
            self.dup_log.insert("end", f"⚠ К удалению: {total_dups} файлов\n\n")
            for i, group in enumerate(groups, 1):
                self.dup_log.insert("end", f"Группа {i} ({group[0].stat().st_size / 1024:.1f} KB):\n")
                self.dup_log.insert("end", f"  ✓ Оставить: {group[0]}\n")
                for dup in group[1:]:
                    self.dup_log.insert("end", f"  ✗ Удалить: {dup}\n")
                self.dup_log.insert("end", "\n")
            self.dup_delete_btn.configure(state="normal")
        self.dup_log.configure(state="disabled")

    def _run_delete_duplicates(self):
        if not self._dup_groups:
            return
        if not messagebox.askyesno("Подтверждение",
                                   f"Удалить {sum(len(g) - 1 for g in self._dup_groups)} файлов?\n"
                                   "Это действие необратимо!"):
            return

        self.dup_delete_btn.configure(state="disabled")

        def worker():
            deleted = core.delete_duplicates(
                self._dup_groups,
                log_callback=lambda msg: self._log_to(self.dup_log, msg),
            )
            self.after(0, lambda: self.status.configure(text=f"Удалено: {deleted} файлов"))
            self.after(0, lambda: messagebox.showinfo("Готово", f"Удалено: {deleted} файлов"))
            self._dup_groups = []
            self.after(0, lambda: self.dup_delete_btn.configure(state="disabled"))

        threading.Thread(target=worker, daemon=True).start()

    def _toggle_focus(self, enable):
        desktop = self.focus_path_var.get()
        try:
            success = core.toggle_focus_mode(enable, desktop)
            if success:
                self.focus_status.configure(
                    text="✅ Фокус-режим включён" if enable else "✅ Рабочий стол восстановлен",
                    text_color="green"
                )
            else:
                self.focus_status.configure(text="⚠ Нет файлов для обработки", text_color="orange")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _open_pdf_guide(self):
        # Ищем PDF в нескольких местах
        possible_paths = [
            Path(__file__).parent.parent / "docs" / "guide.pdf",
            Path(__file__).parent.parent / "guide.pdf",
            Path.home() / ".local" / "share" / "flowsort" / "guide.pdf",
        ]
        pdf_path = None
        for p in possible_paths:
            if p.exists():
                pdf_path = p
                break

        if pdf_path is None:
            messagebox.showinfo("PDF не найден",
                                "Полная PDF-инструкция не найдена.\n"
                                "Запустите build/build_pdf.py для её генерации.")
            return

        # Открываем PDF системным просмотрщиком
        import subprocess
        import sys
        if sys.platform == "win32":
            os.startfile(str(pdf_path))
        elif sys.platform == "darwin":
            subprocess.run(["open", str(pdf_path)])
        else:
            subprocess.run(["xdg-open", str(pdf_path)])

    def _update_progress(self, progress_bar, current, total):
        if total > 0:
            progress_bar.set(current / total)
