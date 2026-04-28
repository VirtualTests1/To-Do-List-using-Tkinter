from tkinter import *
from tkinter import messagebox, colorchooser
import json
import os
from datetime import datetime

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python To-Do List")
        self.root.geometry("500x600")
        self.root.minsize(400, 500)
        
        self.data_file = "todo_data.json"
        self.tasks = []
        self.current_filter = "all"
        self.sort_order = "asc"
        self.sort_by_completed = False
        self.drag_index = None
        
        self.light_theme = {
            "bg": "#f0f0f0",
            "fg": "#333333",
            "header_bg": "#138086",
            "header_fg": "white",
            "entry_bg": "white",
            "entry_fg": "#333333",
            "button_bg": "#138086",
            "button_fg": "white",
            "listbox_bg": "white",
            "listbox_fg": "#333333",
            "completed_fg": "#888888",
            "filter_bg": "#e0e0e0",
            "filter_active_bg": "#138086",
            "filter_active_fg": "white"
        }
        
        self.dark_theme = {
            "bg": "#2d2d2d",
            "fg": "#e0e0e0",
            "header_bg": "#1a5276",
            "header_fg": "white",
            "entry_bg": "#3d3d3d",
            "entry_fg": "#e0e0e0",
            "button_bg": "#1a5276",
            "button_fg": "white",
            "listbox_bg": "#3d3d3d",
            "listbox_fg": "#e0e0e0",
            "completed_fg": "#666666",
            "filter_bg": "#4d4d4d",
            "filter_active_bg": "#1a5276",
            "filter_active_fg": "white"
        }
        
        self.custom_themes = {}
        self.current_theme = "light"
        self.theme = self.light_theme.copy()
        
        self.load_data()
        self.setup_ui()
        self.bind_shortcuts()
        self.apply_theme()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_ui(self):
        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        self.header_frame = Frame(self.root)
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        self.header_frame.grid_columnconfigure(0, weight=1)
        
        self.title_label = Label(self.header_frame, text="To-Do List", font=("Arial", 16, "bold"))
        self.title_label.grid(row=0, column=0, sticky="w")
        
        self.theme_button = Button(self.header_frame, text="🌙", font=("Arial", 12), width=3, command=self.toggle_theme)
        self.theme_button.grid(row=0, column=1, sticky="e", padx=5)
        
        self.custom_theme_button = Button(self.header_frame, text="🎨", font=("Arial", 12), width=3, command=self.customize_theme)
        self.custom_theme_button.grid(row=0, column=2, sticky="e")
        
        self.filter_frame = Frame(self.root)
        self.filter_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        
        self.filter_all = Button(self.filter_frame, text="全部", command=lambda: self.set_filter("all"))
        self.filter_all.pack(side=LEFT, padx=2)
        
        self.filter_pending = Button(self.filter_frame, text="待办", command=lambda: self.set_filter("pending"))
        self.filter_pending.pack(side=LEFT, padx=2)
        
        self.filter_completed = Button(self.filter_frame, text="已完成", command=lambda: self.set_filter("completed"))
        self.filter_completed.pack(side=LEFT, padx=2)
        
        self.sort_frame = Frame(self.root)
        self.sort_frame.grid(row=1, column=0, sticky="e", padx=10, pady=5)
        
        self.sort_time_button = Button(self.sort_frame, text="时间", command=self.toggle_sort_time)
        self.sort_time_button.pack(side=LEFT, padx=2)
        
        self.sort_status_button = Button(self.sort_frame, text="状态", command=self.toggle_sort_status)
        self.sort_status_button.pack(side=LEFT, padx=2)
        
        self.input_frame = Frame(self.root)
        self.input_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        self.input_frame.grid_columnconfigure(0, weight=1)
        
        self.entry = Entry(self.input_frame, font=("Arial", 12))
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.entry.bind("<KeyRelease>", self.on_entry_change)
        self.entry.bind("<Return>", lambda e: self.add_task())
        
        self.add_button = Button(self.input_frame, text="添加任务", font=("Arial", 10), command=self.add_task, state=DISABLED)
        self.add_button.grid(row=0, column=1)
        
        self.list_frame = Frame(self.root)
        self.list_frame.grid(row=3, column=0, sticky="nsew", padx=10, pady=5)
        self.list_frame.grid_rowconfigure(0, weight=1)
        self.list_frame.grid_columnconfigure(0, weight=1)
        
        self.scrollbar = Scrollbar(self.list_frame)
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        
        self.listbox = Listbox(self.list_frame, font=("Arial", 11), yscrollcommand=self.scrollbar.set, selectmode=SINGLE, height=10)
        self.listbox.grid(row=0, column=0, sticky="nsew")
        self.scrollbar.config(command=self.listbox.yview)
        
        self.listbox.bind("<Double-Button-1>", self.on_double_click)
        self.listbox.bind("<Button-1>", self.on_click_start)
        self.listbox.bind("<B1-Motion>", self.on_drag_motion)
        self.listbox.bind("<ButtonRelease-1>", self.on_drag_release)
        
        self.button_frame = Frame(self.root)
        self.button_frame.grid(row=4, column=0, sticky="ew", padx=10, pady=5)
        self.button_frame.grid_columnconfigure(0, weight=1)
        self.button_frame.grid_columnconfigure(1, weight=1)
        self.button_frame.grid_columnconfigure(2, weight=1)
        
        self.toggle_button = Button(self.button_frame, text="标记完成", font=("Arial", 10), command=self.toggle_task)
        self.toggle_button.grid(row=0, column=0, sticky="ew", padx=2)
        
        self.edit_button = Button(self.button_frame, text="编辑", font=("Arial", 10), command=self.edit_task)
        self.edit_button.grid(row=0, column=1, sticky="ew", padx=2)
        
        self.delete_button = Button(self.button_frame, text="删除", font=("Arial", 10), command=self.delete_task)
        self.delete_button.grid(row=0, column=2, sticky="ew", padx=2)
        
        self.hint_label = Label(self.root, text="快捷键: Ctrl+N=新任务, Ctrl+D=删除, Ctrl+Space=标记完成, Ctrl+F=聚焦输入", font=("Arial", 8), anchor="w")
        self.hint_label.grid(row=5, column=0, sticky="ew", padx=10, pady=5)
        
        self.refresh_listbox()
        
    def bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda e: self.entry.focus_set())
        self.root.bind("<Control-f>", lambda e: self.entry.focus_set())
        self.root.bind("<Control-d>", lambda e: self.delete_task())
        self.root.bind("<Control-space>", lambda e: self.toggle_task())
        self.root.bind("<Delete>", lambda e: self.delete_task())
        
    def apply_theme(self):
        self.root.configure(bg=self.theme["bg"])
        self.header_frame.configure(bg=self.theme["bg"])
        self.title_label.configure(bg=self.theme["bg"], fg=self.theme["fg"])
        self.theme_button.configure(bg=self.theme["button_bg"], fg=self.theme["button_fg"])
        self.custom_theme_button.configure(bg=self.theme["button_bg"], fg=self.theme["button_fg"])
        
        self.filter_frame.configure(bg=self.theme["bg"])
        self.sort_frame.configure(bg=self.theme["bg"])
        self.input_frame.configure(bg=self.theme["bg"])
        self.list_frame.configure(bg=self.theme["bg"])
        self.button_frame.configure(bg=self.theme["bg"])
        self.hint_label.configure(bg=self.theme["bg"], fg=self.theme["fg"])
        
        self.entry.configure(bg=self.theme["entry_bg"], fg=self.theme["entry_fg"], insertbackground=self.theme["fg"])
        
        self.update_filter_buttons()
        
        self.sort_time_button.configure(bg=self.theme["button_bg"], fg=self.theme["button_fg"])
        self.sort_status_button.configure(bg=self.theme["button_bg"], fg=self.theme["button_fg"])
        
        self.add_button.configure(bg=self.theme["button_bg"], fg=self.theme["button_fg"])
        self.toggle_button.configure(bg=self.theme["button_bg"], fg=self.theme["button_fg"])
        self.edit_button.configure(bg=self.theme["button_bg"], fg=self.theme["button_fg"])
        self.delete_button.configure(bg=self.theme["button_bg"], fg=self.theme["button_fg"])
        
        self.refresh_listbox()
        
    def update_filter_buttons(self):
        filters = [
            (self.filter_all, "all"),
            (self.filter_pending, "pending"),
            (self.filter_completed, "completed")
        ]
        
        for btn, filter_type in filters:
            if filter_type == self.current_filter:
                btn.configure(bg=self.theme["filter_active_bg"], fg=self.theme["filter_active_fg"])
            else:
                btn.configure(bg=self.theme["filter_bg"], fg=self.theme["fg"])
                
    def toggle_theme(self):
        if self.current_theme == "light":
            self.current_theme = "dark"
            self.theme = self.dark_theme.copy()
            self.theme_button.config(text="☀️")
        else:
            self.current_theme = "light"
            self.theme = self.light_theme.copy()
            self.theme_button.config(text="🌙")
        self.apply_theme()
        
    def customize_theme(self):
        color = colorchooser.askcolor(title="选择主题主色调")
        if color[1]:
            primary_color = color[1]
            self.theme["header_bg"] = primary_color
            self.theme["button_bg"] = primary_color
            self.theme["filter_active_bg"] = primary_color
            self.apply_theme()
            
    def set_filter(self, filter_type):
        self.current_filter = filter_type
        self.update_filter_buttons()
        self.refresh_listbox()
        
    def toggle_sort_time(self):
        self.sort_order = "desc" if self.sort_order == "asc" else "asc"
        self.sort_tasks()
        self.refresh_listbox()
        
    def toggle_sort_status(self):
        self.sort_by_completed = not self.sort_by_completed
        self.sort_tasks()
        self.refresh_listbox()
        
    def sort_tasks(self):
        key_func = lambda x: x["created_at"]
        reverse = (self.sort_order == "desc")
        
        if self.sort_by_completed:
            self.tasks.sort(key=lambda x: (x["completed"], x["created_at"]), reverse=reverse)
        else:
            self.tasks.sort(key=key_func, reverse=reverse)
            
    def on_entry_change(self, event=None):
        if self.entry.get().strip():
            self.add_button.config(state=NORMAL)
        else:
            self.add_button.config(state=DISABLED)
            
    def add_task(self):
        task_text = self.entry.get().strip()
        if task_text:
            task = {
                "id": len(self.tasks) + 1,
                "text": task_text,
                "completed": False,
                "created_at": datetime.now().isoformat(),
                "priority": len(self.tasks)
            }
            self.tasks.append(task)
            self.entry.delete(0, END)
            self.on_entry_change()
            self.sort_tasks()
            self.refresh_listbox()
            
    def get_visible_tasks(self):
        if self.current_filter == "all":
            return self.tasks
        elif self.current_filter == "pending":
            return [t for t in self.tasks if not t["completed"]]
        elif self.current_filter == "completed":
            return [t for t in self.tasks if t["completed"]]
        return self.tasks
        
    def refresh_listbox(self):
        self.listbox.delete(0, END)
        visible_tasks = self.get_visible_tasks()
        
        for i, task in enumerate(visible_tasks):
            display_text = f"{'✓ ' if task['completed'] else '○ '}{task['text']}"
            self.listbox.insert(END, display_text)
            
            if task["completed"]:
                self.listbox.itemconfig(i, fg=self.theme["completed_fg"])
            else:
                self.listbox.itemconfig(i, fg=self.theme["listbox_fg"])
                
        self.listbox.configure(bg=self.theme["listbox_bg"])
        
    def get_selected_task(self):
        selection = self.listbox.curselection()
        if selection:
            visible_index = selection[0]
            visible_tasks = self.get_visible_tasks()
            if visible_index < len(visible_tasks):
                selected_task = visible_tasks[visible_index]
                for i, task in enumerate(self.tasks):
                    if task["id"] == selected_task["id"]:
                        return i, task
        return None, None
        
    def toggle_task(self):
        index, task = self.get_selected_task()
        if task:
            task["completed"] = not task["completed"]
            self.sort_tasks()
            self.refresh_listbox()
            
    def on_double_click(self, event):
        self.edit_task()
        
    def edit_task(self):
        index, task = self.get_selected_task()
        if task:
            self.show_edit_dialog(index, task)
            
    def show_edit_dialog(self, index, task):
        edit_window = Toplevel(self.root)
        edit_window.title("编辑任务")
        edit_window.geometry("400x120")
        edit_window.configure(bg=self.theme["bg"])
        edit_window.transient(self.root)
        edit_window.grab_set()
        
        Label(edit_window, text="任务内容:", bg=self.theme["bg"], fg=self.theme["fg"]).pack(pady=10)
        
        edit_entry = Entry(edit_window, font=("Arial", 11), width=40, bg=self.theme["entry_bg"], fg=self.theme["entry_fg"])
        edit_entry.insert(0, task["text"])
        edit_entry.pack(pady=5)
        edit_entry.focus_set()
        edit_entry.select_range(0, END)
        
        def save_edit():
            new_text = edit_entry.get().strip()
            if new_text:
                self.tasks[index]["text"] = new_text
                self.refresh_listbox()
                edit_window.destroy()
                
        def on_enter(event):
            save_edit()
            
        edit_entry.bind("<Return>", on_enter)
        
        button_frame = Frame(edit_window, bg=self.theme["bg"])
        button_frame.pack(pady=10)
        
        Button(button_frame, text="保存", command=save_edit, bg=self.theme["button_bg"], fg=self.theme["button_fg"]).pack(side=LEFT, padx=5)
        Button(button_frame, text="取消", command=edit_window.destroy, bg=self.theme["button_bg"], fg=self.theme["button_fg"]).pack(side=LEFT, padx=5)
        
        edit_window.wait_window()
        
    def delete_task(self):
        index, task = self.get_selected_task()
        if task:
            if messagebox.askyesno("确认删除", f"确定要删除任务:\n\n\"{task['text']}\""):
                del self.tasks[index]
                self.refresh_listbox()
                
    def on_click_start(self, event):
        self.drag_index = self.listbox.nearest(event.y)
        
    def on_drag_motion(self, event):
        if self.drag_index is None or self.current_filter != "all":
            return
            
        current_index = self.listbox.nearest(event.y)
        if current_index != self.drag_index:
            task = self.tasks.pop(self.drag_index)
            self.tasks.insert(current_index, task)
            self.drag_index = current_index
            self.refresh_listbox()
            self.listbox.selection_set(current_index)
            
    def on_drag_release(self, event):
        self.drag_index = None
        
    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.tasks = data.get("tasks", [])
                    self.current_theme = data.get("theme", "light")
                    if self.current_theme == "dark":
                        self.theme = self.dark_theme.copy()
            except Exception as e:
                print(f"加载数据失败: {e}")
                self.tasks = []
                
    def save_data(self):
        try:
            data = {
                "tasks": self.tasks,
                "theme": self.current_theme
            }
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存数据失败: {e}")
            
    def on_closing(self):
        self.save_data()
        self.root.destroy()


if __name__ == "__main__":
    root = Tk()
    app = TodoApp(root)
    root.mainloop()
