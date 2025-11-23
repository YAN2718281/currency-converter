import tkinter as tk
from tkinter import ttk, messagebox, Toplevel


class HistoryWindow:
    def __init__(self, parent, history_list):
        self.parent = parent
        self.history_list = history_list

        self.window = tk.Toplevel(self.parent)
        self.window.title('История ковертаций')
        self.window.geometry('400x350')
        self.window.resizable(False, False)

        self.create_widgets()

        self.refresh()


    def create_widgets(self):
        # Рамка
        frame = ttk.Frame(self.window)
        frame.pack(fill='both', expand=True, padx=10, pady=5)

        # Скролл
        scrollbar = ttk.Scrollbar(frame, orient='vertical')
        scrollbar.pack(side='right', fill='y')

        # Список конвертаций
        self.listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, font=('TkDefaultFont', 10))
        self.listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.listbox.yview)

        # Кнопка очистки истории
        clear_btn = ttk.Button(self.window, text='Очистить историю',
                               command=self.clear_history)
        clear_btn.pack(padx=10, pady=5)

        self.refresh()


    def refresh(self):          # Обновляет список
        self.listbox.delete(0, tk.END)
        for record in reversed(self.history_list):
            self.listbox.insert(tk.END, record)



    def clear_history(self):            # Очищает историю
        self.history_list.clear()
        self.refresh()


    def on_close(self):         # Закрывает окно
        self.window.destroy()
