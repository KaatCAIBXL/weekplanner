"""
Weekplanner Applicatie
Een moderne weekplanner met GUI om taken en afspraken per dag te beheren.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
import json
import os
from typing import Dict, List, Optional

# Bestandsnaam voor data opslag
DATA_FILE = "weekplanner_data.json"


class WeekPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Weekplanner")
        self.root.geometry("1200x800")
        self.root.configure(bg="#f0f0f0")
        
        # Huidige datum en week
        self.current_date = datetime.now().date()
        self.selected_date = self.current_date
        
        # Data structuur: {date_string: [task1, task2, ...]}
        self.tasks: Dict[str, List[Dict]] = {}
        
        # Laad opgeslagen data
        self.load_data()
        
        # Maak UI
        self.create_ui()
        
        # Update weergave
        self.update_display()
        
        # Sla data op bij sluiten
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_ui(self):
        """Maak de gebruikersinterface."""
        # Header frame
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        # Titel
        title_label = tk.Label(
            header_frame,
            text="📅 Weekplanner",
            font=("Arial", 24, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack(pady=20)
        
        # Navigatie frame
        nav_frame = tk.Frame(self.root, bg="#ecf0f1", height=60)
        nav_frame.pack(fill=tk.X)
        nav_frame.pack_propagate(False)
        
        # Vorige week button
        prev_week_btn = tk.Button(
            nav_frame,
            text="◀ Vorige Week",
            command=self.prev_week,
            font=("Arial", 11),
            bg="#3498db",
            fg="white",
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor="hand2"
        )
        prev_week_btn.pack(side=tk.LEFT, padx=10, pady=10)
        
        # Huidige week label
        self.week_label = tk.Label(
            nav_frame,
            text="",
            font=("Arial", 14, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50"
        )
        self.week_label.pack(side=tk.LEFT, expand=True, pady=10)
        
        # Vandaag button
        today_btn = tk.Button(
            nav_frame,
            text="📌 Vandaag",
            command=self.go_to_today,
            font=("Arial", 11),
            bg="#e74c3c",
            fg="white",
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor="hand2"
        )
        today_btn.pack(side=tk.RIGHT, padx=10, pady=10)
        
        # Volgende week button
        next_week_btn = tk.Button(
            nav_frame,
            text="Volgende Week ▶",
            command=self.next_week,
            font=("Arial", 11),
            bg="#3498db",
            fg="white",
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor="hand2"
        )
        next_week_btn.pack(side=tk.RIGHT, padx=10, pady=10)
        
        # Week weergave frame
        week_frame = tk.Frame(self.root, bg="#f0f0f0")
        week_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Maak 7 dag frames (Maandag t/m Zondag)
        self.day_frames = {}
        self.day_labels = {}
        self.task_lists = {}
        
        days = ["Maandag", "Dinsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaterdag", "Zondag"]
        
        for i, day in enumerate(days):
            # Dag frame
            day_frame = tk.Frame(
                week_frame,
                bg="white",
                relief=tk.RAISED,
                borderwidth=1
            )
            day_frame.grid(row=0, column=i, sticky="nsew", padx=2, pady=2)
            
            # Configureer grid gewicht
            week_frame.grid_columnconfigure(i, weight=1)
            
            # Dag label (datum + dag naam)
            day_label = tk.Label(
                day_frame,
                text="",
                font=("Arial", 10, "bold"),
                bg="#34495e",
                fg="white",
                pady=8
            )
            day_label.pack(fill=tk.X)
            
            self.day_labels[day] = day_label
            
            # Scrollable task list
            list_frame = tk.Frame(day_frame, bg="white")
            list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            # Canvas voor scrollbare lijst
            canvas = tk.Canvas(list_frame, bg="white", highlightthickness=0)
            scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg="white")
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e, c=canvas: c.configure(scrollregion=c.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Task container
            task_container = tk.Frame(scrollable_frame, bg="white")
            task_container.pack(fill=tk.BOTH, expand=True)
            
            self.task_lists[day] = task_container
            
            # Add task button
            add_btn = tk.Button(
                day_frame,
                text="+ Taak Toevoegen",
                command=lambda d=day: self.add_task(d),
                font=("Arial", 9),
                bg="#27ae60",
                fg="white",
                relief=tk.FLAT,
                padx=5,
                pady=5,
                cursor="hand2"
            )
            add_btn.pack(fill=tk.X, padx=5, pady=5)
            
            self.day_frames[day] = day_frame
    
    def get_week_start(self, date: datetime.date) -> datetime.date:
        """Bepaal het begin van de week (maandag) voor een gegeven datum."""
        days_since_monday = date.weekday()  # 0 = maandag, 6 = zondag
        return date - timedelta(days=days_since_monday)
    
    def get_week_dates(self, date: datetime.date) -> List[datetime.date]:
        """Krijg alle datums in de week (maandag t/m zondag)."""
        week_start = self.get_week_start(date)
        return [week_start + timedelta(days=i) for i in range(7)]
    
    def update_display(self):
        """Update de weergave met de huidige week."""
        week_dates = self.get_week_dates(self.selected_date)
        days = ["Maandag", "Dinsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaterdag", "Zondag"]
        
        # Update week label
        start_date = week_dates[0]
        end_date = week_dates[6]
        week_text = f"Week {start_date.strftime('%d/%m/%Y')} - {end_date.strftime('%d/%m/%Y')}"
        self.week_label.config(text=week_text)
        
        # Update elke dag
        for i, day in enumerate(days):
            date = week_dates[i]
            date_str = date.strftime("%Y-%m-%d")
            
            # Update dag label
            is_today = date == self.current_date
            date_display = date.strftime("%d/%m")
            label_text = f"{day}\n{date_display}"
            if is_today:
                label_text += " (Vandaag)"
                self.day_labels[day].config(bg="#e74c3c")
            else:
                self.day_labels[day].config(bg="#34495e")
            
            self.day_labels[day].config(text=label_text)
            
            # Update taken voor deze dag
            self.update_day_tasks(day, date_str)
    
    def update_day_tasks(self, day: str, date_str: str):
        """Update de takenlijst voor een specifieke dag."""
        # Clear bestaande taken
        for widget in self.task_lists[day].winfo_children():
            widget.destroy()
        
        # Haal taken op voor deze datum
        tasks = self.tasks.get(date_str, [])
        
        # Toon taken
        for task in tasks:
            self.create_task_widget(day, date_str, task)
        
        # Als er geen taken zijn, toon een bericht
        if not tasks:
            no_tasks_label = tk.Label(
                self.task_lists[day],
                text="Geen taken",
                font=("Arial", 9),
                fg="#95a5a6",
                bg="white"
            )
            no_tasks_label.pack(pady=10)
    
    def create_task_widget(self, day: str, date_str: str, task: Dict):
        """Maak een widget voor een taak."""
        task_frame = tk.Frame(
            self.task_lists[day],
            bg="#ecf0f1",
            relief=tk.RAISED,
            borderwidth=1
        )
        task_frame.pack(fill=tk.X, padx=2, pady=2)
        
        # Taak info
        task_text = task.get("title", "")
        task_time = task.get("time", "")
        is_completed = task.get("completed", False)
        
        # Checkbox
        checkbox_var = tk.BooleanVar(value=is_completed)
        checkbox = tk.Checkbutton(
            task_frame,
            variable=checkbox_var,
            command=lambda: self.toggle_task(date_str, task),
            bg="#ecf0f1",
            cursor="hand2"
        )
        checkbox.pack(side=tk.LEFT, padx=5)
        
        # Taak tekst frame
        text_frame = tk.Frame(task_frame, bg="#ecf0f1")
        text_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Taak titel
        title_label = tk.Label(
            text_frame,
            text=task_text,
            font=("Arial", 10, "strikethrough" if is_completed else "normal"),
            fg="#2c3e50" if not is_completed else "#95a5a6",
            bg="#ecf0f1",
            anchor="w",
            wraplength=120
        )
        title_label.pack(fill=tk.X)
        
        # Tijd (als opgegeven)
        if task_time:
            time_label = tk.Label(
                text_frame,
                text=f"🕐 {task_time}",
                font=("Arial", 8),
                fg="#7f8c8d",
                bg="#ecf0f1",
                anchor="w"
            )
            time_label.pack(fill=tk.X)
        
        # Beschrijving (als opgegeven)
        description = task.get("description", "")
        if description:
            desc_label = tk.Label(
                text_frame,
                text=description[:50] + "..." if len(description) > 50 else description,
                font=("Arial", 8),
                fg="#95a5a6",
                bg="#ecf0f1",
                anchor="w",
                wraplength=120
            )
            desc_label.pack(fill=tk.X)
        
        # Buttons frame
        buttons_frame = tk.Frame(task_frame, bg="#ecf0f1")
        buttons_frame.pack(side=tk.RIGHT, padx=5)
        
        # Bewerken button
        edit_btn = tk.Button(
            buttons_frame,
            text="✏️",
            command=lambda: self.edit_task(day, date_str, task),
            font=("Arial", 9),
            bg="#f39c12",
            fg="white",
            relief=tk.FLAT,
            width=3,
            cursor="hand2"
        )
        edit_btn.pack(side=tk.LEFT, padx=1)
        
        # Verwijderen button
        delete_btn = tk.Button(
            buttons_frame,
            text="🗑️",
            command=lambda: self.delete_task(day, date_str, task),
            font=("Arial", 9),
            bg="#e74c3c",
            fg="white",
            relief=tk.FLAT,
            width=3,
            cursor="hand2"
        )
        delete_btn.pack(side=tk.LEFT, padx=1)
    
    def add_task(self, day: str):
        """Voeg een nieuwe taak toe aan een dag."""
        week_dates = self.get_week_dates(self.selected_date)
        days = ["Maandag", "Dinsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaterdag", "Zondag"]
        day_index = days.index(day)
        date = week_dates[day_index]
        date_str = date.strftime("%Y-%m-%d")
        
        # Open dialoog voor nieuwe taak
        dialog = TaskDialog(self.root, "Nieuwe Taak Toevoegen")
        result = dialog.show()
        
        if result:
            title, time, description = result
            
            if not title:
                messagebox.showwarning("Waarschuwing", "Voer een titel in voor de taak.")
                return
            
            # Maak nieuwe taak
            new_task = {
                "title": title,
                "time": time,
                "description": description,
                "completed": False
            }
            
            # Voeg toe aan takenlijst
            if date_str not in self.tasks:
                self.tasks[date_str] = []
            
            self.tasks[date_str].append(new_task)
            self.save_data()
            self.update_display()
    
    def edit_task(self, day: str, date_str: str, task: Dict):
        """Bewerk een bestaande taak."""
        # Open dialoog met huidige waarden
        dialog = TaskDialog(
            self.root,
            "Taak Bewerken",
            task.get("title", ""),
            task.get("time", ""),
            task.get("description", "")
        )
        result = dialog.show()
        
        if result:
            title, time, description = result
            
            if not title:
                messagebox.showwarning("Waarschuwing", "Voer een titel in voor de taak.")
                return
            
            # Update taak
            task["title"] = title
            task["time"] = time
            task["description"] = description
            
            self.save_data()
            self.update_display()
    
    def delete_task(self, day: str, date_str: str, task: Dict):
        """Verwijder een taak."""
        if messagebox.askyesno("Bevestigen", "Weet je zeker dat je deze taak wilt verwijderen?"):
            if date_str in self.tasks:
                self.tasks[date_str].remove(task)
                if not self.tasks[date_str]:  # Lege lijst
                    del self.tasks[date_str]
                self.save_data()
                self.update_display()
    
    def toggle_task(self, date_str: str, task: Dict):
        """Toggle completed status van een taak."""
        task["completed"] = not task.get("completed", False)
        self.save_data()
        self.update_display()
    
    def prev_week(self):
        """Ga naar de vorige week."""
        self.selected_date -= timedelta(days=7)
        self.update_display()
    
    def next_week(self):
        """Ga naar de volgende week."""
        self.selected_date += timedelta(days=7)
        self.update_display()
    
    def go_to_today(self):
        """Ga naar de huidige week (vandaag)."""
        self.selected_date = self.current_date
        self.update_display()
    
    def save_data(self):
        """Sla de taken op in een JSON bestand."""
        try:
            data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), DATA_FILE)
            with open(data_path, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Fout", f"Kon data niet opslaan: {e}")
    
    def load_data(self):
        """Laad opgeslagen taken uit een JSON bestand."""
        data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), DATA_FILE)
        if os.path.exists(data_path):
            try:
                with open(data_path, "r", encoding="utf-8") as f:
                    self.tasks = json.load(f)
            except Exception as e:
                messagebox.showerror("Fout", f"Kon data niet laden: {e}")
                self.tasks = {}
        else:
            self.tasks = {}
    
    def on_closing(self):
        """Sla data op en sluit applicatie."""
        self.save_data()
        self.root.destroy()


class TaskDialog:
    """Dialog venster voor het toevoegen/bewerken van taken."""
    
    def __init__(self, parent, title, task_title="", task_time="", task_description=""):
        self.result = None
        
        # Maak dialoog venster
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x350")
        self.dialog.configure(bg="#f0f0f0")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialoog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (350 // 2)
        self.dialog.geometry(f"500x350+{x}+{y}")
        
        # Titel label
        title_label = tk.Label(
            self.dialog,
            text="Titel *",
            font=("Arial", 11, "bold"),
            bg="#f0f0f0",
            anchor="w"
        )
        title_label.pack(fill=tk.X, padx=20, pady=(20, 5))
        
        # Titel entry
        self.title_entry = tk.Entry(
            self.dialog,
            font=("Arial", 11),
            relief=tk.SOLID,
            borderwidth=1
        )
        self.title_entry.pack(fill=tk.X, padx=20, pady=(0, 15))
        self.title_entry.insert(0, task_title)
        self.title_entry.focus()
        
        # Tijd label
        time_label = tk.Label(
            self.dialog,
            text="Tijd (optioneel, bijv. 14:30)",
            font=("Arial", 11, "bold"),
            bg="#f0f0f0",
            anchor="w"
        )
        time_label.pack(fill=tk.X, padx=20, pady=(0, 5))
        
        # Tijd entry
        self.time_entry = tk.Entry(
            self.dialog,
            font=("Arial", 11),
            relief=tk.SOLID,
            borderwidth=1
        )
        self.time_entry.pack(fill=tk.X, padx=20, pady=(0, 15))
        self.time_entry.insert(0, task_time)
        
        # Beschrijving label
        desc_label = tk.Label(
            self.dialog,
            text="Beschrijving (optioneel)",
            font=("Arial", 11, "bold"),
            bg="#f0f0f0",
            anchor="w"
        )
        desc_label.pack(fill=tk.X, padx=20, pady=(0, 5))
        
        # Beschrijving text widget
        desc_frame = tk.Frame(self.dialog, bg="#f0f0f0")
        desc_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 15))
        
        self.desc_text = tk.Text(
            desc_frame,
            font=("Arial", 10),
            relief=tk.SOLID,
            borderwidth=1,
            height=5,
            wrap=tk.WORD
        )
        self.desc_text.pack(fill=tk.BOTH, expand=True)
        self.desc_text.insert("1.0", task_description)
        
        # Buttons frame
        buttons_frame = tk.Frame(self.dialog, bg="#f0f0f0")
        buttons_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        # Annuleren button
        cancel_btn = tk.Button(
            buttons_frame,
            text="Annuleren",
            command=self.cancel,
            font=("Arial", 11),
            bg="#95a5a6",
            fg="white",
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2"
        )
        cancel_btn.pack(side=tk.RIGHT, padx=5)
        
        # Opslaan button
        save_btn = tk.Button(
            buttons_frame,
            text="Opslaan",
            command=self.save,
            font=("Arial", 11),
            bg="#27ae60",
            fg="white",
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2"
        )
        save_btn.pack(side=tk.RIGHT, padx=5)
        
        # Bind Enter to save
        self.dialog.bind("<Return>", lambda e: self.save())
        self.dialog.bind("<Escape>", lambda e: self.cancel())
    
    def save(self):
        """Sla de ingevoerde gegevens op."""
        title = self.title_entry.get().strip()
        time = self.time_entry.get().strip()
        description = self.desc_text.get("1.0", tk.END).strip()
        
        self.result = (title, time, description)
        self.dialog.destroy()
    
    def cancel(self):
        """Annuleer de dialoog."""
        self.result = None
        self.dialog.destroy()
    
    def show(self):
        """Toon de dialoog en wacht op resultaat."""
        self.dialog.wait_window()
        return self.result


def main():
    """Start de applicatie."""
    root = tk.Tk()
    app = WeekPlanner(root)
    root.mainloop()


if __name__ == "__main__":
    main()
