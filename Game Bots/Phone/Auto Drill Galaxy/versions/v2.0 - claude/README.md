# Auto Drill: Galaxy Bot

A Python bot that automates the repeating prestige loop in the mobile game **Auto Drill: Galaxy**, running in the **BlueStacks** emulator on Windows. It sends taps and swipes through ADB, and a small Tkinter window controls it.

Each cycle the bot activates skills, upgrades weapons, buys new weapon slots, upgrades everything again, and prestiges, then starts over. Observatory and event point collection can run on a timer between cycles.

> The tap coordinates in `phases.py` are calibrated to one specific BlueStacks resolution (1920x1080). If you use a different resolution, you will need to re-measure them (see [Calibrating coordinates](#calibrating-coordinates)).

## Requirements

- Windows, Python **3.10+**
- [BlueStacks](https://www.bluestacks.com/) with the game installed
- Android platform-tools (`adb`) on your `PATH`
- Python packages: `pip install -r requirements.txt`

## Setup

1. **Install platform-tools** (Google's SDK Platform-Tools for Windows), unzip it somewhere permanent such as `C:\platform-tools`, and add that folder to your `PATH`. Check with `where adb`.
2. **Enable ADB in BlueStacks:** Settings, then Advanced, then turn on Android Debug Bridge (ADB).
3. **Connect:** `adb connect 127.0.0.1:5555`, then `adb devices` should list the emulator. (The bot also tries this connect automatically if it finds no device.)
4. **Keep the BlueStacks resolution fixed.** The tap coordinates only mean something at the resolution they were measured at.

## Running

```
python main.py
```

| Control | What it does |
|---|---|
| **Start / Stop** | Starts the prestige loop, or stops it (it reacts between taps, or within a few seconds during a long hold) |
| **Pause / Resume** | Pauses before the next tap. The ` shift + . ` hotkey does the same |
| **Prestige Now** | Runs a single prestige without starting the loop |
| **Settings** | Weapon slots, skills, upgrade cycles, and how often timed tasks run. Changes apply from the next cycle, even while running |
| **Phases** | Tick or untick each step of the cycle. An unticked step is skipped |
| **Timed tasks** | Observatory and event collection. They run between cycles, every N minutes, and are off by default |

Settings and checkbox choices are saved to `settings.json` automatically and restored on the next launch.

## Safety checks on Start

Before sending any taps, the bot checks that:

- `adb` is installed and responding
- exactly one emulator is connected and online
- the emulator's screen size matches the size your coordinates were made for

The first run saves the current screen size to `settings.json` as `"resolution"`. If the size changes later, the bot refuses to start and says why. To change the size on purpose, delete `"resolution"` from `settings.json` and re-check your coordinates.

## Prestige log

Every completed prestige adds a row to `prestige_log.csv`:

`timestamp, session, run, cycle_seconds, weapon_slots, skills, upgrade_cycles, phases_off`

`cycle_seconds` leaves out time spent paused and time spent on timed tasks, so you can compare settings fairly. If the file is open in Excel, Windows locks it and the bot logs a warning and carries on. Copy the file before opening it.

## Project layout

| File | Purpose |
|---|---|
| `main.py` | Entry point. Loads settings, registers the pause hotkey, opens the GUI |
| `gui.py` | Tkinter window. Runs the bot in a background thread and shows its log |
| `bot.py` | The main loop, settings load/save, startup checks, timed tasks, CSV log |
| `phases.py` | The individual game actions (skills, weapons, prestige, observatory, event) and their tap coordinates |
| `logic.py` | ADB helpers (tap, hold, drag), stop/pause handling |
| `settings.json` | Saved settings (created and updated by the app) |

## Calibrating coordinates

ADB taps use the emulator's internal screen coordinates, **not** the position of the BlueStacks window on your monitor. So moving or resizing the window changes nothing. To find the right numbers, turn on BlueStacks' option that displays taps and their coordinates, tap the button you want, and use the coordinates it reports.

## Troubleshooting

| Message | Fix |
|---|---|
| `adb was not found` | Install platform-tools and add it to `PATH`, then restart your terminal and editor |
| `No emulator found` | Start BlueStacks, make sure ADB is enabled, then run `adb connect 127.0.0.1:5555` |
| `devices are connected` (more than one) | Disconnect the extras with `adb disconnect <serial>` |
| `Screen size is ... but your tap coordinates were made for ...` | Set BlueStacks back to the saved resolution, or delete `"resolution"` from `settings.json` |
| `Couldn't write prestige_log.csv` | The file is open in another program. Close it |
| Pause hotkey does nothing | The `keyboard` library hooks the keyboard globally. Make sure the console isn't being blocked by another program that grabs the same key |
