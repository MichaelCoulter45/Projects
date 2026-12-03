# phases.py
# 
import logic
import time
import pyautogui
""" 
phase 0: brand new prestige, upgrade basic line
phase 1: buy weapons
phase 2: upgrade last weapon
phase 3: upgrade all weapons
phase 4: check for prestige requirements
phase 5: prestige

"""




# def __init__(self) -> None:
#     self.phase:str = "idle"


def set_phase(self, new_phase:str) -> None:
    """ Sets the bot to a certain phase """
    self.phase = new_phase


def phase_idle(self) -> None:
    """ Puts the bot on idle and waiting """
    self.set_phase("idle")


def phase_beginning(self) -> None:
    """ Phase 1 - beginning prestige """
    self.set_phase("beginning")
    upgrade_first_weapon()


def phase_main(self) -> None:
    """ Main loop phase """
    self.set_phase("main")


def phase_prestige(self) -> None:
    """ Prestiging phase """
    self.set_phase("prestige")
#######################
def activate_skills(skills:int=1) -> None:
    """ Activates skills up to however many you have. """
    relative_x = 215 # 230 pixels from the start of the bluestacks window
    relative_y = 1115 
    
    print(f"\n__Activating Skills__")
    for _ in range(skills):
        logic.tap(relative_x,relative_y)
        relative_x = relative_x + 160 # About 160 pixels from one skill to the next.


def buy_weapons(weapon_slots:int=1) -> None:
    """ buy weapons """
    weapon_priority = [
        "shockwave nova",
        "rotating star",
        "orbiting saw",
        "gravity claw",
        "black hole",
        "chain arc",
        "tree lightning",
        "drill lance",
        
        "mortar",
        "scatter burst",
    ]
    logic.tap(500,1400) # Unlock weapon 2
    logic.tap(540,1100) # Choose weapon - second slot
    for _ in range(weapon_slots-1):
        logic.tap(500,1600) # Unlock weapon 3
        logic.tap(540,1100) # Choose weapon - second slot
        logic.drag(500,1600,500,1410) # Drags screen to show new weapon slot to buy


def upgrade_first_weapon() -> None:
    """ upgrades the first weapon: Basic line """
    relative_x = 900
    relative_y = 1275
    reset_weapons_list()
    print(f"Upgrading first weapon")
    logic.tap_and_hold(relative_x, relative_y, duration_seconds=10)


def upgrade_last_weapon() -> None:
    logic.tap_and_hold(900, 1400, duration_seconds=10)


def upgrade_all_weapons(weapon_slots=1, skills:int=6, include_first_weapon:bool=True) -> None:
    """ upgrade all weapons.
    skills: how many skills to activate first (0 = don't press any).
    include_first_weapon: False skips upgrading the first weapon (the list is still scrolled to the top). """
    print(f"\n__Upgrading All Weapons__")
    relative_x = 900
    relative_y = 1450
    
    drag_x1, drag_y1 = relative_x, relative_y
    drag_x2, drag_y2 = relative_x, relative_y - 161
    
    # Upgrade weapons one by one.
    if include_first_weapon:
        upgrade_first_weapon()  # also scrolls the weapons list back to the top
    else:
        reset_weapons_list()    # the taps below expect the list to start at the top
    if skills:
        activate_skills(skills=skills)
    for count, _ in enumerate(range(weapon_slots-1)):
        print(f"Upgrading Weapon #{count+2}")
        logic.tap_and_hold(relative_x,relative_y,duration_seconds=10)
        logic.drag(drag_x1, drag_y1, drag_x2, drag_y2, duration_ms=1000)


def reset_weapons_list(weapon_slots=15) -> None:
    # Set the weapons list to the beginning.
    """ Scrolls the weapons list to the first weapon. """
    print(f"--> Resetting Weapons List")
    relative_x = 900
    relative_y = 1510
    
    for _ in range(weapon_slots):
        logic.drag(relative_x, relative_y, relative_x, relative_y+170, duration_ms=50)


def check_for_prestige(target_planet:int=11) -> None:
    """ check for prestige requirements """
    # Likely using Computer Vision or maybe a timer in main.py...


def prestige() -> None:
    """ prestige """
    print("Prestiging...")
    logic.tap(980,1825)
    logic.tap(545,480)
    logic.tap(545,1160)
    logic.tap(980,1825)
#######################
def observatory() -> None:
    """ Collects the observatory points """
    logic.tap(800, 1800)
    logic.tap(800, 1670)
    logic.tap(700, 1500)
    logic.tap(550, 1475)
    logic.tap(550, 1200)
    logic.tap(850, 515)
    logic.tap(550, 1650)
    logic.tap(800, 1800)


def mining() -> None:
    """ Attempts the mining minigame using template matching to find and click ores. """
    


def check_event() -> None:
    """ Collects event points """
    logic.tap(90, 580)
    logic.tap(540, 1300)
    logic.tap(540, 1130)
    logic.tap(855, 580)
    logic.tap(80, 1925)