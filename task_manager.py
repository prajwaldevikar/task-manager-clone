"""
Task Manager Clone - Main Application
A comprehensive process monitoring and management tool.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
from collections import deque
from process_monitor import ProcessMonitor, ProcessInfo
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class TaskManagerApp:
    """Main application class for the Task Manager clone."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Task Manager Clone 2026")
        self.root.geometry("1200x800")

        # --- Color palette & base styling (modern, high-contrast) ---
        # Backgrounds
        self.bg_main = "#0f172a"        # dark slate
        self.bg_panel = "#111827"       # slightly lighter panel
        self.bg_card = "#020617"        # card / chart background
        self.bg_entry = "#020617"

        # Accents
        self.accent_primary = "#22c55e"  # emerald
        self.accent_secondary = "#38bdf8"  # sky
        self.accent_danger = "#ef4444"   # red

        # Text
        self.fg_primary = "#e5e7eb"     # light gray
        self.fg_muted = "#9ca3af"       # muted gray

        # Apply window background
        self.root.configure(bg=self.bg_main)

        # Initialize ttk style
        self.style = ttk.Style(self.root)
        # Use a built‑in theme as base (clam works well cross‑platform)
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        # Configure global styles
        self.style.configure(
            "Main.TFrame",
            background=self.bg_main,
        )
        self.style.configure(
            "Panel.TFrame",
            background=self.bg_panel,
        )
        self.style.configure(
            "Card.TLabelframe",
            background=self.bg_panel,
            foreground=self.fg_primary,
            bordercolor=self.accent_secondary,
            relief="ridge"
        )
        self.style.configure(
            "Card.TLabelframe.Label",
            background=self.bg_panel,
            foreground=self.accent_secondary,
            font=("Segoe UI", 10, "bold")
        )
        self.style.configure(
            "TLabel",
            background=self.bg_panel,
            foreground=self.fg_muted,
            font=("Segoe UI", 9)
        )
        self.style.configure(
            "Heading.TLabel",
            background=self.bg_panel,
            foreground=self.fg_primary,
            font=("Segoe UI", 10, "bold")
        )
        self.style.configure(
            "Badge.TLabel",
            background="#1e293b",
            foreground=self.accent_secondary,
            padding=(8, 4),
            font=("Segoe UI", 9, "bold"),
            bordercolor=self.accent_secondary,
            relief="ridge"
        )
        self.style.configure(
            "BadgePrimary.TLabel",
            background="#1f2937",
            foreground=self.accent_primary,
            padding=(8, 4),
            font=("Segoe UI", 9, "bold"),
            bordercolor=self.accent_primary,
            relief="ridge"
        )
        self.style.configure(
            "Accent.TButton",
            background=self.accent_primary,
            foreground="#020617",
            bordercolor=self.accent_primary,
            focusthickness=1,
            focuscolor=self.accent_secondary,
            padding=(10, 4),
            font=("Segoe UI", 9, "bold")
        )
        self.style.map(
            "Accent.TButton",
            background=[("active", "#16a34a")],
            foreground=[("disabled", "#6b7280")],
        )
        self.style.configure(
            "Danger.TButton",
            background=self.accent_danger,
            foreground="#020617",
            bordercolor=self.accent_danger,
            padding=(10, 4),
            font=("Segoe UI", 9, "bold")
        )
        self.style.map(
            "Danger.TButton",
            background=[("active", "#b91c1c")],
            foreground=[("disabled", "#6b7280")],
        )

        # Treeview styling
        self.style.configure(
            "Custom.Treeview",
            background=self.bg_card,
            fieldbackground=self.bg_card,
            foreground=self.fg_primary,
            rowheight=22,
            bordercolor=self.bg_panel,
            font=("Segoe UI", 9)
        )
        self.style.configure(
            "Custom.Treeview.Heading",
            background="#020617",
            foreground=self.fg_primary,
            relief="flat",
            font=("Segoe UI", 9, "bold")
        )
        self.style.map(
            "Custom.Treeview.Heading",
            background=[("active", self.accent_secondary)]
        )
        self.style.map(
            "Custom.Treeview",
            background=[("selected", "#1d4ed8")],
            foreground=[("selected", "#e5e7eb")]
        )

        # Entry & scrollbar styling
        self.style.configure(
            "TEntry",
            fieldbackground=self.bg_entry,
            foreground=self.fg_primary,
            bordercolor=self.accent_secondary,
            insertcolor=self.accent_secondary,
            padding=4
        )
        self.style.configure(
            "Vertical.TScrollbar",
            background=self.bg_panel,
            troughcolor=self.bg_card,
            bordercolor=self.bg_panel,
            arrowcolor=self.fg_muted,
        )
        self.style.configure(
            "Horizontal.TScrollbar",
            background=self.bg_panel,
            troughcolor=self.bg_card,
            bordercolor=self.bg_panel,
            arrowcolor=self.fg_muted,
        )

        # Initialize process monitor
        self.monitor = ProcessMonitor()
        
        # Data storage
        self.processes = []
        self.filtered_processes = []
        self.system_metrics_history = {
            'cpu': deque(maxlen=60),  # Store last 60 data points
            'memory': deque(maxlen=60),
            'time': deque(maxlen=60)
        }
        # Per-process history for charts & behavior profiling
        self.process_history = {}
        # Adaptive behavior profiling & recommendations
        self.behavior_profiles = {}  # pid -> dict with behavior_tag, stats
        self.recommendations = []    # latest intelligent recommendations
        self.policy_mode = tk.StringVar(value="Balanced")
        self.chart_mode = "system"  # "system" or "process"
        self.selected_pid = None

        # Chart sizing (larger default charts)
        self.chart_scale = 1.0
        # Portrait-ish ratio so charts look more vertical (taller than wide)
        self.base_chart_figsize = (5, 6)
        
        # Alert thresholds
        self.cpu_alert_threshold = 80.0
        self.memory_alert_threshold = 80.0
        self.alerted_processes = set()
        
        # Threading control
        self.update_thread = None
        self.running = True
        
        # Build UI
        self.create_widgets()
        
        # Start auto-update
        self.start_updates()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):
        """Create and arrange all UI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10", style="Main.TFrame")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=0)
        main_frame.rowconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=0)

        # Header / hero area
        header_frame = ttk.Frame(main_frame, style="Panel.TFrame", padding=(10, 10))
        header_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        header_frame.columnconfigure(0, weight=1)
        header_frame.columnconfigure(1, weight=1)
        header_frame.columnconfigure(2, weight=1)

        title_block = ttk.Frame(header_frame, style="Panel.TFrame")
        title_block.grid(row=0, column=0, sticky=tk.W)
        ttk.Label(title_block, text="Task Manager 2026", style="Heading.TLabel", font=("Segoe UI", 14, "bold")).pack(anchor=tk.W)
        ttk.Label(title_block, text="Modern, real-time process control with live charts & alerts", style="TLabel").pack(anchor=tk.W, pady=(2, 0))

        badge_block = ttk.Frame(header_frame, style="Panel.TFrame")
        badge_block.grid(row=0, column=1, sticky=tk.W, padx=(20, 0))
        ttk.Label(badge_block, text="Live Refresh: 2s", style="Badge.TLabel").pack(side=tk.LEFT, padx=4)
        ttk.Label(badge_block, text="Adaptive Engine", style="BadgePrimary.TLabel").pack(side=tk.LEFT, padx=4)

        stats_block = ttk.Frame(header_frame, style="Panel.TFrame")
        stats_block.grid(row=0, column=2, sticky=tk.E)
        self.quick_stats = {}
        for label_text in ["Processes", "CPU Avg", "Memory"]:
            card = ttk.Frame(stats_block, style="Panel.TFrame")
            card.pack(side=tk.LEFT, padx=6)
            title = ttk.Label(card, text=label_text, style="TLabel")
            title.pack(anchor=tk.E)
            value = ttk.Label(card, text="--", style="Heading.TLabel", font=("Segoe UI", 12, "bold"))
            value.pack(anchor=tk.E)
            self.quick_stats[label_text] = value
        
        # Left panel - Process list
        left_panel = ttk.Frame(main_frame, style="Panel.TFrame")
        left_panel.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        left_panel.columnconfigure(0, weight=1)
        left_panel.rowconfigure(1, weight=1)
        
        # Search and controls frame
        controls_frame = ttk.Frame(left_panel, style="Panel.TFrame")
        controls_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        controls_frame.columnconfigure(1, weight=1)
        
        # Search bar
        ttk.Label(controls_frame, text="Search:", style="Heading.TLabel").grid(row=0, column=0, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search_change)
        search_entry = ttk.Entry(controls_frame, textvariable=self.search_var, width=30)
        search_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # Buttons
        button_frame = ttk.Frame(controls_frame, style="Panel.TFrame")
        button_frame.grid(row=0, column=2)
        
        refresh_btn = ttk.Button(button_frame, text="Refresh", command=self.refresh_processes, style="Accent.TButton")
        refresh_btn.pack(side=tk.LEFT, padx=2)
        
        kill_btn = ttk.Button(button_frame, text="End Task", command=self.kill_selected_process, style="Danger.TButton")
        kill_btn.pack(side=tk.LEFT, padx=2)
        
        kill_force_btn = ttk.Button(button_frame, text="Force End", command=self.force_kill_selected_process, style="Danger.TButton")
        kill_force_btn.pack(side=tk.LEFT, padx=2)
        
        # Process list treeview
        tree_frame = ttk.Frame(left_panel, style="Panel.TFrame")
        tree_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        
        # Create treeview with scrollbars
        scrollbar_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, style="Vertical.TScrollbar")
        scrollbar_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, style="Horizontal.TScrollbar")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=("PID", "Name", "CPU%", "Memory%", "Memory (MB)", "Status", "Behavior"),
            show="headings",
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set,
            style="Custom.Treeview"
        )
        
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        # Configure columns
        self.tree.heading("PID", text="PID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("CPU%", text="CPU %")
        self.tree.heading("Memory%", text="Memory %")
        self.tree.heading("Memory (MB)", text="Memory (MB)")
        self.tree.heading("Status", text="Status")
        self.tree.heading("Behavior", text="Behavior")
        
        self.tree.column("PID", width=80, anchor=tk.CENTER)
        self.tree.column("Name", width=200, anchor=tk.W)
        self.tree.column("CPU%", width=100, anchor=tk.E)
        self.tree.column("Memory%", width=100, anchor=tk.E)
        self.tree.column("Memory (MB)", width=120, anchor=tk.E)
        self.tree.column("Status", width=100, anchor=tk.CENTER)
        self.tree.column("Behavior", width=120, anchor=tk.W)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        scrollbar_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        # When a process is selected, update details & charts
        self.tree.bind("<<TreeviewSelect>>", self.on_process_selected)
        
        # Right panel - Charts and system info
        right_panel = ttk.Frame(main_frame, style="Panel.TFrame")
        right_panel.grid(row=1, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(10, 0))
        right_panel.columnconfigure(0, weight=1)
        right_panel.rowconfigure(0, weight=0)
        right_panel.rowconfigure(1, weight=0)
        # Give extra weight to chart rows so they appear larger
        right_panel.rowconfigure(2, weight=3)
        right_panel.rowconfigure(3, weight=3)

        # Selected process info frame
        selected_frame = ttk.LabelFrame(right_panel, text="Selected Process", padding="10", style="Card.TLabelframe")
        selected_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        selected_frame.columnconfigure(1, weight=1)

        self.selected_proc_labels = {}
        sel_fields = ["Name", "PID", "Status", "CPU %", "Memory %", "Memory (MB)", "Behavior"]
        for i, field in enumerate(sel_fields):
            ttk.Label(selected_frame, text=f"{field}:", style="TLabel").grid(row=i, column=0, sticky=tk.W, pady=2)
            label = ttk.Label(selected_frame, text="--", style="Heading.TLabel")
            label.grid(row=i, column=1, sticky=tk.W, padx=(10, 0))
            self.selected_proc_labels[field] = label

        # System info frame
        info_frame = ttk.LabelFrame(right_panel, text="System Information", padding="10", style="Card.TLabelframe")
        info_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        info_frame.columnconfigure(1, weight=1)
        
        self.system_info_labels = {}
        metrics = ['CPU', 'Memory', 'Total Memory', 'Used Memory', 'Available Memory']
        for i, metric in enumerate(metrics):
            ttk.Label(info_frame, text=f"{metric}:", style="TLabel").grid(row=i, column=0, sticky=tk.W, pady=2)
            label = ttk.Label(info_frame, text="N/A", style="Heading.TLabel")
            label.grid(row=i, column=1, sticky=tk.W, padx=(10, 0))
            self.system_info_labels[metric] = label
        
        # --- Usage charts (CPU + Memory) ---
        cpu_frame = ttk.LabelFrame(right_panel, text="CPU Usage Chart", padding="5", style="Card.TLabelframe")
        cpu_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        cpu_frame.columnconfigure(0, weight=1)
        cpu_frame.rowconfigure(0, weight=1)

        memory_frame = ttk.LabelFrame(right_panel, text="Memory Usage Chart", padding="5", style="Card.TLabelframe")
        memory_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        memory_frame.columnconfigure(0, weight=1)
        memory_frame.rowconfigure(0, weight=1)

        self.cpu_fig, self.cpu_ax, self.cpu_line, self.cpu_canvas = self._build_usage_chart(
            parent=cpu_frame,
            title="CPU Usage (System)",
            ylabel="CPU (%)",
            line_color=self.accent_secondary,
        )
        self.memory_fig, self.memory_ax, self.memory_line, self.memory_canvas = self._build_usage_chart(
            parent=memory_frame,
            title="Memory Usage (System)",
            ylabel="Memory (%)",
            line_color=self.accent_primary,
        )
        
        # Bottom panel - Alerts, policy mode, scheduler simulation, and recommendations
        bottom_frame = ttk.Frame(main_frame, style="Panel.TFrame")
        bottom_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        bottom_frame.columnconfigure(0, weight=1)
        bottom_frame.rowconfigure(1, weight=1)

        # Top row: policy mode selector
        policy_frame = ttk.Frame(bottom_frame, style="Panel.TFrame")
        policy_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 6))
        ttk.Label(policy_frame, text="Adaptive Policy Mode:", style="Heading.TLabel").pack(side=tk.LEFT, padx=(0, 6))
        policy_combo = ttk.Combobox(
            policy_frame,
            textvariable=self.policy_mode,
            values=["Performance", "Balanced", "Power-Saving"],
            state="readonly",
            width=15
        )
        policy_combo.pack(side=tk.LEFT)

        # Notebook for alerts, scheduler simulation, and recommendations
        bottom_notebook = ttk.Notebook(bottom_frame)
        bottom_notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Alerts tab
        alerts_tab = ttk.Frame(bottom_notebook, style="Panel.TFrame")
        alerts_tab.columnconfigure(0, weight=1)
        alerts_tab.rowconfigure(0, weight=1)
        bottom_notebook.add(alerts_tab, text="Resource Alerts")

        self.alerts_text = scrolledtext.ScrolledText(
            alerts_tab,
            height=5,
            wrap=tk.WORD,
            bg=self.bg_card,
            fg=self.fg_primary,
            insertbackground=self.accent_secondary,
            relief="flat"
        )
        self.alerts_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.alerts_text.config(state=tk.DISABLED)

        # Scheduler simulation tab
        sched_tab = ttk.Frame(bottom_notebook, style="Panel.TFrame")
        sched_tab.columnconfigure(0, weight=1)
        sched_tab.rowconfigure(1, weight=1)
        bottom_notebook.add(sched_tab, text="What-If Scheduler")

        sched_controls = ttk.Frame(sched_tab, style="Panel.TFrame")
        sched_controls.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(4, 4))
        ttk.Label(sched_controls, text="Algorithm:", style="Heading.TLabel").pack(side=tk.LEFT, padx=(0, 4))
        self.scheduler_algo = tk.StringVar(value="FCFS")
        algo_combo = ttk.Combobox(
            sched_controls,
            textvariable=self.scheduler_algo,
            values=["FCFS", "SJF", "Priority", "Round Robin"],
            state="readonly",
            width=12
        )
        algo_combo.pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            sched_controls,
            text="Simulate",
            style="Accent.TButton",
            command=self.run_scheduler_simulation
        ).pack(side=tk.LEFT)

        self.sched_result = scrolledtext.ScrolledText(
            sched_tab,
            height=6,
            wrap=tk.WORD,
            bg=self.bg_card,
            fg=self.fg_primary,
            insertbackground=self.accent_secondary,
            relief="flat"
        )
        self.sched_result.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.sched_result.config(state=tk.DISABLED)

        # Recommendations tab
        rec_tab = ttk.Frame(bottom_notebook, style="Panel.TFrame")
        rec_tab.columnconfigure(0, weight=1)
        rec_tab.rowconfigure(0, weight=1)
        bottom_notebook.add(rec_tab, text="Intelligent Recommendations")

        self.recommendations_text = scrolledtext.ScrolledText(
            rec_tab,
            height=5,
            wrap=tk.WORD,
            bg=self.bg_card,
            fg=self.fg_primary,
            insertbackground=self.accent_secondary,
            relief="flat"
        )
        self.recommendations_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.recommendations_text.config(state=tk.DISABLED)
    
    def on_search_change(self, *args):
        """Handle search box changes."""
        self.update_process_list()
    
    def refresh_processes(self):
        """Manually refresh the process list."""
        self.update_process_list()
    
    def update_process_list(self):
        """Update the process list in the treeview."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get search term
        search_term = self.search_var.get().strip()
        
        # Filter processes
        if search_term:
            display_processes = self.monitor.filter_processes(self.processes, search_term)
        else:
            display_processes = self.processes
        
        # Sort by CPU usage (descending)
        display_processes.sort(key=lambda x: x.cpu_percent, reverse=True)
        
        # Insert into treeview with striping
        for idx, proc in enumerate(display_processes):
            # Color code high CPU/memory processes
            tags = ['odd' if idx % 2 else 'even']
            if proc.cpu_percent > self.cpu_alert_threshold:
                tags.append('high_cpu')
            if proc.memory_percent > self.memory_alert_threshold:
                tags.append('high_memory')
            
            # Behavior profiling tag
            behavior_tag = self.behavior_profiles.get(proc.pid, {}).get("behavior_tag", "Profiling...")

            self.tree.insert(
                "",
                tk.END,
                values=(
                    proc.pid,
                    proc.name,
                    f"{proc.cpu_percent:.2f}",
                    f"{proc.memory_percent:.2f}",
                    f"{proc.memory_mb:.2f}",
                    proc.status,
                    behavior_tag
                ),
                tags=tags
            )
        
        # Configure tag colors
        self.tree.tag_configure('odd', background="#0b1220")
        self.tree.tag_configure('even', background="#0d1423")
        self.tree.tag_configure('high_cpu', background="#7f1d1d", foreground="#fca5a5")
        self.tree.tag_configure('high_memory', background="#0b3954", foreground="#93c5fd")
        
        # Update status bar or process count
        self.root.title(f"Task Manager Clone 2026 - {len(display_processes)} processes")
    
    def update_system_info(self):
        """Update system information display."""
        metrics = self.monitor.get_system_metrics()
        
        self.system_info_labels['CPU'].config(text=f"{metrics['cpu_percent']:.2f}%")
        self.system_info_labels['Memory'].config(text=f"{metrics['memory_percent']:.2f}%")
        self.system_info_labels['Total Memory'].config(text=f"{metrics['memory_total_gb']:.2f} GB")
        self.system_info_labels['Used Memory'].config(text=f"{metrics['memory_used_gb']:.2f} GB")
        self.system_info_labels['Available Memory'].config(text=f"{metrics['memory_available_gb']:.2f} GB")

        # Header quick stats
        self.update_header_stats(
            process_count=len(self.processes),
            cpu=metrics['cpu_percent'],
            memory=metrics['memory_percent']
        )
        
        # Update charts
        current_time = time.time()
        self.system_metrics_history['cpu'].append(metrics['cpu_percent'])
        self.system_metrics_history['memory'].append(metrics['memory_percent'])
        self.system_metrics_history['time'].append(current_time)
        # Refresh charts (system or selected process mode)
        self.refresh_charts()
    
    def check_alerts(self):
        """Check for resource alerts, predictive overload, and update alerts & recommendations."""
        alerts = []
        recommendations = []

        # Run behavior profiling first so tags & stats are fresh
        self.profile_process_behaviors()

        # Predictive thresholds in next N seconds (simple linear trend)
        prediction_horizon = 10  # seconds

        # System-wide prediction
        sys_pred_cpu = None
        sys_pred_mem = None
        if len(self.system_metrics_history["time"]) >= 2:
            times = list(self.system_metrics_history["time"])
            base_t = times[0]
            xs = [t - base_t for t in times]
            ys_cpu = list(self.system_metrics_history["cpu"])
            ys_mem = list(self.system_metrics_history["memory"])
            sys_pred_cpu = self._linear_predict(xs, ys_cpu, xs[-1] + prediction_horizon)
            sys_pred_mem = self._linear_predict(xs, ys_mem, xs[-1] + prediction_horizon)

        # Instantaneous alerts and per-process prediction
        for proc in self.processes:
            alert_key = f"{proc.pid}_{proc.name}"
            hist = self.process_history.get(proc.pid)

            # Instant alerts
            if proc.cpu_percent > self.cpu_alert_threshold:
                if alert_key not in self.alerted_processes:
                    alerts.append(f"⚠️ High CPU: {proc.name} (PID: {proc.pid}) - {proc.cpu_percent:.2f}%")
                    self.alerted_processes.add(alert_key)
            elif proc.memory_percent > self.memory_alert_threshold:
                if alert_key not in self.alerted_processes:
                    alerts.append(f"⚠️ High Memory: {proc.name} (PID: {proc.pid}) - {proc.memory_percent:.2f}%")
                    self.alerted_processes.add(alert_key)
            else:
                # Remove from alerted if below threshold
                self.alerted_processes.discard(alert_key)

            # Predictive per-process CPU / memory
            if hist and len(hist["time"]) >= 2:
                t_series = list(hist["time"])
                base_t = t_series[0]
                xs = [t - base_t for t in t_series]
                cpu_series = list(hist["cpu"])
                mem_series = list(hist["memory"])
                pred_t = xs[-1] + prediction_horizon
                pred_cpu = self._linear_predict(xs, cpu_series, pred_t)
                pred_mem = self._linear_predict(xs, mem_series, pred_t)

                behavior_tag = self.behavior_profiles.get(proc.pid, {}).get("behavior_tag", "Unknown")

                if pred_cpu is not None and pred_cpu > self.cpu_alert_threshold:
                    alerts.append(
                        f"⏱ Predictive CPU overload: {proc.name} (PID: {proc.pid}) "
                        f"is likely to exceed {self.cpu_alert_threshold:.0f}% CPU in the next {prediction_horizon}s."
                    )
                    recommendations.append(
                        f"Process {proc.name} (PID: {proc.pid}) [{behavior_tag}] is predicted CPU-heavy. "
                        f"Consider lowering its priority or terminating if non-critical."
                    )
                    self._maybe_apply_corrective_action(proc, reason="cpu_predict")

                if pred_mem is not None and pred_mem > self.memory_alert_threshold:
                    alerts.append(
                        f"⏱ Predictive Memory overload: {proc.name} (PID: {proc.pid}) "
                        f"is likely to exceed {self.memory_alert_threshold:.0f}% memory in the next {prediction_horizon}s."
                    )
                    recommendations.append(
                        f"Process {proc.name} (PID: {proc.pid}) [{behavior_tag}] is growing in memory. "
                        f"Saving work and terminating it may free resources."
                    )
                    self._maybe_apply_corrective_action(proc, reason="mem_predict")

        # System-level prediction messages
        if sys_pred_cpu is not None and sys_pred_cpu > self.cpu_alert_threshold:
            alerts.append(
                f"⏱ System CPU is predicted to exceed {self.cpu_alert_threshold:.0f}% "
                f"in the next {prediction_horizon}s."
            )
        if sys_pred_mem is not None and sys_pred_mem > self.memory_alert_threshold:
            alerts.append(
                f"⏱ System memory is predicted to exceed {self.memory_alert_threshold:.0f}% "
                f"in the next {prediction_horizon}s."
            )

        # Starvation-style recommendation: very low CPU processes while a few are dominant
        if self.processes:
            high_cpu = [p for p in self.processes if p.cpu_percent > 30.0]
            low_cpu = [p for p in self.processes if p.cpu_percent < 1.0]
            if len(high_cpu) >= 2 and len(low_cpu) >= 3:
                names = ", ".join(p.name for p in high_cpu[:3])
                recommendations.append(
                    f"Some processes may be starving: high CPU usage by [{names}] "
                    f"is leaving little CPU time for many background processes."
                )

        # Store and render recommendations
        self.recommendations = recommendations
        self._render_alerts(alerts)
        self._render_recommendations(recommendations)

    def _render_alerts(self, alerts):
        """Render alerts list in the alerts text widget."""
        self.alerts_text.config(state=tk.NORMAL)
        self.alerts_text.delete(1.0, tk.END)
        if alerts:
            self.alerts_text.insert(tk.END, "\n".join(alerts))
        else:
            self.alerts_text.insert(tk.END, "No active alerts or predictions.")
        self.alerts_text.config(state=tk.DISABLED)

    def _render_recommendations(self, recommendations):
        """Render intelligent recommendations in the recommendations widget."""
        if not hasattr(self, "recommendations_text"):
            return
        self.recommendations_text.config(state=tk.NORMAL)
        self.recommendations_text.delete(1.0, tk.END)
        if recommendations:
            self.recommendations_text.insert(tk.END, "\n".join(f"• {r}" for r in recommendations))
        else:
            self.recommendations_text.insert(tk.END, "No special recommendations. System appears balanced.")
        self.recommendations_text.config(state=tk.DISABLED)

    def _linear_predict(self, xs, ys, target_x):
        """Simple linear regression y = a*x + b, predict at target_x."""
        if len(xs) < 2 or len(xs) != len(ys):
            return None
        n = len(xs)
        mean_x = sum(xs) / n
        mean_y = sum(ys) / n
        num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
        den = sum((x - mean_x) ** 2 for x in xs)
        if den == 0:
            return None
        a = num / den
        b = mean_y - a * mean_x
        return a * target_x + b

    def profile_process_behaviors(self):
        """
        Analyze per-process history and assign behavior tags such as:
        CPU-bound, Memory-hungry, Background idle, Burst-based.
        """
        for pid, hist in self.process_history.items():
            cpu_vals = list(hist["cpu"])
            mem_vals = list(hist["memory"])
            if len(cpu_vals) < 5:
                continue  # Not enough history yet

            avg_cpu = sum(cpu_vals) / len(cpu_vals)
            avg_mem = sum(mem_vals) / len(mem_vals)

            # Simple variance to detect bursts
            mean_cpu = avg_cpu
            cpu_var = sum((v - mean_cpu) ** 2 for v in cpu_vals) / len(cpu_vals)

            # Approximate memory growth as last - first
            mem_growth = mem_vals[-1] - mem_vals[0]

            if avg_cpu > 40.0 and cpu_var < 100.0:
                tag = "CPU-bound"
            elif avg_mem > 40.0 or mem_growth > 10.0:
                tag = "Memory-hungry"
            elif avg_cpu < 2.0 and avg_mem < 5.0:
                tag = "Background idle"
            elif cpu_var >= 100.0:
                tag = "Burst-based"
            else:
                tag = "Mixed"

            self.behavior_profiles[pid] = {
                "behavior_tag": tag,
                "avg_cpu": avg_cpu,
                "avg_mem": avg_mem,
                "cpu_var": cpu_var,
                "mem_growth": mem_growth,
                "name": hist.get("name", ""),
            }

    def _maybe_apply_corrective_action(self, proc, reason: str):
        """
        Depending on policy mode, automatically or logically apply corrective actions.
        We do not change the OS scheduler, but can terminate non-critical processes.
        """
        mode = self.policy_mode.get() if hasattr(self, "policy_mode") else "Balanced"

        # Define a simple heuristic of "critical" processes we do not touch automatically.
        critical_keywords = ["system", "idle", "service", "init"]
        name_lower = (proc.name or "").lower()
        is_critical = any(k in name_lower for k in critical_keywords)

        if mode == "Balanced":
            # Only suggest; no automatic action
            return

        if mode == "Power-Saving":
            # More aggressive on background / memory-hungry tasks
            behavior_tag = self.behavior_profiles.get(proc.pid, {}).get("behavior_tag", "")
            if not is_critical and behavior_tag in ("Background idle", "Memory-hungry"):
                # Graceful termination attempt
                self.monitor.kill_process(proc.pid, force=False)

        if mode == "Performance":
            # Protect responsiveness by killing heavy offenders that are not critical
            if not is_critical:
                self.monitor.kill_process(proc.pid, force=False)

    def on_process_selected(self, event):
        """Handle selection of a process in the treeview."""
        selected = self.tree.selection()
        if not selected:
            # Back to system mode
            self.selected_pid = None
            self.chart_mode = "system"
            self.update_selected_process_details(None)
            self.refresh_charts()
            return

        item = self.tree.item(selected[0])
        try:
            pid = int(item["values"][0])
        except (IndexError, ValueError):
            return

        self.selected_pid = pid
        self.chart_mode = "process"

        # Find full ProcessInfo for more details
        proc_info = None
        for p in self.processes:
            if p.pid == pid:
                proc_info = p
                break

        self.update_selected_process_details(proc_info)
        self.refresh_charts()

    def update_selected_process_details(self, proc):
        """Update the selected process details panel."""
        if not hasattr(self, "selected_proc_labels"):
            return

        if proc is None:
            # Clear values
            for key, lbl in self.selected_proc_labels.items():
                lbl.config(text="--")
            return

        # Behavior tag from profiler
        behavior_tag = self.behavior_profiles.get(proc.pid, {}).get("behavior_tag", "Profiling...")

        values = {
            "Name": proc.name,
            "PID": str(proc.pid),
            "Status": proc.status,
            "CPU %": f"{proc.cpu_percent:.2f}%",
            "Memory %": f"{proc.memory_percent:.2f}%",
            "Memory (MB)": f"{proc.memory_mb:.2f}",
            "Behavior": behavior_tag,
        }

        for key, lbl in self.selected_proc_labels.items():
            lbl.config(text=values.get(key, "--"))

    def update_header_stats(self, process_count: int, cpu: float, memory: float):
        """Update the hero stats chips."""
        if not hasattr(self, "quick_stats"):
            return
        if "Processes" in self.quick_stats:
            self.quick_stats["Processes"].config(text=f"{process_count}")
        if "CPU Avg" in self.quick_stats:
            self.quick_stats["CPU Avg"].config(text=f"{cpu:.1f}%")
        if "Memory" in self.quick_stats:
            self.quick_stats["Memory"].config(text=f"{memory:.1f}%")

    def refresh_charts(self):
        """Redraw charts based on current mode (system vs selected process)."""
        # System-wide charts
        if self.chart_mode == "system" or not self.selected_pid:
            self._plot_usage_series(
                mode_title="System",
                times=list(self.system_metrics_history.get("time", [])),
                cpu_vals=list(self.system_metrics_history.get("cpu", [])),
                mem_vals=list(self.system_metrics_history.get("memory", [])),
            )
            return

        # Per-process charts
        hist = self.process_history.get(self.selected_pid)
        if not hist:
            self._plot_usage_series(mode_title="Process", times=[], cpu_vals=[], mem_vals=[])
            return

        self._plot_usage_series(
            mode_title=f"PID {self.selected_pid}",
            times=list(hist.get("time", [])),
            cpu_vals=list(hist.get("cpu", [])),
            mem_vals=list(hist.get("memory", [])),
        )

    def _build_usage_chart(self, parent, title: str, ylabel: str, line_color: str):
        """
        Create a styled matplotlib line chart embedded in Tkinter.
        Returns (fig, ax, line, canvas).
        """
        container = ttk.Frame(parent, style="Panel.TFrame")
        container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        fig = Figure(figsize=self._scaled_figsize(), dpi=100, facecolor=self.bg_card)
        ax = fig.add_subplot(111)
        ax.set_facecolor(self.bg_card)
        ax.set_ylim(0, 100)
        ax.set_xlim(0, 60)
        ax.set_title(title, color=self.fg_primary)
        ax.set_ylabel(ylabel, color=self.fg_muted)
        ax.set_xlabel("Time (seconds)", color=self.fg_muted)
        ax.tick_params(colors=self.fg_muted)
        ax.grid(color="#1f2937", linestyle="--", linewidth=0.5)

        # Make axes spines match the dark theme a bit better
        for spine in ax.spines.values():
            spine.set_color("#1f2937")

        (line,) = ax.plot([], [], color=line_color, linewidth=2)
        canvas = FigureCanvasTkAgg(fig, container)
        canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        canvas.draw()
        return fig, ax, line, canvas

    def _plot_usage_series(self, mode_title: str, times, cpu_vals, mem_vals):
        """Plot CPU/memory series with safe defaults and consistent titles."""
        # Normalize time to start at zero
        if times:
            base = times[0]
            xs = [t - base for t in times]
        else:
            xs = []

        # CPU
        self.cpu_line.set_data(xs, cpu_vals)
        self.cpu_ax.set_title(f"CPU Usage ({mode_title})", color=self.fg_primary)
        self.cpu_ax.set_xlim(0, max(60, (max(xs) if xs else 0)))
        self.cpu_canvas.draw_idle()

        # Memory
        self.memory_line.set_data(xs, mem_vals)
        self.memory_ax.set_title(f"Memory Usage ({mode_title})", color=self.fg_primary)
        self.memory_ax.set_xlim(0, max(60, (max(xs) if xs else 0)))
        self.memory_canvas.draw_idle()

    def _scaled_figsize(self):
        """Return the current figsize (inches) after applying chart_scale."""
        w, h = self.base_chart_figsize
        return (w * self.chart_scale, h * self.chart_scale)

    def change_chart_scale(self, delta: float):
        """
        Increase or decrease chart size (zoom) safely.
        This updates both CPU and Memory matplotlib figures.
        """
        new_scale = self.chart_scale + float(delta)
        # Clamp to prevent absurd sizes
        new_scale = max(0.6, min(1.8, new_scale))
        if abs(new_scale - self.chart_scale) < 1e-9:
            return
        self.chart_scale = new_scale

        # Resize figures and redraw
        if hasattr(self, "cpu_fig") and hasattr(self, "cpu_canvas"):
            self.cpu_fig.set_size_inches(*self._scaled_figsize(), forward=True)
            self.cpu_canvas.draw()
        if hasattr(self, "memory_fig") and hasattr(self, "memory_canvas"):
            self.memory_fig.set_size_inches(*self._scaled_figsize(), forward=True)
            self.memory_canvas.draw()

    def run_scheduler_simulation(self):
        """
        Simulate classic CPU scheduling algorithms (FCFS, SJF, Priority, Round Robin)
        using current process snapshot. This never touches the real OS scheduler.
        """
        algo = self.scheduler_algo.get() if hasattr(self, "scheduler_algo") else "FCFS"
        # Build a lightweight job list from current processes
        jobs = []
        for proc in self.processes:
            hist = self.process_history.get(proc.pid)
            cpu_vals = list(hist["cpu"]) if hist else []
            avg_cpu = sum(cpu_vals) / len(cpu_vals) if cpu_vals else proc.cpu_percent
            # Derive a pseudo burst time: higher CPU -> shorter remaining burst for illustration
            burst = max(1.0, 100.0 - avg_cpu)
            # Priority: lower is better. Use memory percentage as a rough inverse priority.
            priority = max(1, int(100 - proc.memory_percent))
            jobs.append(
                {
                    "pid": proc.pid,
                    "name": proc.name,
                    "burst": burst,
                    "priority": priority,
                }
            )

        if not jobs:
            self._render_sched_result("No processes available for simulation.")
            return

        if algo == "FCFS":
            schedule, avg_wait, avg_turn = self._simulate_fcfs(jobs)
        elif algo == "SJF":
            schedule, avg_wait, avg_turn = self._simulate_sjf(jobs)
        elif algo == "Priority":
            schedule, avg_wait, avg_turn = self._simulate_priority(jobs)
        else:
            schedule, avg_wait, avg_turn = self._simulate_rr(jobs, quantum=20.0)

        lines = [
            f"Algorithm: {algo}",
            "",
            "Order (PID - Name - Start -> Finish):",
        ]
        for entry in schedule:
            lines.append(
                f"{entry['pid']} - {entry['name']} : {entry['start']:.1f} -> {entry['finish']:.1f}"
            )
        lines.append("")
        lines.append(f"Average waiting time: {avg_wait:.1f} units")
        lines.append(f"Average turnaround time: {avg_turn:.1f} units")

        self._render_sched_result("\n".join(lines))

    def _render_sched_result(self, text: str):
        """Helper to render scheduler simulation output."""
        if not hasattr(self, "sched_result"):
            return
        self.sched_result.config(state=tk.NORMAL)
        self.sched_result.delete(1.0, tk.END)
        self.sched_result.insert(tk.END, text)
        self.sched_result.config(state=tk.DISABLED)

    def _simulate_fcfs(self, jobs):
        """First-Come First-Served: here just keep current order."""
        time_cursor = 0.0
        schedule = []
        waiting_times = []
        turnaround_times = []
        for job in jobs:
            start = time_cursor
            finish = start + job["burst"]
            waiting_times.append(start)
            turnaround_times.append(finish)
            schedule.append(
                {"pid": job["pid"], "name": job["name"], "start": start, "finish": finish}
            )
            time_cursor = finish
        avg_wait = sum(waiting_times) / len(waiting_times)
        avg_turn = sum(turnaround_times) / len(turnaround_times)
        return schedule, avg_wait, avg_turn

    def _simulate_sjf(self, jobs):
        """Shortest Job First based on pseudo burst time."""
        sorted_jobs = sorted(jobs, key=lambda j: j["burst"])
        return self._simulate_fcfs(sorted_jobs)

    def _simulate_priority(self, jobs):
        """Non-preemptive priority scheduling (lower priority value is better)."""
        sorted_jobs = sorted(jobs, key=lambda j: j["priority"])
        return self._simulate_fcfs(sorted_jobs)

    def _simulate_rr(self, jobs, quantum=20.0):
        """Round Robin with fixed quantum on pseudo burst time."""
        time_cursor = 0.0
        queue = [
            {
                "pid": j["pid"],
                "name": j["name"],
                "remaining": j["burst"],
                "arrival": 0.0,
            }
            for j in jobs
        ]
        schedule = []
        waiting = {j["pid"]: 0.0 for j in jobs}
        started = {j["pid"]: None for j in jobs}
        finished_time = {}

        while queue:
            job = queue.pop(0)
            pid = job["pid"]
            if started[pid] is None:
                started[pid] = time_cursor
            run_time = min(quantum, job["remaining"])
            start = time_cursor
            finish = start + run_time
            schedule.append({"pid": pid, "name": job["name"], "start": start, "finish": finish})
            job["remaining"] -= run_time
            time_cursor = finish
            if job["remaining"] > 0:
                queue.append(job)
            else:
                finished_time[pid] = finish

        # Compute waiting and turnaround times
        waiting_times = []
        turnaround_times = []
        for j in jobs:
            pid = j["pid"]
            turn = finished_time.get(pid, 0.0)
            wait = turn - j["burst"]
            waiting_times.append(wait)
            turnaround_times.append(turn)

        avg_wait = sum(waiting_times) / len(waiting_times)
        avg_turn = sum(turnaround_times) / len(turnaround_times)
        return schedule, avg_wait, avg_turn
    
    def kill_selected_process(self):
        """Terminate the selected process."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a process to terminate.")
            return
        
        item = self.tree.item(selected[0])
        pid = int(item['values'][0])
        name = item['values'][1]
        
        if messagebox.askyesno("Confirm Termination", f"Terminate process '{name}' (PID: {pid})?"):
            if self.monitor.kill_process(pid, force=False):
                messagebox.showinfo("Success", f"Process '{name}' terminated successfully.")
                self.refresh_processes()
            else:
                messagebox.showerror("Error", f"Failed to terminate process '{name}'. It may require administrator privileges.")
    
    def force_kill_selected_process(self):
        """Force kill the selected process."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a process to force kill.")
            return
        
        item = self.tree.item(selected[0])
        pid = int(item['values'][0])
        name = item['values'][1]
        
        if messagebox.askyesno("Confirm Force Kill", f"Force kill process '{name}' (PID: {pid})?\n\nWarning: This may cause data loss!"):
            if self.monitor.kill_process(pid, force=True):
                messagebox.showinfo("Success", f"Process '{name}' force killed successfully.")
                self.refresh_processes()
            else:
                messagebox.showerror("Error", f"Failed to force kill process '{name}'. It may require administrator privileges.")
    
    def update_loop(self):
        """Background thread loop for updating process information."""
        while self.running:
            try:
                # Fetch processes
                self.processes = self.monitor.get_all_processes()

                # Update per-process history for charts
                now = time.time()
                current_pids = set()
                for proc in self.processes:
                    current_pids.add(proc.pid)
                    hist = self.process_history.setdefault(
                        proc.pid,
                        {
                            "cpu": deque(maxlen=60),
                            "memory": deque(maxlen=60),
                            "time": deque(maxlen=60),
                            "name": proc.name,
                        },
                    )
                    hist["cpu"].append(proc.cpu_percent)
                    hist["memory"].append(proc.memory_percent)
                    hist["time"].append(now)

                # Prune history for processes that are gone
                for pid in list(self.process_history.keys()):
                    if pid not in current_pids:
                        del self.process_history[pid]
                
                # Update UI in main thread
                self.root.after(0, self.update_process_list)
                self.root.after(0, self.update_system_info)
                self.root.after(0, self.check_alerts)
                
                # Wait before next update
                time.sleep(2)  # Update every 2 seconds
                
            except Exception as e:
                print(f"Error in update loop: {e}")
                time.sleep(2)
    
    def start_updates(self):
        """Start the background update thread."""
        self.running = True
        self.update_thread = threading.Thread(target=self.update_loop, daemon=True)
        self.update_thread.start()
    
    def on_closing(self):
        """Handle window closing event."""
        self.running = False
        if self.update_thread:
            self.update_thread.join(timeout=1)
        self.root.destroy()


def main():
    """Main entry point."""
    root = tk.Tk()
    app = TaskManagerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
