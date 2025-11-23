import tkinter as tk
from tkinter import ttk, messagebox
import requests
from curr import CURR
from history import HistoryWindow


class CurrencyConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Конвертер валют')
        self.root.geometry('500x400')
        self.root.resizable(False, False)

        self.rates = {}

        self.update_status = tk.StringVar()
        self.update_status.set("Курсы актуальны")

        self.create_widgets()

        self.update_currency_rates()
        self.update_rates_display()

        self.history = []
        self.history_window = None


    def create_widgets(self):
        # Рамка
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill='both', expand=True, pady=3)

        # Поле ввода суммы
        ttk.Label(main_frame, text='Сумма:').grid(row=2, column=0, padx=5, pady=5)
        self.amount_entry = ttk.Entry(main_frame, width=23)
        self.amount_entry.grid(row=2, column=1, padx=5, pady=5)

        # Кнопки предложения суммы
        sum_button_100 = ttk.Button(main_frame, width=5, text='+100',
                                    command=lambda: self.plus_sum(100))
        sum_button_100.grid(row=2, column=2, padx=1, pady=1)
        sum_button_500 = ttk.Button(main_frame, width=5, text='+500',
                                    command=lambda: self.plus_sum(500))
        sum_button_500.grid(row=2, column=3, padx=1, pady=1)
        sum_button_1000 = ttk.Button(main_frame, width=6, text='+1000',
                                    command=lambda: self.plus_sum(1000))
        sum_button_1000.grid(row=2, column=4, padx=1, pady=1)

        # Выбор исходной валюты
        ttk.Label(main_frame, text='Из:').grid(row=0, column=0, padx=5, pady=5)
        self.from_currency = tk.StringVar()
        from_menu = ttk.Combobox(main_frame, textvariable=self.from_currency,
                                 values=CURR)
        from_menu.grid(row=0, column=1, padx=5, pady=5)
        from_menu.current(0)  # RUB по умолчанию

        # Выбор целевой валюты
        ttk.Label(main_frame, text='В:').grid(row=1, column=0, padx=5, pady=5)
        self.to_currency = tk.StringVar()
        to_menu = ttk.Combobox(main_frame, textvariable=self.to_currency,
                               values=CURR)
        to_menu.grid(row=1, column=1, padx=5, pady=5)
        to_menu.current(1)  # USD по умолчанию

        # Кнопка замены валюты
        swap_button = ttk.Button(main_frame, width=3, text='⇄',
                                 command=self.swap_curr)
        swap_button.grid(row=0, column=2, padx=2, pady=2)

        # Кнопка конвертации
        convert_button = ttk.Button(main_frame, width=23, text='Конвертировать',
                                    command=self.convert_currency)
        convert_button.grid(row=4, column=1, pady=10)

        # Кнопка обновления курсов
        update_button = ttk.Button(main_frame, width=23, text='Обновить курсы',
                                   command=self.update_currency_rates)
        update_button.grid(row=7, column=1, padx=5, pady=5)

        # Кнопка открытия истории
        history_button = ttk.Button(main_frame, text='История',
                                    command=self.show_history)
        history_button.grid(row=7, column=0, padx=5, pady=5)

        # Поле вывода результата
        ttk.Label(main_frame, text='Результат:').grid(row=6, column=0, padx=5, pady=5)
        self.result_label = ttk.Label(main_frame, text='')
        self.result_label.grid(row=6, column=1, padx=5, pady=5)

        # Курсы валют
        rates_frame = ttk.LabelFrame(self.root, text='Курсы валют:', padding=8)
        rates_frame.pack(fill='x', padx=20, pady=5)

        self.rates_text = tk.Text(rates_frame, height=13, width=50, wrap='none')
        self.rates_text.pack(side='left', fill='both', expand=True)

        scrollbar = ttk.Scrollbar(rates_frame, orient='vertical', command=self.rates_text.yview)
        scrollbar.pack(side='right', fill='y')
        self.rates_text.config(yscrollcommand=scrollbar.set)
        self.rates_text.config(state='disabled')

        

    def update_currency_rates(self):
        try:
            response = requests.get('https://api.exchangerate-api.com/v4/latest/RUB')
            data = response.json()

            if 'rates' in data:
                self.rates = data['rates']
                self.update_status.set('Курсы обновлены')
                self.update_rates_display()
            else:
                 raise Exception('Не удалось получить курсы валют')

        except requests.exceptions.RequestException as e:
            self.update_status.set('Ошибка сети')
            messagebox.showerror('Ошибка', 'Не удалось подключиться к серверу')
        except Exception as e:
            self.update_status.set('Произошла ошибка')
            messagebox.showerror('Ошибка','Произошла ошибка при обновлении курсов')


    def update_rates_display(self):
        self.rates_text.config(state='normal')
        self.rates_text.delete('1.0', tk.END)

        sorted_rates = sorted(self.rates.items())
        for currency, rate in sorted_rates:
            self.rates_text.insert(tk.END, f'{currency}: {rate:.4f}\n')

        self.rates_text.config(state='disabled')


    def convert_currency(self):
        try:
            amount = float(self.amount_entry.get())
            from_curr = self.from_currency.get()
            to_curr = self.to_currency.get()

            if from_curr == to_curr:
                result = amount
            else:
                result = amount / self.rates[from_curr] * self.rates[to_curr]

            self.result_label.config(text=f'{result:.3f} {to_curr}')

            record = f"{amount} {from_curr} → {result:.3f} {to_curr}"
            self.history.append(record)

            if self.history_window is not None and self.history_window.window.winfo_exists():
                self.history_window.refresh()

        except ValueError:
            messagebox.showerror('Ошибка', 'Введите корректное число или выберите валюты')
        except Exception as e:
            messagebox.showerror('Ошибка', f'Произошла ошибка: {str(e)}')


    def plus_sum(self, value):
        current_amount = self.amount_entry.get()
        if not current_amount or not current_amount.replace('.', '').isdigit():
            new_amount = value
        else:
            current_amount = float(current_amount)
            new_amount = current_amount + value

        self.amount_entry.delete(0, tk.END)
        self.amount_entry.insert(0, f'{new_amount:.2f}')

    #⇄
    def swap_curr(self):
        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()

        self.from_currency.set(to_curr)
        self.to_currency.set(from_curr)


    def show_history(self):
        if self.history_window is None or not self.history_window.window.winfo_exists():
            self.history_window = HistoryWindow(self.root, self.history)
        else:
            self.history_window.window.focus_force()



if __name__ == '__main__':
    root = tk.Tk()
    root.iconbitmap('icon.ico')
    app = CurrencyConverterApp(root)
    root.mainloop()
