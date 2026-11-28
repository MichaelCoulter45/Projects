# phases.py
# 
import logic
import time

""" 
phase 0: brand new prestige, upgrade basic line
phase 1: buy weapons
phase 2: upgrade last weapon
phase 3: upgrade all weapons
phase 4: check for prestige requirements
phase 5: prestige

"""




phase = "idle"
def set_phase():
    """ Sets the bot to a certain phase """
#######################
def idle():
    """ Puts the bot on idle and waiting """
    phase = "idle"
    time.sleep(1)
    return phase


def activate_skills(skills:int=1):
    """ Activates skills up to however many you have. """
    min_x = 0
    max_x = 1345
    min_y = 44
    max_y = 2065
    
    relative_x = 230 # 230 pixels from the start of the bluestacks window
    relative_y = 1150 
    
    print(f"\n__Activating Skills__")
    for count, _ in enumerate(range(skills)):
        logic.tap(relative_x,relative_y)
        relative_x = relative_x + 160 # About 160 pixels from one skill to the next.
        time.sleep(0.5)


def new_prestige():
    """ brand new prestige, upgrade basic line """
def buy_weapons():
    """ buy weapons """
def upgrade_first_weapon():
    """ upgrades the first weapon: Basic line """
    relative_x = 940
    relative_y = 1480
    


def upgrade_all_weapons(weapon_slots=1):
    """ upgrade all weapons """
    print(f"\n__Upgrading All Weapons__")
    relative_x = 940
    relative_y = 1480
    
    drag_x1, drag_y1 = relative_x, relative_y
    drag_x2, drag_y2 = relative_x, relative_y - 151
    
    # Set the weapons list to the beginning.
    reset_weapons_list()
    # Upgrade weapons one by one.
    for count, _ in enumerate(range(weapon_slots)):
        print(f"Weapon #{count+1}")
        logic.tap_and_hold(relative_x,relative_y,duration_seconds=10)
        logic.drag(drag_x1, drag_y1, drag_x2, drag_y2, duration_ms=500)


def reset_weapons_list(weapon_slots=15):
    # Set the weapons list to the beginning.
    """ Resets the weapons list """
    print(f"__Resetting Weapons List__")
    relative_x = 940
    relative_y = 1510
    
    drag_x1, drag_y1 = relative_x, relative_y
    drag_x2, drag_y2 = relative_x, relative_y - 170
    
    for count, _ in enumerate(range(weapon_slots)):
        logic.drag(900, relative_y, 900, relative_y+170, duration_ms=50)
        time.sleep(0.1)


def check_for_prestige(target_planet:int=11):
    """ check for prestige requirements """



def prestige():
    """ prestige """
    print("Prestiging...")
    logic.tap(1030,1925)
    time.sleep(0.1)
    logic.tap(560,500)
    time.sleep(0.1)
    logic.tap(560,1220)
    time.sleep(0.1)
    logic.tap(1030,1925)
    time.sleep(0.1)
#######################
def observatory():
    """ Collects the observatory points """
def mining():
    """ Attempts the mining minigame """
def check_event():
    """ Collects event points """