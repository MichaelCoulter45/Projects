# bot.py
# The bot's main loop. gui.py runs bot.run() in a background thread.
import csv
import datetime
import json
import subprocess
import threading
import time
from pathlib import Path

import logic
import phases

# Saved next to this file, so it works no matter which folder you launch from.
SETTINGS_FILE = Path(__file__).with_name("settings.json")
LOG_FILE = Path(__file__).with_name("prestige_log.csv")

# (key, label, min, max). The GUI builds its spinboxes from this, and
# load_settings() uses the limits to clamp anything weird in the file.
SETTING_FIELDS = [
    ("weapon_slots", "Weapon slots", 1, 15),
    ("skills", "Skills", 0, 6),
    ("upgrade_cycles", "Upgrade cycles", 1, 10),
    ("collect_minutes", "Timed tasks every (min)", 1, 240),
]

# (key, label). Each one is a step of run_cycle() that can be switched on/off in the GUI.
PHASES = [
    ("activate_skills", "Activate skills"),
    ("upgrade_first_weapon", "Upgrade first weapon"),
    ("buy_weapons", "Buy weapons"),
    ("upgrade_last_weapon", "Upgrade last weapon"),
    ("upgrade_all_weapons", "Upgrade all weapons"),
    ("prestige", "Prestige"),
]

# (key, label, function). These don't run every cycle. They run between cycles
# whenever `collect_minutes` have passed since they last ran. Off by default.
TIMED_TASKS = [
    ("observatory", "Collect observatory points", phases.observatory),
    ("check_event", "Collect event points", phases.check_event),
]

# Run settings (moved here from main.py). These are the defaults.
settings = {
    "weapon_slots": 11,
    "skills": 6,
    "upgrade_cycles": 2,
    "collect_minutes": 30,
    # [width, height] the tap coordinates were made for. None = learn it on the first run.
    "resolution": None,
    "phases": {
        **{key: True for key, _ in PHASES},
        **{key: False for key, _, _ in TIMED_TASKS},
    },
}

_save_lock = threading.Lock()  # the GUI thread and the bot thread can both save


def _read_settings_file() -> tuple[dict, str | None]:
    """ Returns (contents, problem). problem is None if the file read fine,
    "missing" if it doesn't exist, or a short error text if it couldn't be read. """
    try:
        # utf-8-sig also accepts a file saved with a BOM (some Windows editors add one)
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}, "missing"
    except (OSError, json.JSONDecodeError) as e:
        return {}, str(e)
    if not isinstance(data, dict):
        return {}, "the file doesn't contain a JSON object"
    return data, None


# What load_settings() found. The GUI prints these in its log at startup, so you can see
# exactly which file was read (load_settings() runs before the GUI exists).
load_messages: list[str] = []


def load_settings() -> None:
    """ Loads saved values into `settings`. Call this once at startup, before the GUI is built. """
    load_messages.clear()
    data, problem = _read_settings_file()
    if problem == "missing":
        load_messages.append(f"No settings file yet at {SETTINGS_FILE}. Using defaults; it's created when you change a setting.")
        return
    if problem:
        load_messages.append(f"Couldn't read {SETTINGS_FILE} ({problem}). Using defaults.")
        return

    for key, _, low, high in SETTING_FIELDS:
        value = data.get(key)
        if isinstance(value, int) and not isinstance(value, bool):
            settings[key] = max(low, min(high, value))

    res = data.get("resolution")
    if (isinstance(res, list) and len(res) == 2
            and all(isinstance(v, int) and not isinstance(v, bool) and v > 0 for v in res)):
        settings["resolution"] = res

    saved_phases = data.get("phases")
    if isinstance(saved_phases, dict):
        for key in settings["phases"]:
            value = saved_phases.get(key)
            if isinstance(value, bool):
                settings["phases"][key] = value

    load_messages.append(f"Loaded settings from {SETTINGS_FILE}")


def save_settings() -> bool:
    """ Writes `settings` to settings.json. Other keys already in the file are kept.
    Returns True if it saved. Failures are printed (they show in the GUI log). """
    with _save_lock:
        data, problem = _read_settings_file()
        if problem not in (None, "missing"):
            print(f"The existing {SETTINGS_FILE.name} was unreadable ({problem}); replacing it.")
        data.update({k: v for k, v in settings.items() if k != "phases"})
        old_phases = data.get("phases") if isinstance(data.get("phases"), dict) else {}
        data["phases"] = {**old_phases, **settings["phases"]}
        text = json.dumps(data, indent=2)
        try:
            # Write to a temp file first so a crash mid-write can't corrupt settings.json.
            tmp = SETTINGS_FILE.with_suffix(".tmp")
            tmp.write_text(text, encoding="utf-8")
            try:
                tmp.replace(SETTINGS_FILE)
            except OSError:
                # OneDrive, antivirus, or an open editor can briefly lock the file the swap needs.
                # Fall back to writing it directly.
                SETTINGS_FILE.write_text(text, encoding="utf-8")
                tmp.unlink(missing_ok=True)
            return True
        except OSError as e:
            print(f"Couldn't save {SETTINGS_FILE}: {e}")
            return False


def preflight() -> bool:
    """ Checks adb, the emulator, and the screen size BEFORE the bot taps anything.
    Without this, a dropped connection or a changed BlueStacks resolution makes the bot
    "tap" into nothing for hours while the log still looks healthy. Returns True if OK to run. """
    try:
        devices = logic.get_devices()
        ready = [serial for serial, state in devices if state == "device"]

        if not ready and not devices:
            print(f"No emulator found. Trying adb connect {logic.ADB_ADDRESS} ...")
            logic.connect_adb()
            devices = logic.get_devices()
            ready = [serial for serial, state in devices if state == "device"]

        if not ready:
            if devices:
                states = ", ".join(f"{serial} ({state})" for serial, state in devices)
                print(f"The emulator isn't ready: {states}. Restart BlueStacks or run: adb kill-server")
            else:
                print("No emulator found. Start BlueStacks and enable ADB (Settings > Advanced), then press Start.")
            return False
        if len(ready) > 1:
            print(f"{len(ready)} devices are connected ({', '.join(ready)}). adb can't tell which one to tap. "
                  "Disconnect the extras (adb disconnect <serial>).")
            return False

        size = logic.get_screen_size()
    except FileNotFoundError:
        print("adb was not found. Install Android platform-tools and add it to your PATH.")
        return False
    except subprocess.TimeoutExpired:
        print("adb didn't respond. Try: adb kill-server, then press Start again.")
        return False

    if size is None:
        print("Couldn't read the screen size, so the resolution check was skipped.")
        return True

    saved = settings["resolution"]
    if saved is None:
        settings["resolution"] = list(size)
        save_settings()
        print(f"Connected: {ready[0]}. Screen size {size[0]}x{size[1]} saved as the size your tap coordinates are made for.")
    elif tuple(saved) != size:
        print(f"Screen size is {size[0]}x{size[1]}, but your tap coordinates were made for {saved[0]}x{saved[1]}. "
              f"Set BlueStacks back to {saved[0]}x{saved[1]}, or delete \"resolution\" from {SETTINGS_FILE.name} "
              "to re-learn it (and re-check your coordinates).")
        return False
    else:
        print(f"Connected: {ready[0]} ({size[0]}x{size[1]}).")
    return True


LOG_COLUMNS = ["timestamp", "session", "run", "cycle_seconds",
               "weapon_slots", "skills", "upgrade_cycles", "phases_off"]


def log_prestige(session: str, run_count: int, cycle_seconds: float) -> None:
    """ Appends one row to prestige_log.csv after each completed prestige. """
    row = {
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "session": session,  # when Start was pressed, so you can group runs by session
        "run": run_count,
        "cycle_seconds": round(cycle_seconds, 1),  # excludes timed tasks and time spent paused
        "weapon_slots": settings["weapon_slots"],
        "skills": settings["skills"],
        "upgrade_cycles": settings["upgrade_cycles"],
        "phases_off": ";".join(key for key, _ in PHASES if not settings["phases"][key]),
    }
    try:
        is_new = not LOG_FILE.exists() or LOG_FILE.stat().st_size == 0
        with LOG_FILE.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=LOG_COLUMNS)
            if is_new:
                writer.writeheader()
            writer.writerow(row)
    except OSError as e:
        # Windows locks a CSV that's open in Excel. Don't let that stop the bot.
        print(f"Couldn't write {LOG_FILE.name} ({e}). Is it open in Excel?")


def run_timed_tasks(last_run: dict[str, float]) -> None:
    """ Runs each ticked timed task (observatory, event) if it has never run this session
    or `collect_minutes` have passed since it last ran. last_run maps task key -> time it last finished. """
    interval = settings["collect_minutes"] * 60  # read live, so the spinbox applies right away
    for key, label, func in TIMED_TASKS:
        if not settings["phases"][key]:
            continue
        if key in last_run and time.monotonic() - last_run[key] < interval:
            continue
        print(f"\n__{label}__")
        func()
        last_run[key] = time.monotonic()


def run_cycle(run_count: int) -> bool:
    """ One full prestige cycle: upgrade, buy weapons, upgrade again, prestige.
    Each step is skipped if its checkbox is off. Returns True if it prestiged. """
    upgrade_cycles = settings["upgrade_cycles"]
    skills = settings["skills"]
    weapon_slots = settings["weapon_slots"]
    enabled = settings["phases"]  # read live, so unticking a box takes effect at the next step

    print(f"\t...Starting Run #{run_count}...")

    if enabled["activate_skills"]:
        phases.activate_skills(skills)
    if enabled["upgrade_first_weapon"]:
        phases.upgrade_first_weapon()
    if enabled["buy_weapons"]:
        phases.buy_weapons(weapon_slots)
    if enabled["upgrade_last_weapon"]:
        phases.upgrade_last_weapon()
    if enabled["upgrade_all_weapons"]:
        for count in range(upgrade_cycles):
            print(f"\n...Weapons Upgrade Cycle: {count}/{upgrade_cycles} ...")
            # upgrade_all_weapons() also presses skills and upgrades the first weapon itself,
            # so those two checkboxes (and the Skills spinbox) are passed down to it.
            phases.upgrade_all_weapons(
                weapon_slots,
                skills=skills if enabled["activate_skills"] else 0,
                include_first_weapon=enabled["upgrade_first_weapon"],
            )

    if enabled["prestige"]:
        phases.prestige()
        return True
    return False


def run(on_prestige=lambda: None) -> None:
    """ Repeats prestige cycles until Stop is pressed.
    on_prestige is called after each completed prestige (the GUI uses it for its counter). """
    try:
        if not preflight():
            return

        session = datetime.datetime.now().isoformat(timespec="seconds")
        run_count = 0
        last_run: dict[str, float] = {}  # timed tasks start fresh each time you press Start
        print("Running...")
        while True:
            logic.checkpoint()  # honors Stop / Pause between cycles
            if not any(settings["phases"][key] for key, _ in PHASES):
                print("No phases are enabled. Tick at least one box, then press Start.")
                return

            run_timed_tasks(last_run)  # between cycles = the game is on its main screen

            run_count += 1
            cycle_start = time.monotonic()
            paused_before = logic.paused_total
            if run_cycle(run_count):
                cycle_seconds = (time.monotonic() - cycle_start) - (logic.paused_total - paused_before)
                log_prestige(session, run_count, cycle_seconds)
                on_prestige()

            print(f"\n\t...Restarting Cycle...")
            logic.wait(1)
    except logic.BotStopped:
        print("Bot stopped.")