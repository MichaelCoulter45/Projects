# logic.py
# 
import subprocess
import time
import cv2
import numpy as np
import pyautogui
import threading


############################
# Bot control
# gui.py sets these two events. Every adb action below checks them first,
# so Stop/Pause take effect between taps instead of at the end of a whole cycle.
class BotStopped(Exception):
    """ Raised inside the bot thread when Stop is pressed. """


stop_event = threading.Event()   # set -> the bot should stop
pause_event = threading.Event()  # set -> the bot is paused


def checkpoint() -> None:
    """ Blocks while paused, raises BotStopped if Stop was pressed. """
    while pause_event.is_set() and not stop_event.is_set():
        time.sleep(0.1)
    if stop_event.is_set():
        raise BotStopped


def wait(seconds: float) -> None:
    """ time.sleep() replacement that wakes up immediately when Stop is pressed. """
    if stop_event.wait(seconds):
        raise BotStopped


def run_adb(args: list[str], check: bool = False) -> None:
    """ Runs an adb command, but can be interrupted by Stop while it's running.
    (Needed because tap_and_hold blocks for 10 seconds.) """
    checkpoint()
    proc = subprocess.Popen(["adb", *args])
    while proc.poll() is None:
        if stop_event.is_set():
            proc.kill()
            raise BotStopped
        time.sleep(0.05)
    if check and proc.returncode != 0:
        raise subprocess.CalledProcessError(proc.returncode, proc.args)


def toggle_pause() -> None:
    """ Toggles the bot paused/resumed """
    if pause_event.is_set():
        pause_event.clear()
        print(f"Bot RESUMED")
    else:
        pause_event.set()
        print(f"Bot PAUSED")


def quit_bot():
    """ Ends the program """
#############################
def find(screen, template_path, threshold=0.85) -> None:
    """ Find template match """
    tmpl = cv2.imread(template_path, cv2.IMREAD_GRAYSCALE)
    gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
    res = cv2.matchTemplate(gray, tmpl, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)
    if max_val >= threshold:
        h, w = tmpl.shape
        return (max_loc[0] + w // 2, max_loc[1] + h // 2)  # center point
    return None
#############################
def check_planet() -> None:
    """ Checks current planet """
    
#############################
def show_mouse_pos(bot_active:threading.Event, mouse_pos:threading.Event) -> None:
    """ Displays your mouse's postion in the terminal. """
    if  bot_active.is_set():
        mouse_pos.clear()
    else:
        mouse_pos.set()
        x, y = pyautogui.position()
        print(f"X:{x}, Y:{y}")


def tap(x:int,y:int,repeat=1) -> None:
    """ Simulates a tap in bluestacks at (x,y) position and repeats {amount} times."""
    for _ in range(repeat):
        # print(f"Tapping: X:{x}, Y:{y}")
        run_adb(['shell', 'input', 'tap', str(x), str(y)])
        wait(0.1)


def tap_and_hold(x:int, y:int, duration_seconds:int=1) -> None:
    """ Taps at a spot and holds for _ milliseconds. """
    command = [
        "shell",
        "input",
        "swipe",
        str(x),
        str(y),  # Start coordinates
        str(x),
        str(y),  # End coordinates (identical to start)
        str(duration_seconds*1000),  # Hold duration in milliseconds -> Seconds
    ]
    run_adb(command, check=True)
    wait(0.1)



def drag(x1:int, y1:int, x2:int, y2:int, duration_ms=500) -> None:
    """ Simulate tap and drag from (x1,y1) to (x2,y2) for z milliseconds. """
    command = [
        "shell", "input", "swipe",
        str(x1), str(y1),
        str(x2), str(y2),
        str(duration_ms),
    ]
    run_adb(command, check=True)
    wait(0.1)


def click_if_found(screen, template, threshold=0.85) -> None:
    """ Finds the matching template and clicks it. """
    pos = find(screen, template, threshold)
    if pos:
        tap(*pos)
        return True
    return False
#############################
