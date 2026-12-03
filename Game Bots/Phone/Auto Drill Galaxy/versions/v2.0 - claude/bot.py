# bot.py
# The bot's main loop. gui.py runs bot.run() in a background thread.
import json
import time
from pathlib import Path

import logic
import phases

# Saved next to this file, so it works no matter which folder you launch from.
SETTINGS_FILE = Path(__file__).with_name("settings.json")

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
    "phases": {
        **{key: True for key, _ in PHASES},
        **{key: False for key, _, _ in TIMED_TASKS},
    },
}


def _read_settings_file() -> dict:
    """ Returns the contents of settings.json, or {} if it's missing or unreadable. """
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, json.JSONDecodeError) as e:
        print(f"Couldn't read {SETTINGS_FILE.name} ({e}). Using defaults.")
        return {}
    return data if isinstance(data, dict) else {}


def load_settings() -> None:
    """ Loads saved values into `settings`. Call this once at startup, before the GUI is built. """
    data = _read_settings_file()
    for key, _, low, high in SETTING_FIELDS:
        value = data.get(key)
        if isinstance(value, int) and not isinstance(value, bool):
            settings[key] = max(low, min(high, value))

    saved_phases = data.get("phases")
    if isinstance(saved_phases, dict):
        for key in settings["phases"]:
            value = saved_phases.get(key)
            if isinstance(value, bool):
                settings["phases"][key] = value


def save_settings() -> None:
    """ Writes `settings` to settings.json. Other keys already in the file are kept. """
    data = _read_settings_file()
    data.update({k: v for k, v in settings.items() if k != "phases"})
    old_phases = data.get("phases") if isinstance(data.get("phases"), dict) else {}
    data["phases"] = {**old_phases, **settings["phases"]}
    try:
        # Write to a temp file first so a crash mid-write can't corrupt settings.json.
        tmp = SETTINGS_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        tmp.replace(SETTINGS_FILE)
    except OSError as e:
        print(f"Couldn't save {SETTINGS_FILE.name}: {e}")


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
    run_count = 0
    last_run: dict[str, float] = {}  # timed tasks start fresh each time you press Start
    print("Running...")
    try:
        while True:
            logic.checkpoint()  # honors Stop / Pause between cycles
            if not any(settings["phases"][key] for key, _ in PHASES):
                print("No phases are enabled. Tick at least one box, then press Start.")
                return

            run_timed_tasks(last_run)  # between cycles = the game is on its main screen

            run_count += 1
            if run_cycle(run_count):
                on_prestige()

            print(f"\n\t...Restarting Cycle...")
            logic.wait(1)
    except logic.BotStopped:
        print("Bot stopped.")
