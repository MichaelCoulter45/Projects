# main.py
# Run this file to launch the bot's GUI.
""" This is based on using assigning ADP to the Bluestacks emulator """
""" 
Some terminal commands:
    adb connect 127.0.0.1:5555              -> Connects bluestacks to ADB (Make sure ADB is enabled in Bluestacks' settings - (Android Debug Bridge))
    C:\\platform-tools\\adb.exe devices     -> reports what devices are connected to ADB
    adb shell wm size                       -> reports the device's dimentions
"""
import tkinter as tk

import keyboard

import gui
import logic

# Hotkeys
hotkey_pause = '.'


""" 
----- Things to implement:
- Collect event points
- Collect observatory points
- Mining Minigame
- Quit App button/function
- Better pause system
- Better hotkey list
- Ability for user to change hotkeys
- Smarter weapon buying detection
- Add enable/disable functionality to each phase. Check boxes for GUI
- Smart detection with CV 
    - Prestige at planet 6
    - Upgrade weapons until the cost is red
"""
#############################
def main() -> None:
    """ Registers hotkeys and opens the GUI. The bot loop itself lives in bot.py. """
    keyboard.add_hotkey(hotkey_pause, logic.toggle_pause)
    
    root = tk.Tk()
    gui.BotApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
