# main.py
# 
""" This is based on using assigning ADP to the Bluestacks emulator """
""" 
Some terminal commands:
    adb connect 127.0.0.1:5555              -> Connects bluestacks to ADB (Make sure ADB is enabled in Bluestacks' settings - (Android Debug Bridge))
    C:\\platform-tools\\adb.exe devices     -> reports what devices are connected to ADB
    adb shell wm size                       -> reports the device's dimentions
"""
import keyboard
import time
import threading

import gui
import logic

import phases

# Hotkeys
hotkey_pause = ']'
hotkey_show_mouse_pos = '.'


""" 
----- Things to implement:
- Collect event points
- Collect observatory points
- Mining Minigame
- Quit App button/function
- Better pause system
- Better hotkey list
- Ability for user to change hotkeys
- GUI
- Smarter weapon buying detection
- Add enable/disable functionality to each phase. Check boxes for GUI
- Smart detection with CV 
    - Prestige at planet 6
    - Upgrade weapons until the cost is red
"""
#############################
def run() -> None:
    """ The main bot loop """
    bot_active = threading.Event()
    mouse_pos = threading.Event()
    
    run_count = 0
    upgrade_cycles = 2
    skills = 6
    weapon_slots = 11
    
    keyboard.add_hotkey(hotkey_pause, logic.toggle_bot, args=(bot_active,))
    keyboard.add_hotkey(hotkey_show_mouse_pos, logic.show_mouse_pos, args=(bot_active, mouse_pos))
    
    print("Running...")
    while True:
        while bot_active.is_set():
            run_count += 1
            print(f"\n\t...Starting Run #{run_count}...")
            
            phases.activate_skills(skills)
            phases.upgrade_first_weapon()
            phases.buy_weapons(weapon_slots)
            phases.upgrade_last_weapon()
            for count, _ in enumerate(range(upgrade_cycles)):
                print(f"\n...Weapons Upgrade Cycle: {count}/{upgrade_cycles} ...")
                phases.upgrade_all_weapons(weapon_slots)
                ###
            
            phases.prestige()
            ##################
            print(f"\n\t...Restarting Cycle...")
            time.sleep(1)
            ##################
        
        ###
        time.sleep(0.5)

if __name__ == "__main__":
    run()
