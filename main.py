import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import os

class TaskReminder:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Напоминалка ToDo")
        self.root.geometry("700x500")
        
        self.tasks_file = "tasks.txt"
        self.tasks = []
        
        self.create_widgets()
        self.load_tasks()
        self.refresh_display()
    
    def create_widgets(self):
        # Верхняя панель с кнопками
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=10)
        
        tk.Button(top_frame, text="➕ Добавить задачу", command=self.add_task, bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="✏️ Редактировать", command=self.edit_task, bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="🗑️ Удалить", command=self.delete_task, bg="#f44336", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="🔄 Обновить", command=self.refresh_display, bg="#FF9800", fg="white").pack(side=tk.LEFT, padx=5)
        
        # Таблица с задачами
        columns = ("Статус", "Задача", "Дата", "Дней")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=20)
        
        self.tree.heading("Статус", text="Статус")
        self.tree.heading("Задача", text="Задача")
        self.tree.heading("Дата", text="Дата")
        self.tree.heading("Дней", text="Дней")
        
        self.tree.column("Статус", width=100)
        self.tree.column("Задача", width=300)
        self.tree.column("Дата", width=120)
        self.tree.column("Дней", width=100)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(self.root, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10,0), pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0,10), pady=10)
        
        # Привязываем двойной клик для редактирования
        self.tree.bind("<Double-1>", lambda e: self.edit_task())
    
    def load_tasks(self):
        """Загрузка задач из файла"""
        if not os.path.exists(self.tasks_file):
            # Создаём файл с примерами (как на скриншоте)
            self.create_example_tasks()
        
        self.tasks = []
        with open(self.tasks_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    parts = line.split('|')
                    if len(parts) == 3:
                        name, date_str, task_type = parts
                        try:
                            date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
                            self.tasks.append({
                                'name': name,
                                'date': date,
                                'type': task_type
                            })
                        except:
                            pass
    
    def create_example_tasks(self):
        """Создаёт пример задач как на скриншоте"""
        today = datetime.date.today()
        with open(self.tasks_file, 'w', encoding='utf-8') as f:
            f.write("# Формат: Название задачи|ГГГГ-ММ-ДД|тип\n")
            f.write("# Типы: event (событие), deadline (дедлайн), reminder (напоминание)\n\n")
            f.write(f"Крутая лаба|{(today - datetime.timedelta(days=741)).isoformat()}|deadline\n")
            f.write(f"Что-то произойдёт|{(today - datetime.timedelta(days=740)).isoformat()}|event\n")
            f.write(f"Окончание карантина|{(today - datetime.timedelta(days=479)).isoformat()}|event\n")
            f.write(f"Начало следующего семестра|{(today - datetime.timedelta(days=150)).isoformat()}|deadline\n")
            f.write(f"Скоро экзамен|{today.isoformat()}|deadline\n")
            f.write(f"Навестить бабушку|{(today + datetime.timedelta(days=139)).isoformat()}|reminder\n")
            f.write(f"Сходить в кино|{(today + datetime.timedelta(days=170)).isoformat()}|reminder\n")
            f.write(f"Новый 2024 год|{(today + datetime.timedelta(days=200)).isoformat()}|event\n")
            f.write(f"Пришельцы атакуют Землю|{(today + datetime.timedelta(days=211)).isoformat()}|event\n")
            f.write(f"Надо сдать лабу|{(today + datetime.timedelta(days=328)).isoformat()}|deadline\n")
    
    def save_tasks(self):
        """Сохранение задач в файл"""
        with open(self.tasks_file, 'w', encoding='utf-8') as f:
            f.write("# Формат: Название задачи|ГГГГ-ММ-ДД|тип\n")
            f.write("# Типы: event (событие), deadline (дедлайн), reminder (напоминание)\n\n")
            for task in self.tasks:
                f.write(f"{task['name']}|{task['date'].isoformat()}|{task['type']}\n")
    
    def get_status_and_color(self, task_date):
        """Определяет статус задачи и возвращает тег для цвета"""
        today = datetime.date.today()
        delta = (task_date - today).days
        
        if delta < 0:
            return f"Просрочено на {abs(delta)} дн.", "overdue"
        elif delta == 0:
            return "Сегодня 🔥", "today"
        elif delta <= 7:
            return f"Скоро ({delta} дн.)", "soon"
        else:
            return f"В будущем", "future"
    
    def refresh_display(self):
        """Обновляет отображение задач с цветами"""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Настраиваем цвета
        self.tree.tag_configure("overdue", background="#ffcccc")  # красный для просроченных
        self.tree.tag_configure("today", background="#ccffcc")    # зелёный для сегодня
        self.tree.tag_configure("soon", background="#ffffcc")     # жёлтый для ближайших
        self.tree.tag_configure("future", background="#e0e0e0")   # серый для будущих
        
        # Сортируем задачи по дате
        sorted_tasks = sorted(self.tasks, key=lambda x: x['date'])
        
        for task in sorted_tasks:
            status, tag = self.get_status_and_color(task['date'])
            days = (task['date'] - datetime.date.today()).days
            days_text = f"{days:+d}" if days != 0 else "0"
            
            self.tree.insert("", tk.END, 
                           values=(status, task['name'], task['date'].isoformat(), days_text),
                           tags=(tag,))
    
    def add_task(self):
        self.show_task_dialog("Добавить задачу")
    
    def edit_task(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите задачу для редактирования")
            return
        self.show_task_dialog("Редактировать задачу", selected[0])
    
    def show_task_dialog(self, title, item=None):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        
        # Поля ввода
        tk.Label(dialog, text="Название задачи:").pack(pady=5)
        name_entry = tk.Entry(dialog, width=40)
        name_entry.pack(pady=5)
        
        tk.Label(dialog, text="Дата (ГГГГ-ММ-ДД):").pack(pady=5)
        date_entry = tk.Entry(dialog, width=40)
        date_entry.pack(pady=5)
        
        tk.Label(dialog, text="Тип задачи:").pack(pady=5)
        type_var = tk.StringVar(value="event")
        type_frame = tk.Frame(dialog)
        type_frame.pack(pady=5)
        tk.Radiobutton(type_frame, text="Событие", variable=type_var, value="event").pack(side=tk.LEFT, padx=10)
        tk.Radiobutton(type_frame, text="Дедлайн", variable=type_var, value="deadline").pack(side=tk.LEFT, padx=10)
        tk.Radiobutton(type_frame, text="Напоминание", variable=type_var, value="reminder").pack(side=tk.LEFT, padx=10)
        
        # Если редактируем, заполняем поля
        if item:
            values = self.tree.item(item, 'values')
            name_entry.insert(0, values[1])
            date_entry.insert(0, values[2])
            # Находим тип задачи из сохранённых данных
            for task in self.tasks:
                if task['name'] == values[1] and task['date'].isoformat() == values[2]:
                    type_var.set(task['type'])
                    break
        
        def save():
            name = name_entry.get().strip()
            date_str = date_entry.get().strip()
            task_type = type_var.get()
            
            if not name or not date_str:
                messagebox.showerror("Ошибка", "Заполните все поля")
                return
            
            try:
                date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
            except:
                messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
                return
            
            if item:
                # Удаляем старую задачу
                values = self.tree.item(item, 'values')
                self.tasks = [t for t in self.tasks if not (t['name'] == values[1] and t['date'].isoformat() == values[2])]
            
            self.tasks.append({'name': name, 'date': date, 'type': task_type})
            self.save_tasks()
            self.refresh_display()
            dialog.destroy()
        
        tk.Button(dialog, text="Сохранить", command=save, bg="#4CAF50", fg="white").pack(pady=20)
    
    def delete_task(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите задачу для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранную задачу?"):
            values = self.tree.item(selected[0], 'values')
            self.tasks = [t for t in self.tasks if not (t['name'] == values[1] and t['date'].isoformat() == values[2])]
            self.save_tasks()
            self.refresh_display()
    
    def run(self):
        self.root.mainloop()

# Запуск
app = TaskReminder()
app.run()