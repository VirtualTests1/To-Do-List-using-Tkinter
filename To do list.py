from tkinter import *
from tkinter import messagebox, colorchooser
import json
import os
from datetime import datetime
import threading

class ModernTodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("现代待办事项 - Modern To-Do List")
        self.root.geometry("550x700")
        self.root.minsize(450, 550)
        
        self.data_file = "todo_data.json"
        self.tasks = []
        self.current_filter = "all"
        self.sort_order = "asc"
        self.sort_by_completed = False
        self.drag_index = None
        self.editing_index = None
        self.edit_entry = None
        
        self.light_theme = {
            "bg": "#f8f9fa",
            "fg": "#212529",
            "header_bg": "#4361ee",
            "header_fg": "#ffffff",
            "card_bg": "#ffffff",
            "card_border": "#e9ecef",
            "input_bg": "#ffffff",
            "input_fg": "#212529",
            "input_border": "#dee2e6",
            "button_primary": "#4361ee",
            "button_primary_hover": "#3a56d4",
            "button_secondary": "#6c757d",
            "button_danger": "#dc3545",
            "button_success": "#28a745",
            "button_warning": "#ffc107",
            "listbox_bg": "#ffffff",
            "listbox_fg": "#212529",
            "listbox_select_bg": "#e3f2fd",
            "listbox_select_fg": "#212529",
            "completed_fg": "#adb5bd",
            "completed_bg": "#f8f9fa",
            "filter_bg": "#ffffff",
            "filter_border": "#dee2e6",
            "filter_active_bg": "#4361ee",
            "filter_active_fg": "#ffffff",
            "scrollbar_bg": "#f1f3f4",
            "scrollbar_thumb": "#c1c1c1",
            "separator": "#e9ecef",
            "shadow": "rgba(0,0,0,0.1)"
        }
        
        self.dark_theme = {
            "bg": "#1a1a2e",
            "fg": "#e4e4e7",
            "header_bg": "#16213e",
            "header_fg": "#e4e4e7",
            "card_bg": "#16213e",
            "card_border": "#2d2d44",
            "input_bg": "#1f2937",
            "input_fg": "#e4e4e7",
            "input_border": "#374151",
            "button_primary": "#3b82f6",
            "button_primary_hover": "#2563eb",
            "button_secondary": "#6b7280",
            "button_danger": "#ef4444",
            "button_success": "#22c55e",
            "button_warning": "#eab308",
            "listbox_bg": "#1f2937",
            "listbox_fg": "#e4e4e7",
            "listbox_select_bg": "#374151",
            "listbox_select_fg": "#e4e4e7",
            "completed_fg": "#6b7280",
            "completed_bg": "#111827",
            "filter_bg": "#1f2937",
            "filter_border": "#374151",
            "filter_active_bg": "#3b82f6",
            "filter_active_fg": "#ffffff",
            "scrollbar_bg": "#2d2d44",
            "scrollbar_thumb": "#4b5563",
            "separator": "#2d2d44",
            "shadow": "rgba(0,0,0,0.3)"
        }
        
        self.current_theme = "light"
        self.theme = self.light_theme.copy()
        
        self.font_family = "Microsoft YaHei UI" if os.name == "nt" else "Segoe UI"
        self.font_title = (self.font_family, 18, "bold")
        self.font_subtitle = (self.font_family, 11)
        self.font_body = (self.font_family, 11)
        self.font_button = (self.font_family, 10, "bold")
        self.font_hint = (self.font_family, 9)
        
        self.load_data()
        self.setup_ui()
        self.apply_theme()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_ui(self):
        self.root.grid_rowconfigure(3, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        self.header_frame = Frame(self.root)
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
        self.header_frame.grid_columnconfigure(0, weight=1)
        
        self.title_container = Frame(self.header_frame)
        self.title_container.grid(row=0, column=0, sticky="w")
        
        self.title_label = Label(self.title_container, text="📋 我的待办", font=self.font_title)
        self.title_label.grid(row=0, column=0, sticky="w")
        
        self.stats_label = Label(self.title_container, text="0 个任务", font=self.font_subtitle)
        self.stats_label.grid(row=1, column=0, sticky="w", pady=(2, 0))
        
        self.theme_container = Frame(self.header_frame)
        self.theme_container.grid(row=0, column=1, sticky="e")
        
        self.theme_button = Button(
            self.theme_container,
            text="🌙",
            font=(self.font_family, 14),
            width=3,
            relief=FLAT,
            cursor="hand2",
            command=self.toggle_theme
        )
        self.theme_button.grid(row=0, column=0, padx=2)
        
        self.custom_theme_button = Button(
            self.theme_container,
            text="🎨",
            font=(self.font_family, 14),
            width=3,
            relief=FLAT,
            cursor="hand2",
            command=self.customize_theme
        )
        self.custom_theme_button.grid(row=0, column=1, padx=2)
        
        self.top_separator = Frame(self.root, height=1)
        self.top_separator.grid(row=1, column=0, sticky="ew", padx=15)
        
        self.control_frame = Frame(self.root)
        self.control_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=10)
        self.control_frame.grid_columnconfigure(0, weight=1)
        
        self.filter_container = Frame(self.control_frame)
        self.filter_container.grid(row=0, column=0, sticky="w")
        
        self.filter_all = Button(
            self.filter_container,
            text="全部",
            font=self.font_button,
            relief=FLAT,
            cursor="hand2",
            padx=15,
            pady=5,
            command=lambda: self.set_filter("all")
        )
        self.filter_all.pack(side=LEFT, padx=(0, 5))
        
        self.filter_pending = Button(
            self.filter_container,
            text="待办",
            font=self.font_button,
            relief=FLAT,
            cursor="hand2",
            padx=15,
            pady=5,
            command=lambda: self.set_filter("pending")
        )
        self.filter_pending.pack(side=LEFT, padx=5)
        
        self.filter_completed = Button(
            self.filter_container,
            text="已完成",
            font=self.font_button,
            relief=FLAT,
            cursor="hand2",
            padx=15,
            pady=5,
            command=lambda: self.set_filter("completed")
        )
        self.filter_completed.pack(side=LEFT, padx=5)
        
        self.sort_container = Frame(self.control_frame)
        self.sort_container.grid(row=0, column=1, sticky="e")
        
        self.sort_label = Label(self.sort_container, text="排序:", font=self.font_subtitle)
        self.sort_label.pack(side=LEFT, padx=(0, 5))
        
        self.sort_time_button = Button(
            self.sort_container,
            text="⏰ 时间",
            font=self.font_button,
            relief=FLAT,
            cursor="hand2",
            padx=10,
            pady=5,
            command=self.toggle_sort_time
        )
        self.sort_time_button.pack(side=LEFT, padx=2)
        
        self.sort_status_button = Button(
            self.sort_container,
            text="📊 状态",
            font=self.font_button,
            relief=FLAT,
            cursor="hand2",
            padx=10,
            pady=5,
            command=self.toggle_sort_status
        )
        self.sort_status_button.pack(side=LEFT, padx=2)
        
        self.input_frame = Frame(self.root)
        self.input_frame.grid(row=3, column=0, sticky="ew", padx=15, pady=(0, 10))
        self.input_frame.grid_columnconfigure(0, weight=1)
        
        self.input_inner_frame = Frame(self.input_frame)
        self.input_inner_frame.grid(row=0, column=0, sticky="ew")
        self.input_inner_frame.grid_columnconfigure(0, weight=1)
        
        self.entry_label = Label(
            self.input_inner_frame,
            text="✏️ 添加新任务 (支持多行，按Ctrl+Enter添加，Enter换行)",
            font=self.font_subtitle
        )
        self.entry_label.grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.text_frame = Frame(self.input_inner_frame)
        self.text_frame.grid(row=1, column=0, sticky="ew")
        self.text_frame.grid_columnconfigure(0, weight=1)
        
        self.task_text = Text(
            self.text_frame,
            font=self.font_body,
            height=3,
            wrap=WORD,
            padx=12,
            pady=8,
            relief=SOLID,
            bd=1,
            cursor="xterm"
        )
        self.task_text.grid(row=0, column=0, sticky="ew")
        
        self.text_scrollbar = Scrollbar(self.text_frame, command=self.task_text.yview)
        self.text_scrollbar.grid(row=0, column=1, sticky="ns")
        self.task_text.configure(yscrollcommand=self.text_scrollbar.set)
        
        self.button_row = Frame(self.input_inner_frame)
        self.button_row.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        self.button_row.grid_columnconfigure(1, weight=1)
        
        self.char_count_label = Label(self.button_row, text="0 字符", font=self.font_hint)
        self.char_count_label.grid(row=0, column=0, sticky="w")
        
        self.add_button = Button(
            self.button_row,
            text="➕ 添加任务",
            font=self.font_button,
            relief=FLAT,
            cursor="hand2",
            padx=20,
            pady=8,
            state=DISABLED,
            command=self.add_task
        )
        self.add_button.grid(row=0, column=2, sticky="e")
        
        self.task_text.bind("<KeyRelease>", self.on_text_change)
        self.task_text.bind("<Control-Return>", lambda e: self.add_task())
        self.task_text.bind("<Shift-Return>", lambda e: self.insert_newline())
        
        self.list_frame = Frame(self.root)
        self.list_frame.grid(row=4, column=0, sticky="nsew", padx=15, pady=(0, 10))
        self.list_frame.grid_rowconfigure(0, weight=1)
        self.list_frame.grid_columnconfigure(0, weight=1)
        
        self.list_inner_frame = Frame(self.list_frame, relief=SOLID, bd=1)
        self.list_inner_frame.grid(row=0, column=0, sticky="nsew")
        self.list_inner_frame.grid_rowconfigure(0, weight=1)
        self.list_inner_frame.grid_columnconfigure(0, weight=1)
        
        self.listbox_frame = Frame(self.list_inner_frame)
        self.listbox_frame.grid(row=0, column=0, sticky="nsew")
        self.listbox_frame.grid_rowconfigure(0, weight=1)
        self.listbox_frame.grid_columnconfigure(0, weight=1)
        
        self.scrollbar = Scrollbar(self.listbox_frame)
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        
        self.task_listbox = Listbox(
            self.listbox_frame,
            font=self.font_body,
            yscrollcommand=self.scrollbar.set,
            selectmode=SINGLE,
            height=10,
            relief=FLAT,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            activestyle=NONE
        )
        self.task_listbox.grid(row=0, column=0, sticky="nsew")
        self.scrollbar.config(command=self.task_listbox.yview)
        
        self.empty_frame = Frame(self.list_inner_frame)
        
        self.empty_icon = Label(self.empty_frame, text="📭", font=(self.font_family, 48))
        self.empty_icon.pack(pady=(20, 10))
        
        self.empty_title = Label(self.empty_frame, text="暂无任务", font=(self.font_family, 14, "bold"))
        self.empty_title.pack(pady=5)
        
        self.empty_hint = Label(self.empty_frame, text="在上方输入框中添加你的第一个任务吧", font=self.font_subtitle)
        self.empty_hint.pack(pady=5)
        
        self.bottom_separator = Frame(self.root, height=1)
        self.bottom_separator.grid(row=5, column=0, sticky="ew", padx=15)
        
        self.action_frame = Frame(self.root)
        self.action_frame.grid(row=6, column=0, sticky="ew", padx=15, pady=10)
        self.action_frame.grid_columnconfigure(0, weight=1)
        self.action_frame.grid_columnconfigure(1, weight=1)
        self.action_frame.grid_columnconfigure(2, weight=1)
        self.action_frame.grid_columnconfigure(3, weight=1)
        
        self.toggle_button = Button(
            self.action_frame,
            text="✓ 标记完成",
            font=self.font_button,
            relief=FLAT,
            cursor="hand2",
            padx=15,
            pady=8,
            command=self.toggle_task
        )
        self.toggle_button.grid(row=0, column=0, sticky="ew", padx=3)
        
        self.edit_button = Button(
            self.action_frame,
            text="✏️ 编辑",
            font=self.font_button,
            relief=FLAT,
            cursor="hand2",
            padx=15,
            pady=8,
            command=self.start_edit
        )
        self.edit_button.grid(row=0, column=1, sticky="ew", padx=3)
        
        self.move_up_button = Button(
            self.action_frame,
            text="⬆️ 上移",
            font=self.font_button,
            relief=FLAT,
            cursor="hand2",
            padx=15,
            pady=8,
            command=self.move_task_up
        )
        self.move_up_button.grid(row=0, column=2, sticky="ew", padx=3)
        
        self.delete_button = Button(
            self.action_frame,
            text="🗑️ 删除",
            font=self.font_button,
            relief=FLAT,
            cursor="hand2",
            padx=15,
            pady=8,
            command=self.delete_task
        )
        self.delete_button.grid(row=0, column=3, sticky="ew", padx=3)
        
        self.hint_frame = Frame(self.root)
        self.hint_frame.grid(row=7, column=0, sticky="ew", padx=15, pady=(0, 15))
        
        self.hint_label = Label(
            self.hint_frame,
            text="💡 快捷键: Ctrl+Enter=添加 | Ctrl+D=删除 | Ctrl+Space=标记完成 | Ctrl+F=聚焦输入 | F2=编辑 | 双击=编辑",
            font=self.font_hint,
            anchor="w"
        )
        self.hint_label.pack(side=LEFT, fill=X, expand=True)
        
        self.task_listbox.bind("<Double-Button-1>", lambda e: self.start_edit())
        self.task_listbox.bind("<F2>", lambda e: self.start_edit())
        self.task_listbox.bind("<Button-1>", self.on_list_click)
        self.task_listbox.bind("<B1-Motion>", self.on_drag_motion)
        self.task_listbox.bind("<ButtonRelease-1>", self.on_drag_release)
        
        self.bind_shortcuts()
        self.refresh_listbox()
        self.update_stats()
        
    def bind_shortcuts(self):
        self.root.bind_all("<Control-Return>", lambda e: self.add_task())
        self.root.bind_all("<Control-d>", lambda e: self.delete_task())
        self.root.bind_all("<Control-D>", lambda e: self.delete_task())
        self.root.bind_all("<Control-space>", lambda e: self.toggle_task())
        self.root.bind_all("<Control-Space>", lambda e: self.toggle_task())
        self.root.bind_all("<Control-f>", lambda e: self.focus_input())
        self.root.bind_all("<Control-F>", lambda e: self.focus_input())
        self.root.bind_all("<Control-n>", lambda e: self.focus_input())
        self.root.bind_all("<Control-N>", lambda e: self.focus_input())
        self.root.bind_all("<Delete>", lambda e: self.delete_task())
        self.root.bind_all("<F2>", lambda e: self.start_edit())
        self.root.bind_all("<Escape>", lambda e: self.cancel_edit())
        self.root.bind_all("<Up>", self.on_arrow_key)
        self.root.bind_all("<Down>", self.on_arrow_key)
        
    def focus_input(self):
        self.task_text.focus_set()
        self.task_text.mark_set(INSERT, END)
        return "break"
        
    def on_arrow_key(self, event):
        if self.task_listbox.focus_get() == self.task_listbox:
            selection = self.task_listbox.curselection()
            if selection:
                current = selection[0]
                if event.keysym == "Up" and current > 0:
                    self.task_listbox.selection_clear(0, END)
                    self.task_listbox.selection_set(current - 1)
                    self.task_listbox.activate(current - 1)
                    return "break"
                elif event.keysym == "Down" and current < self.task_listbox.size() - 1:
                    self.task_listbox.selection_clear(0, END)
                    self.task_listbox.selection_set(current + 1)
                    self.task_listbox.activate(current + 1)
                    return "break"
        return None
        
    def apply_theme(self):
        self.root.configure(bg=self.theme["bg"])
        
        self.header_frame.configure(bg=self.theme["bg"])
        self.title_container.configure(bg=self.theme["bg"])
        self.title_label.configure(bg=self.theme["bg"], fg=self.theme["fg"])
        self.stats_label.configure(bg=self.theme["bg"], fg=self.theme["completed_fg"])
        self.theme_container.configure(bg=self.theme["bg"])
        
        self.theme_button.configure(
            bg=self.theme["card_bg"],
            fg=self.theme["fg"],
            activebackground=self.theme["button_primary"]
        )
        self.custom_theme_button.configure(
            bg=self.theme["card_bg"],
            fg=self.theme["fg"],
            activebackground=self.theme["button_primary"]
        )
        
        self.top_separator.configure(bg=self.theme["separator"])
        self.bottom_separator.configure(bg=self.theme["separator"])
        
        self.control_frame.configure(bg=self.theme["bg"])
        self.filter_container.configure(bg=self.theme["bg"])
        self.sort_container.configure(bg=self.theme["bg"])
        self.sort_label.configure(bg=self.theme["bg"], fg=self.theme["fg"])
        
        self.update_filter_buttons()
        
        self.sort_time_button.configure(
            bg=self.theme["card_bg"],
            fg=self.theme["fg"],
            activebackground=self.theme["button_primary"]
        )
        self.sort_status_button.configure(
            bg=self.theme["card_bg"],
            fg=self.theme["fg"],
            activebackground=self.theme["button_primary"]
        )
        
        self.input_frame.configure(bg=self.theme["bg"])
        self.input_inner_frame.configure(bg=self.theme["bg"])
        self.entry_label.configure(bg=self.theme["bg"], fg=self.theme["fg"])
        self.text_frame.configure(bg=self.theme["bg"])
        self.button_row.configure(bg=self.theme["bg"])
        self.char_count_label.configure(bg=self.theme["bg"], fg=self.theme["completed_fg"])
        
        self.task_text.configure(
            bg=self.theme["input_bg"],
            fg=self.theme["input_fg"],
            insertbackground=self.theme["fg"],
            selectbackground=self.theme["button_primary"],
            selectforeground="white"
        )
        
        self.add_button.configure(
            bg=self.theme["button_primary"],
            fg="white",
            activebackground=self.theme["button_primary_hover"],
            activeforeground="white"
        )
        
        self.list_frame.configure(bg=self.theme["bg"])
        self.list_inner_frame.configure(
            bg=self.theme["card_bg"],
            highlightbackground=self.theme["card_border"],
            highlightcolor=self.theme["card_border"],
            highlightthickness=1
        )
        self.listbox_frame.configure(bg=self.theme["card_bg"])
        
        self.task_listbox.configure(
            bg=self.theme["listbox_bg"],
            fg=self.theme["listbox_fg"],
            selectbackground=self.theme["listbox_select_bg"],
            selectforeground=self.theme["listbox_select_fg"]
        )
        
        self.empty_frame.configure(bg=self.theme["card_bg"])
        self.empty_icon.configure(bg=self.theme["card_bg"])
        self.empty_title.configure(bg=self.theme["card_bg"], fg=self.theme["fg"])
        self.empty_hint.configure(bg=self.theme["card_bg"], fg=self.theme["completed_fg"])
        
        self.action_frame.configure(bg=self.theme["bg"])
        
        self.toggle_button.configure(
            bg=self.theme["button_success"],
            fg="white",
            activebackground="#218838"
        )
        self.edit_button.configure(
            bg=self.theme["button_warning"],
            fg="#212529",
            activebackground="#e0a800"
        )
        self.move_up_button.configure(
            bg=self.theme["button_secondary"],
            fg="white",
            activebackground="#5a6268"
        )
        self.delete_button.configure(
            bg=self.theme["button_danger"],
            fg="white",
            activebackground="#c82333"
        )
        
        self.hint_frame.configure(bg=self.theme["bg"])
        self.hint_label.configure(bg=self.theme["bg"], fg=self.theme["completed_fg"])
        
        self.refresh_listbox()
        
    def update_filter_buttons(self):
        filters = [
            (self.filter_all, "all"),
            (self.filter_pending, "pending"),
            (self.filter_completed, "completed")
        ]
        
        for btn, filter_type in filters:
            if filter_type == self.current_filter:
                btn.configure(
                    bg=self.theme["filter_active_bg"],
                    fg=self.theme["filter_active_fg"],
                    activebackground=self.theme["filter_active_bg"]
                )
            else:
                btn.configure(
                    bg=self.theme["filter_bg"],
                    fg=self.theme["fg"],
                    activebackground=self.theme["filter_bg"]
                )
                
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
            self.theme["button_primary"] = primary_color
            self.theme["filter_active_bg"] = primary_color
            self.apply_theme()
            
    def set_filter(self, filter_type):
        self.cancel_edit()
        self.current_filter = filter_type
        self.update_filter_buttons()
        self.refresh_listbox()
        
    def toggle_sort_time(self):
        self.cancel_edit()
        self.sort_order = "desc" if self.sort_order == "asc" else "asc"
        self.sort_tasks()
        self.refresh_listbox()
        
    def toggle_sort_status(self):
        self.cancel_edit()
        self.sort_by_completed = not self.sort_by_completed
        self.sort_tasks()
        self.refresh_listbox()
        
    def sort_tasks(self):
        reverse = (self.sort_order == "desc")
        
        if self.sort_by_completed:
            self.tasks.sort(key=lambda x: (x["completed"], x["created_at"]), reverse=reverse)
        else:
            self.tasks.sort(key=lambda x: x["created_at"], reverse=reverse)
            
    def on_text_change(self, event=None):
        content = self.task_text.get("1.0", END).strip()
        char_count = len(content)
        
        if content:
            self.add_button.config(state=NORMAL)
        else:
            self.add_button.config(state=DISABLED)
            
        self.char_count_label.config(text=f"{char_count} 字符")
        
    def insert_newline(self):
        self.task_text.insert(INSERT, "\n")
        return "break"
        
    def add_task(self):
        task_text = self.task_text.get("1.0", END).strip()
        if task_text:
            task = {
                "id": int(datetime.now().timestamp() * 1000),
                "text": task_text,
                "completed": False,
                "created_at": datetime.now().isoformat(),
                "priority": len(self.tasks)
            }
            self.tasks.append(task)
            self.task_text.delete("1.0", END)
            self.on_text_change()
            self.sort_tasks()
            self.refresh_listbox()
            self.update_stats()
            self.focus_input()
            
    def get_visible_tasks(self):
        if self.current_filter == "all":
            return self.tasks
        elif self.current_filter == "pending":
            return [t for t in self.tasks if not t["completed"]]
        elif self.current_filter == "completed":
            return [t for t in self.tasks if t["completed"]]
        return self.tasks
        
    def get_selected_task_info(self):
        if self.editing_index is not None:
            return None, None, None
            
        selection = self.task_listbox.curselection()
        if selection:
            visible_index = selection[0]
            visible_tasks = self.get_visible_tasks()
            if visible_index < len(visible_tasks):
                selected_task = visible_tasks[visible_index]
                for i, task in enumerate(self.tasks):
                    if task["id"] == selected_task["id"]:
                        return i, visible_index, task
        return None, None, None
        
    def refresh_listbox(self):
        self.task_listbox.delete(0, END)
        visible_tasks = self.get_visible_tasks()
        
        if not visible_tasks:
            self.empty_frame.grid(row=0, column=0, sticky="nsew")
            self.listbox_frame.grid_remove()
        else:
            self.listbox_frame.grid(row=0, column=0, sticky="nsew")
            self.empty_frame.grid_remove()
            
            for i, task in enumerate(visible_tasks):
                lines = task["text"].split("\n")
                first_line = lines[0][:50] + ("..." if len(lines[0]) > 50 else "")
                if len(lines) > 1:
                    first_line += " +" + str(len(lines) - 1) + "行"
                    
                if task["completed"]:
                    display_text = f"✓  {first_line}"
                else:
                    display_text = f"○  {first_line}"
                    
                self.task_listbox.insert(END, display_text)
                
                if task["completed"]:
                    self.task_listbox.itemconfig(i, fg=self.theme["completed_fg"])
                else:
                    self.task_listbox.itemconfig(i, fg=self.theme["listbox_fg"])
                    
    def update_stats(self):
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t["completed"])
        pending = total - completed
        
        if total == 0:
            stats_text = "0 个任务"
        else:
            stats_text = f"{total} 个任务 · {pending} 待办 · {completed} 已完成"
            
        self.stats_label.config(text=stats_text)
        
    def toggle_task(self):
        self.cancel_edit()
        index, visible_index, task = self.get_selected_task_info()
        if task:
            task["completed"] = not task["completed"]
            self.sort_tasks()
            self.refresh_listbox()
            self.update_stats()
            
            new_visible = self.get_visible_tasks()
            for i, t in enumerate(new_visible):
                if t["id"] == task["id"]:
                    self.task_listbox.selection_set(i)
                    self.task_listbox.activate(i)
                    self.task_listbox.see(i)
                    break
                    
    def start_edit(self):
        if self.editing_index is not None:
            return
            
        index, visible_index, task = self.get_selected_task_info()
        if not task:
            return
            
        self.editing_index = index
        self.editing_visible_index = visible_index
        
        try:
            bbox = self.task_listbox.bbox(visible_index)
            if bbox:
                x, y, width, height = bbox
                
                edit_height = min(height * 3, 100)
                
                self.edit_entry = Text(
                    self.listbox_frame,
                    font=self.font_body,
                    wrap=WORD,
                    padx=8,
                    pady=4,
                    relief=SOLID,
                    bd=2,
                    bg=self.theme["input_bg"],
                    fg=self.theme["input_fg"],
                    insertbackground=self.theme["fg"],
                    selectbackground=self.theme["button_primary"],
                    selectforeground="white"
                )
                
                self.edit_entry.place(
                    x=x + 30,
                    y=y,
                    width=width - 35,
                    height=edit_height
                )
                
                self.edit_entry.insert("1.0", task["text"])
                self.edit_entry.focus_set()
                self.edit_entry.mark_set(INSERT, END)
                self.edit_entry.see(END)
                
                self.edit_entry.bind("<Return>", self.on_edit_enter)
                self.edit_entry.bind("<Control-Return>", self.save_edit)
                self.edit_entry.bind("<Escape>", self.cancel_edit)
                self.edit_entry.bind("<FocusOut>", self.on_edit_focus_out)
                
                self.edit_original_text = task["text"]
        except Exception as e:
            print(f"编辑错误: {e}")
            self.cancel_edit()
            
    def on_edit_enter(self, event):
        self.edit_entry.insert(INSERT, "\n")
        return "break"
        
    def on_edit_focus_out(self, event):
        def check_focus():
            if self.edit_entry and self.edit_entry.focus_get() != self.edit_entry:
                self.save_edit()
                
        t = threading.Timer(0.1, check_focus)
        t.start()
        
    def save_edit(self, event=None):
        if self.editing_index is None or not self.edit_entry:
            return
            
        new_text = self.edit_entry.get("1.0", END).strip()
        
        if new_text and new_text != self.edit_original_text:
            self.tasks[self.editing_index]["text"] = new_text
            
        self._cleanup_edit()
        self.refresh_listbox()
        self.update_stats()
        
        if self.editing_visible_index is not None:
            visible_tasks = self.get_visible_tasks()
            for i, task in enumerate(visible_tasks):
                if task["id"] == self.tasks[self.editing_index]["id"]:
                    self.task_listbox.selection_set(i)
                    self.task_listbox.activate(i)
                    self.task_listbox.see(i)
                    break
                    
    def cancel_edit(self, event=None):
        if self.editing_index is None:
            return
            
        self._cleanup_edit()
        self.refresh_listbox()
        
    def _cleanup_edit(self):
        if self.edit_entry:
            try:
                self.edit_entry.destroy()
            except:
                pass
            self.edit_entry = None
            
        self.editing_index = None
        self.editing_visible_index = None
        
    def delete_task(self):
        self.cancel_edit()
        index, visible_index, task = self.get_selected_task_info()
        if task:
            preview = task["text"][:50] + ("..." if len(task["text"]) > 50 else "")
            if messagebox.askyesno(
                "确认删除",
                f"确定要删除此任务吗？\n\n\"{preview}\"\n\n此操作不可撤销。",
                icon=messagebox.WARNING
            ):
                del self.tasks[index]
                self.refresh_listbox()
                self.update_stats()
                
    def move_task_up(self):
        self.cancel_edit()
        index, visible_index, task = self.get_selected_task_info()
        if task and visible_index > 0:
            visible_tasks = self.get_visible_tasks()
            if visible_index < len(visible_tasks):
                task_to_move = visible_tasks[visible_index]
                task_above = visible_tasks[visible_index - 1]
                
                actual_move_idx = None
                actual_above_idx = None
                
                for i, t in enumerate(self.tasks):
                    if t["id"] == task_to_move["id"]:
                        actual_move_idx = i
                    if t["id"] == task_above["id"]:
                        actual_above_idx = i
                        
                if actual_move_idx is not None and actual_above_idx is not None:
                    moved_task = self.tasks.pop(actual_move_idx)
                    self.tasks.insert(actual_above_idx, moved_task)
                    
                    self.refresh_listbox()
                    
                    new_visible = self.get_visible_tasks()
                    for i, t in enumerate(new_visible):
                        if t["id"] == moved_task["id"]:
                            self.task_listbox.selection_set(i)
                            self.task_listbox.activate(i)
                            self.task_listbox.see(i)
                            break
                            
    def on_list_click(self, event):
        self.cancel_edit()
        return None
        
    def on_drag_motion(self, event):
        if self.current_filter != "all" or self.editing_index is not None:
            return
            
        try:
            current_index = self.task_listbox.nearest(event.y)
            selection = self.task_listbox.curselection()
            
            if selection and current_index != selection[0]:
                drag_idx = selection[0]
                visible_tasks = self.get_visible_tasks()
                
                if 0 <= drag_idx < len(visible_tasks) and 0 <= current_index < len(visible_tasks):
                    task_to_move = visible_tasks[drag_idx]
                    
                    actual_move_idx = None
                    for i, t in enumerate(self.tasks):
                        if t["id"] == task_to_move["id"]:
                            actual_move_idx = i
                            break
                            
                    if actual_move_idx is not None:
                        moved_task = self.tasks.pop(actual_move_idx)
                        
                        if current_index < drag_idx:
                            insert_pos = 0
                            target_task = visible_tasks[current_index]
                            for i, t in enumerate(self.tasks):
                                if t["id"] == target_task["id"]:
                                    insert_pos = i
                                    break
                        else:
                            insert_pos = len(self.tasks)
                            target_task = visible_tasks[current_index]
                            for i, t in enumerate(self.tasks):
                                if t["id"] == target_task["id"]:
                                    insert_pos = i + 1
                                    break
                                    
                        self.tasks.insert(insert_pos, moved_task)
                        
                        self.refresh_listbox()
                        
                        new_visible = self.get_visible_tasks()
                        for i, t in enumerate(new_visible):
                            if t["id"] == moved_task["id"]:
                                self.task_listbox.selection_set(i)
                                self.task_listbox.activate(i)
                                self.task_listbox.see(i)
                                break
        except Exception as e:
            pass
            
    def on_drag_release(self, event):
        pass
        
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
        self.cancel_edit()
        self.save_data()
        self.root.destroy()


if __name__ == "__main__":
    root = Tk()
    app = ModernTodoApp(root)
    root.mainloop()
