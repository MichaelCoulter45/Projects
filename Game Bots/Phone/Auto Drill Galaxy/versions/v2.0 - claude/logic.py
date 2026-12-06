# logic.py
# 
import subprocess
import time
import threading


############################
# Bot control
# gui.py sets these two events. Every adb action below checks them first,
# so Stop/Pause take effect between taps instead of at the end of a whole cycle.
class BotStopped(Exception):
    """ Raised inside the bot thread when Stop is pressed. """


stop_event = threading.Event()   # set -> the bot should stop
pause_event = threading.Event()  # set -> the bot is paused


paused_total = 0.0  # seconds spent paused so far. bot.py subtracts this from cycle timings.


def checkpoint() -> None:
    """ Blocks while paused, raises BotStopped if Stop was pressed. """
    global paused_total
    if pause_event.is_set():
        paused_at = time.monotonic()
        while pause_event.is_set() and not stop_event.is_set():
            time.sleep(0.1)
        paused_total += time.monotonic() - paused_at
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


ADB_ADDRESS = "127.0.0.1:5555"  # BlueStacks' default adb address


def get_devices() -> list[tuple[str, str]]:
    """ Returns [(serial, state), ...] from `adb devices`. A usable one has state "device".
    Raises FileNotFoundError if adb isn't installed / not on PATH. """
    out = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=15).stdout
    devices = []
    for line in out.splitlines():
        if "\t" in line:
            serial, state = line.split("\t", 1)
            devices.append((serial.strip(), state.strip()))
    return devices


def connect_adb(address: str = ADB_ADDRESS) -> None:
    """ Runs `adb connect` (BlueStacks needs this after a restart). """
    subprocess.run(["adb", "connect", address], capture_output=True, text=True, timeout=15)


def get_screen_size() -> tuple[int, int] | None:
    """ Returns the device's (width, height) from `adb shell wm size`, or None if it can't be read.
    This is the coordinate space `adb shell input tap` uses. It is NOT the BlueStacks window size. """
    out = subprocess.run(["adb", "shell", "wm", "size"], capture_output=True, text=True, timeout=15).stdout
    size = None
    for line in out.splitlines():
        if "size:" in line:
            try:
                w, h = line.split("size:")[1].strip().split("x")
                size = (int(w), int(h))  # an "Override size" line comes last and is the one that applies
            except ValueError:
                pass
    return size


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
#############################
