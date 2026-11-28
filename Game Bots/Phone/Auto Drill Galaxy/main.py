# main.py
# 
""" This is based on using assigning ADP to the Bluestacks emulator """
""" 
Some terminal commands:
adb connect 127.0.0.1:5555 
C:\\platform-tools\\adb.exe devices
"""
import keyboard
import time
import threading

import decider
import gui
import logic

import phases

# Hotkeys
hotkey_pause = ']'
hotkey_show_mouse_pos = '.'



#############################
def run() -> None:
    """ The main bot loop """
    bot_active = threading.Event()
    mouse_pos = threading.Event()
    
    keyboard.add_hotkey(hotkey_pause, logic.toggle_bot, args=(bot_active,))
    keyboard.add_hotkey(hotkey_show_mouse_pos, logic.show_mouse_pos, args=(bot_active, mouse_pos))
    
    print("Running...")
    while True:
        while bot_active.is_set():
            print(f"\t...Starting Cycle...")
            for count, _ in enumerate(range(3)):
                phases.activate_skills(skills=6)
                phases.upgrade_all_weapons(weapon_slots=11)
                ###
            phases.prestige()
            print(f"\t...End of Cycle...")
            time.sleep(1)
            ###
        
        ###
        time.sleep(0.5)

if __name__ == "__main__":
    run()
