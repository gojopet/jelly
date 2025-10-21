#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Простая программа без PyQt: вопрос и две кнопки.
- "Да" — закрывает приложение.
- "Нет" — убегает от курсора, когда тот приближается.

Запуск:
    python3 123321.py
Зависимости: только стандартная библиотека Python (Tkinter).
"""

import tkinter as tk
import tkinter.font as tkfont
import random
import math

WINDOW_W = 640
WINDOW_H = 360
ESCAPE_DISTANCE = 140   # расстояние, при котором кнопка "Нет" убегает
STEP_DISTANCE = 160     # насколько смещается за один "рывок"
MARGIN = 8              # отступ от краёв окна


class RunawayApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Важный вопрос")
        root.geometry(f"{WINDOW_W}x{WINDOW_H}")
        root.resizable(False, False)

        # фон и шрифт
        root.configure(bg="#f7e8ff")  # мягкий фон
        self.font_label = tkfont.Font(family="Segoe UI", size=20, weight="bold")
        self.font_btn = tkfont.Font(family="Segoe UI", size=12)

        # Вопрос
        self.label = tk.Label(
            root,
            text="Хотите закрыть это приложение?",
            font=self.font_label,
            bg="#f7e8ff",
            fg="#2b2b2b",
            wraplength=560,
            justify="center",
        )
        self.label.place(relx=0.5, rely=0.25, anchor="center")

        # Кнопки: используем .place для свободного позиционирования
        self.yes_btn = tk.Button(
            root, text="Да", font=self.font_btn, bg="#4CAF50", fg="white",
            activebackground="#46a049", relief="raised", bd=0, padx=12, pady=8,
            command=root.quit
        )
        self.no_btn = tk.Button(
            root, text="Нет", font=self.font_btn, bg="#ffffff", fg="#222222",
            activebackground="#f0f0f0", relief="groove", bd=1, padx=12, pady=8
        )

        # Изначальное расположение — центр внизу
        self.root.update_idletasks()
        spacing = 24
        yes_w = self.yes_btn.winfo_reqwidth()
        no_w = self.no_btn.winfo_reqwidth()
        pair_width = yes_w + spacing + no_w
        start_x = (WINDOW_W - pair_width) // 2
        y = WINDOW_H - 72
        self.yes_btn.place(x=start_x, y=y)
        self.no_btn.place(x=start_x + yes_w + spacing, y=y)

        # Применим после небольшую задержку, чтобы winfo точно отработал
        self.root.after(50, self._ensure_positions_ready)

        # Обработчик движения мыши по окну
        root.bind("<Motion>", self.on_mouse_move)
        # Также следим за изменениями размера кнопок (если потребуется)
        self.target_pos = None
        self.animating = False

    def _ensure_positions_ready(self):
        # Обновляем геометрии виджетов
        self.root.update_idletasks()
        pass

    def on_mouse_move(self, event):
        cx, cy = event.x, event.y

        bx = self.no_btn.winfo_x()
        by = self.no_btn.winfo_y()
        bw = self.no_btn.winfo_width()
        bh = self.no_btn.winfo_height()
        center_x = bx + bw / 2
        center_y = by + bh / 2

        dx = center_x - cx
        dy = center_y - cy
        dist = math.hypot(dx, dy)

        if dist < ESCAPE_DISTANCE:
            if dist == 0:
                angle = random.random() * 2 * math.pi
                ux, uy = math.cos(angle), math.sin(angle)
            else:
                ux, uy = dx / dist, dy / dist

            cur_x = bx
            cur_y = by
            new_x = int(cur_x + ux * STEP_DISTANCE)
            new_y = int(cur_y + uy * STEP_DISTANCE)

            new_x = max(MARGIN, min(new_x, WINDOW_W - bw - MARGIN))
            new_y = max(MARGIN, min(new_y, WINDOW_H - bh - MARGIN))

            yes_x = self.yes_btn.winfo_x()
            yes_y = self.yes_btn.winfo_y()
            yes_w = self.yes_btn.winfo_width()
            yes_h = self.yes_btn.winfo_height()

            if self._rects_intersect(new_x, new_y, bw, bh, yes_x, yes_y, yes_w, yes_h):
                if abs(ux) > abs(uy):
                    alt_y = cur_y + int((uy or 1) * STEP_DISTANCE)
                    alt_y = max(MARGIN, min(alt_y, WINDOW_H - bh - MARGIN))
                    if not self._rects_intersect(cur_x, alt_y, bw, bh, yes_x, yes_y, yes_w, yes_h):
                        new_x = cur_x
                        new_y = alt_y
                    else:
                        new_x, new_y = self._random_spot_away_from_cursor(cx, cy, bw, bh)
                else:
                    alt_x = cur_x + int((ux or 1) * STEP_DISTANCE)
                    alt_x = max(MARGIN, min(alt_x, WINDOW_W - bw - MARGIN))
                    if not self._rects_intersect(alt_x, cur_y, bw, bh, yes_x, yes_y, yes_w, yes_h):
                        new_x = alt_x
                        new_y = cur_y
                    else:
                        new_x, new_y = self._random_spot_away_from_cursor(cx, cy, bw, bh)

            if new_x == cur_x and new_y == cur_y:
                new_x, new_y = self._random_spot_away_from_cursor(cx, cy, bw, bh)

            self._animate_move(cur_x, cur_y, new_x, new_y, steps=8)

    def _random_spot_away_from_cursor(self, cx, cy, bw, bh):
        for _ in range(20):
            rx = random.randint(MARGIN, WINDOW_W - bw - MARGIN)
            ry = random.randint(MARGIN, WINDOW_H - bh - MARGIN)
            center_rx = rx + bw / 2
            center_ry = ry + bh / 2
            if math.hypot(center_rx - cx, center_ry - cy) > ESCAPE_DISTANCE * 0.9:
                yes_x = self.yes_btn.winfo_x()
                yes_y = self.yes_btn.winfo_y()
                yes_w = self.yes_btn.winfo_width()
                yes_h = self.yes_btn.winfo_height()
                if not self._rects_intersect(rx, ry, bw, bh, yes_x, yes_y, yes_w, yes_h):
                    return rx, ry
        return MARGIN, MARGIN

    def _rects_intersect(self, x1, y1, w1, h1, x2, y2, w2, h2):
        return not (x1 + w1 < x2 or x1 > x2 + w2 or y1 + h1 < y2 or y1 > y2 + h2)

    def _animate_move(self, x0, y0, x1, y1, steps=6):
        if self.animating:
            self.target_pos = (x1, y1)
            return

        self.animating = True
        dx = (x1 - x0) / steps
        dy = (y1 - y0) / steps
        step = 0

        def step_move():
            nonlocal step, x0, y0
            if self.target_pos is not None:
                tx, ty = self.target_pos
                self.target_pos = None
                self._animate_move(self.no_btn.winfo_x(), self.no_btn.winfo_y(), tx, ty, steps=6)
                self.animating = False
                return

            if step < steps:
                nx = int(x0 + dx * (step + 1))
                ny = int(y0 + dy * (step + 1))
                self.no_btn.place(x=nx, y=ny)
                step += 1
                self.root.after(20, step_move)
            else:
                self.no_btn.place(x=x1, y=y1)
                self.animating = False

        step_move()

def main():
    root = tk.Tk()
    app = RunawayApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()