# main.py
# Run this file to launch the bot's GUI.
""" This is based on using assigning ADP to the Bluestacks emulator """
""" 
Some terminal commands:
    adb connect 127.0.0.1:5555              -> Connects bluestacks to ADB (Make sure ADB is enabled in Bluestacks' settings - (Android Debug Bridge))
    C:\\platform-tools\\adb.exe devices     -> reports what devices are connected to ADB
    adb shell wm size                       -> reports the device's dimentions


Make Sure Bluestacks is set to 1920x1080. The tap locations are setup in those dimentions.
Also please monitor the bot for a loop or two before leaving it on it's own - Just to be sure it doesn't tap anything it shouldn't.
The bot and game both work while the GUI and Bluestacks are minimized. Set and forget!
"""
import tkinter as tk
import keyboard

import gui
import logic

# Hotkeys
hotkey_pause = 'shift+.'


#############################
def main() -> None:
    """ Registers hotkeys and opens the GUI. The bot loop itself lives in bot.py. """
    keyboard.add_hotkey(hotkey_pause, logic.toggle_pause)
    
    print(f"Hotkey to Pause: ' {hotkey_pause} '")
    root = tk.Tk()
    gui.BotApp(root)
    root.mainloop()
    


if __name__ == "__main__":
    main()
