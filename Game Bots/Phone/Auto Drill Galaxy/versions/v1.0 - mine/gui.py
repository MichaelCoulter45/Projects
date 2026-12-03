# gui.py
# 
import threading
import tkinter as tk
import queue
import time
from tkinter import ttk

import phases

""" 
Things to implement:
    - check boxes to enable/disable each phase
    - Pause
    - Quit
    - inputs for each variable. ie: Target planet to prestige, weapon slots, Num of skills, Time till prestige,
    - Set phase drop down menu
    - Update inputs for variables button
    - Ability to change and save the changes to hotkey's and other settings.

"""

class BotApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Auto Drill: Galaxy Bot")
        
        self.stop_event = threading.Event
        self.log_queue: queue.Queue[str] = queue.Queue()
        self.thread: threading.Thread | None = None
        self.prestige_count = 0
        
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
        
        # One-off action buttons (Run once in their own thread)
        ttk.Button(frame, text="Prestige Now",
                    command=lambda: self.run_once(self.do_prestige)).grid(row=3, column=0, columnspan=2, pady=2)
        
        self.log = tk.Text(frame, height=10, width=40, state="disabled")
        self.log.grid(row=4, column=0, columnspan=2, pady=5)
        
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.poll_queue()
    
    # --- Bot Control ---
    def start_bot(self):
        if self.thread and self.thread.is_alive():
            return
        self.stop_event.clear()
        self.thread = threading.Thread(target=self.bot_loop, daemon=True)
        self.thread.start()
        self.status_var.set("Running")
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
    
    
    def stop_bot(self):
        self.stop_event.set()
        self.status_var.set("Stopping...")
    
    
    def run_once(self, func):
        """ Runs a single function without freezing the GUI."""
        threading.Thread(target=func, daemon=True).start()
    
    # --- Worker side (runs in background thread; NO tkinter calls in here)
    def bot_loop(self):
        while not self.stop_event.is_set():
            self.do_prestige()
            # wait in small slices so Stop responds quickly
            for _ in range(20):
                if self.stop_event.is_set():
                    break
                time.sleep(0.1)
        self.log_queue.put("__STOPPED__")
    
    
    def do_prestige(self):
        self.log_queue.put("Prestiging...")
        phases.prestige()
        self.log_queue.put("__Prestiged__")
    
    
    # --- GUI Side ---
    def poll_queue(self):
        try:
            while True:
                msg = self.log_queue.get_nowait()
                if msg == "__Prestiged__":
                    self.prestige_count += 1
                    self.count_var.set(f"Prestiges: {self.prestige_count}")
                elif msg == "__Stopped__":
                    self.status_var.set("Idle")
                    self.start_btn.config(state="normal")
                    self.stop_btn.config(state="disabled")
                else:
                    self.append_log(msg)
        except queue.Empty:
            pass
        self.root.after(100, self.poll_queue)
    
    
    def append_log(self, text: str):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")
    
    
    def on_close(self):
        self.stop_event.set()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    BotApp(root)
    root.mainloop()
