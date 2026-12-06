# gui.py
# 
import queue
import sys
import threading
import tkinter as tk
from tkinter import ttk

import bot
import logic
import phases

""" 
Things to implement:
    - inputs for the remaining variables. ie: Target planet to prestige, Time till prestige,
    - Set phase drop down menu
    - Ability to change and save the changes to hotkeys.

"""

MSG_PRESTIGED = "__PRESTIGED__"
MAX_LOG_LINES = 500


class QueueWriter:
    """ Replaces sys.stdout so every print() (bot, phases, logic) also shows up in the GUI log. """
    def __init__(self, q: queue.Queue, original):
        self.q = q
        self.original = original
        self._buf = ""

    def write(self, text: str) -> None:
        if self.original:
            self.original.write(text)
        self._buf += text
        while "\n" in self._buf:
            line, self._buf = self._buf.split("\n", 1)
            if line.strip():
                self.q.put(line)

    def flush(self) -> None:
        if self.original:
            self.original.flush()


class BotApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Auto Drill: Galaxy Bot")
        
        self.log_queue: queue.Queue[str] = queue.Queue()
        self.thread: threading.Thread | None = None
        self.prestige_count = 0
        
        # Show print() output in the log box (and still in the terminal).
        self._original_stdout = sys.stdout
        sys.stdout = QueueWriter(self.log_queue, self._original_stdout)
        self._save_job = None  # pending debounced settings save (see schedule_save)
        
        # What main.py's bot.load_settings() found. Shows which settings file was (or wasn't) read.
        for message in bot.load_messages:
            print(message)
        
        # --- Widgets ---
        frame = ttk.Frame(root, padding=10)
        frame.grid(sticky="nsew")
        
        self.status_var = tk.StringVar(value="Idle")
        self.count_var = tk.StringVar(value="Prestiges: 0")
        ttk.Label(frame, textvariable=self.status_var).grid(row=0, column=0, columnspan=2)
        ttk.Label(frame, textvariable=self.count_var).grid(row=1, column=0, columnspan=2)
        
        self.start_btn = ttk.Button(frame, text="Start", command=self.start_bot)
        self.stop_btn = ttk.Button(frame, text="Stop", command=self.stop_bot, state="disabled")
        self.start_btn.grid(row=2, column=0, pady=5)
        self.stop_btn.grid(row=2, column=1, pady=5)
        
        self.pause_btn = ttk.Button(frame, text="Pause", command=logic.toggle_pause, state="disabled")
        self.pause_btn.grid(row=3, column=0, columnspan=2, pady=2)
        
        # Settings. Changes are picked up at the start of the next cycle, even while running.
        settings_frame = ttk.LabelFrame(frame, text="Settings", padding=5)
        settings_frame.grid(row=4, column=0, columnspan=2, pady=5, sticky="ew")
        self.setting_vars: dict[str, tuple[tk.IntVar, int, int]] = {}
        for row, (key, label, low, high) in enumerate(bot.SETTING_FIELDS):
            var = tk.IntVar(value=bot.settings[key])
            var.trace_add("write", lambda *_, k=key: self.apply_setting(k))
            self.setting_vars[key] = (var, low, high)
            
            ttk.Label(settings_frame, text=label).grid(row=row, column=0, sticky="w")
            spin = ttk.Spinbox(settings_frame, from_=low, to=high, width=5, textvariable=var)
            spin.grid(row=row, column=1, padx=5, pady=1)
            spin.bind("<FocusOut>", lambda e, k=key: self.normalize_setting(k))
        
        # Phase checkboxes. Unticked phases are skipped when the bot reaches them.
        phases_frame = ttk.LabelFrame(frame, text="Phases", padding=5)
        phases_frame.grid(row=5, column=0, columnspan=2, pady=5, sticky="ew")
        self.phase_vars: dict[str, tk.BooleanVar] = {}
        for i, (key, label) in enumerate(bot.PHASES):
            var = tk.BooleanVar(value=bot.settings["phases"][key])
            self.phase_vars[key] = var
            ttk.Checkbutton(phases_frame, text=label, variable=var,
                            command=lambda k=key: self.toggle_phase(k)
                            ).grid(row=i // 2, column=i % 2, sticky="w", padx=5)
        
        # Timed tasks: run between cycles, every "Timed tasks every (min)" minutes (set above).
        timed_frame = ttk.LabelFrame(frame, text="Timed tasks", padding=5)
        timed_frame.grid(row=6, column=0, columnspan=2, pady=5, sticky="ew")
        for i, (key, label, _) in enumerate(bot.TIMED_TASKS):
            var = tk.BooleanVar(value=bot.settings["phases"][key])
            self.phase_vars[key] = var
            ttk.Checkbutton(timed_frame, text=label, variable=var,
                            command=lambda k=key: self.toggle_phase(k)
                            ).grid(row=i, column=0, sticky="w", padx=5)
        
        # One-off action buttons (Run once in their own thread)
        self.prestige_btn = ttk.Button(frame, text="Prestige Now",
                    command=lambda: self.run_once(self.do_prestige))
        self.prestige_btn.grid(row=7, column=0, columnspan=2, pady=2)
        
        self.log = tk.Text(frame, height=10, width=60, state="disabled")
        self.log.grid(row=8, column=0, columnspan=2, pady=5)
        
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.poll_queue()
    
    # --- Settings ---
    def apply_setting(self, key: str) -> None:
        """ Copies a spinbox value into bot.settings (clamped to its allowed range). """
        var, low, high = self.setting_vars[key]
        try:
            value = var.get()
        except tk.TclError:
            return  # box is empty or mid-typing; keep the last valid value
        bot.settings[key] = max(low, min(high, value))
        self.schedule_save()
    
    
    def normalize_setting(self, key: str) -> None:
        """ When you click away, snap the box back to the value actually being used. """
        var, _, _ = self.setting_vars[key]
        var.set(bot.settings[key])
    
    
    def schedule_save(self) -> None:
        """ Saves settings shortly after the last change. Waiting half a second avoids rewriting
        the file on every keystroke, and means changes are on disk even if the app is killed
        from the terminal or an editor's Stop button (which skips on_close). """
        if self._save_job is not None:
            self.root.after_cancel(self._save_job)
        self._save_job = self.root.after(500, self._save_now)
    
    
    def _save_now(self) -> None:
        self._save_job = None
        bot.save_settings()
    
    
    def toggle_phase(self, key: str) -> None:
        """ Called when a phase checkbox is clicked: updates bot.settings and saves. """
        bot.settings["phases"][key] = self.phase_vars[key].get()
        bot.save_settings()
    
    # --- Bot Control ---
    def is_running(self) -> bool:
        return self.thread is not None and self.thread.is_alive()
    
    
    def start_bot(self):
        self._launch(lambda: bot.run(self.on_prestige))
    
    
    def stop_bot(self):
        logic.stop_event.set()
    
    
    def run_once(self, func):
        """ Runs a single function without freezing the GUI."""
        self._launch(func)
    
    
    def _launch(self, target):
        """ Starts target in a background thread (only one thing runs at a time). """
        if self.is_running():
            return
        logic.stop_event.clear()
        logic.pause_event.clear()
        self.thread = threading.Thread(target=self._worker, args=(target,), daemon=True)
        self.thread.start()
    
    # --- Worker side (runs in background thread; NO tkinter calls in here)
    def _worker(self, target):
        try:
            target()
        except logic.BotStopped:
            pass
        except Exception as e:
            # e.g. adb not connected. Shows in the log instead of silently killing the thread.
            print(f"ERROR: {e!r}")
    
    
    def on_prestige(self):
        self.log_queue.put(MSG_PRESTIGED)
    
    
    def do_prestige(self):
        phases.prestige()
        self.on_prestige()
    
    
    # --- GUI Side ---
    def poll_queue(self):
        try:
            while True:
                msg = self.log_queue.get_nowait()
                if msg == MSG_PRESTIGED:
                    self.prestige_count += 1
                    self.count_var.set(f"Prestiges: {self.prestige_count}")
                else:
                    self.append_log(msg)
        except queue.Empty:
            pass
        self.refresh_ui()
        self.root.after(100, self.poll_queue)
    
    
    def refresh_ui(self):
        """ Keeps the status label and buttons in sync with what the bot thread is doing.
        (Also picks up the pause hotkey, which can't touch widgets directly.) """
        running = self.is_running()
        paused = logic.pause_event.is_set()
        
        if not running:
            status = "Idle"
        elif logic.stop_event.is_set():
            status = "Stopping..."
        elif paused:
            status = "Paused"
        else:
            status = "Running"
        self.status_var.set(status)
        
        self.start_btn.config(state="disabled" if running else "normal")
        self.prestige_btn.config(state="disabled" if running else "normal")
        self.stop_btn.config(state="normal" if running else "disabled")
        self.pause_btn.config(state="normal" if running else "disabled",
                              text="Resume" if paused else "Pause")
    
    
    def append_log(self, text: str):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        # Keep the log from growing forever during long sessions.
        lines = int(self.log.index("end-1c").split(".")[0]) - 1
        if lines > MAX_LOG_LINES:
            self.log.delete("1.0", f"{lines - MAX_LOG_LINES + 1}.0")
        self.log.see("end")
        self.log.config(state="disabled")
    
    
    def on_close(self):
        logic.stop_event.set()
        if self._save_job is not None:
            self.root.after_cancel(self._save_job)
        bot.save_settings()
        sys.stdout = self._original_stdout
        self.root.destroy()