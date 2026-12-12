import json
import random

# ------------- Decision Making (Nathan) -------------
def incomplete_requirements(option, player):
    """
    Everything a player is still missing to pick a dialogue option.
    
    Author: Nathan Figueira
    Technique: comprehensions or generator expressions
    
    Args:
        option (dict): dict of dialogue options from json file
                "items" (dict): item name and amount needed
                "skills" (dict): skill name and minimum skill level
                "min_stats" (dict): stat name and minimum value for stats
                "level" (int): minimum player level
        player (Player): uses player.items, player.skill_levels,
            player.stats and player.level to see what is incomplete

    Returns:
        list: a short description of each unmet requirement as a list of str 
        and an empty list means the player meets every requirement
    """
    needs= option.get("requires") or {}

    missing=[f"{amount}x {name}"
               for name, amount in needs.get("items", {}).items()
               if player.items.get(name, 0)<amount]
    missing+=[f"{skill} level {minimum}"
                for skill, minimum in needs.get("skills", {}).items()
                if player.skill_levels.get(skill, 1)<minimum]
    missing+=[f"{stat} {minimum}"
                for stat, minimum in needs.get("min_stats", {}).items()
                if player.stats.get(stat, 0)< minimum]
    if player.level < needs.get("level", 0):
        missing.append(f"level {needs['level']}")
    return missing

def dialogue_and_choice(dialogue_options,choice,player):
    """
    Decision making and processing for players interaction and conversation
    
    Author: Nathan Figueira
    Technique: none
    
    Parameters:
        dialogue_options (dict): Nested dict of dialogue choices from NPCS
        and keys are number options and inside key for content response
            "text" (str) Players options
            "response" (str) NPC response to a player choice
            "available (bool) if available choice true or false
            "requires" (dict) Requirements needed like items or level
            "locked_message" (str) reply is requirements are not met
            "task" (Task) returns task or no task
            "unlocks" (list) number of options to make task or response 
            available
            "removes" (list) options to remove responses or tasks
        choice (int): player choice to respond
        player (class) holds info of player maybe in a dict or attributes 
        to make decisions based on player 
    
    Returns:
        tuple(str, Task): gives response to player and a task if they get one
    Side effects:
        Options can be altered and av can be available changed in dialogue 
        options for an NPC
    """
    
    default_lock="You cannot say that yet"
    
    #Valid
    if isinstance(choice,bool) or not isinstance(choice,int) or choice not in dialogue_options:
        return "Invalid response.", None

    option=dialogue_options[choice]
    if not option.get("available",True):
        return "That option isn't available.", None

    #Requirements
    if incomplete_requirements(option,player):
        return option.get("locked_message",default_lock), None
    
    for key in (k for k in option.get("unlocks",[]) if k in dialogue_options):
        dialogue_options[key]["available"]=True
    for key in (k for k in option.get("removes",[])if k in dialogue_options):
        dialogue_options[key]["available"]=False
    return option.get("response", ""), option.get("task")


def suggest_option(dialogue_options, player):
    """
    Recommend the dialogue option that unlocks more responses or leads to task
    and only if you are able to.
    
    Author: Nathan Figueira
    Technique: use of a key function with max()

    Args:
        dialogue_options (dict): NPC dialouge optons from a nesed dict and
            if needed reqiures it changes avalaible therefore all content 
            within the nested dict is used like items, skills, min_stats, 
            and level/experience 
        player (Player): the player talking to the NPC and their stats.

    Returns:
        int or None: the number of the recommended option, or None if no
        option the player can pick would lead to anything new.
    """
    def leads_to_task(start):
        """
        Counts locked dialogue options and tasks that can be unlocked
        
        Author: Nathan Figueira
        Technique: none
        
        Args:
            start: key from dialogue options to start looking through anything
            that needs to be unlocked or can lead to a task
        Return:
            the options and tasks from optrion start
        """

        opened=0
        tasks= 1 if dialogue_options[start].get("task") is not None else 0
        seen={start}
        stack=[start]
        while stack:
            current =dialogue_options[stack.pop()]
            for key in current.get("unlocks", []):
                if key not in dialogue_options or key in seen:
                    continue
                seen.add(key)
                target=dialogue_options[key]
                can_pick = not incomplete_requirements(target, player)
                if not target.get("available", True) and can_pick:
                    opened+= 1
                    if target.get("task") is not None:
                        tasks+= 1
                if can_pick:
                    stack.append(key)
        return opened, tasks

    pickable= [key for key, option in dialogue_options.items() if option.get("available", True)
                and not incomplete_requirements(option, player)]
    if not pickable:
        return None

    scores={key: leads_to_task(key) for key in pickable}
    best=max(pickable, key=lambda key: scores[key])
    if scores[best][0] > 0 or scores[best][1] > 0:
        return best
    return None


# ------------- Task Completion (Justin) -------------


class TaskCompletion:
    """
    This will handle task and mission completion.
    
    Author: Justin Cunningham
    Technique: none

    It checks player requirements, tracks completed missions,
    removes required items, and distributes rewards.
    """

    def __init__(self):
        """Initializes the task completion system.
        
        Author: Justin Cunningham
        Technique: none
        """
        self.completed_tasks = set()

    def complete_task(self, task_name, player, task_requirements, task_rewards):
        """
        It will attempt to complete a task based on player requirements.
        
        Author: Justin Cunningham
        Technique: set operations

        Args:
            task_name (str): Name of the task or mission.
            player (Player): Player object containing player
                level, skill levels, and items.
            task_requirements (dict): Requirements needed to
                complete the task.
            task_rewards (dict): Rewards received after
                successfully completing the task.

        Returns:
            bool: True if the task is completed.
                  False if requirements are not met.

        Side Effects:
            Updates player progression, awards rewards,
            and removes required items when necessary.
        """

        if task_name in self.completed_tasks:
            return False

        level = player.level
        skill_levels = player.skill_levels
        items = player.items

        required_level = task_requirements.get("level", 0)

        if level < required_level:
            return False

        required_skills = task_requirements.get("skills", {})

        for skill, amount in required_skills.items():
            if skill_levels.get(skill, 0) < amount:
                return False

        required_items = task_requirements.get("items", {})

        for item, amount in required_items.items():
            if items.get(item, 0) < amount:
                return False

        prerequisites = task_requirements.get(
            "prerequisite_tasks", []
        )

        for task in prerequisites:
            if task not in self.completed_tasks:
                return False

        if task_requirements.get("consume_items", False):
            for item, amount in required_items.items():
                items[item] -= amount

                if items[item] == 0:
                    del items[item]

        self.completed_tasks.add(task_name)

        player.xp += task_rewards.get("xp", 0)
        player.gold += task_rewards.get("gold", 0)

        reward_items = task_rewards.get("items", {})

        for item, amount in reward_items.items():
            items[item] = items.get(item, 0) + amount

        return True

        
# ------------------ Crafting (Akhila) ------------------
    
def crafting(skill_level, items, item_desired, item_skill_level, item_material, amount=1):
    """
    Checks if the player has enough skill level and points to craft new objects,
    weapons, and survival necessities, and adds them to their inventory to 
    be used in the game. Ensures player has right amount of materials to 
    build the items they need to level up.
    
    Author: Akhila Bhuvanagiri
    Technique: optional parameters

    Args:
        skill_level (int)- current skill level
        items (dict)- items a player has and the material
        item_desired(string)- name of item wanted
        item_skill_level(dict)- skill level needed to start crafting
        item_material(list)- material needed for each craft
        amount(int)- number of items to be crafted (defult to 1)

    Returns:
        Boolean- True if the crafting was successful and false if the craft 
        could not be done

    Side effects:
        Adds or removes items from the dictionary if the player was 
        able to gain or use any item and it's materials

    """
    
    if item_desired not in item_skill_level:
        return False
    
    if skill_level < item_skill_level[item_desired]:
        return False

    if amount <= 0:
        return False
    
    for material, requirments in item_material:
        amount_needed = requirments[item_desired] * amount
        
        if items.get(material, 0) < amount_needed:
            return False
    
    for material, requirments in item_material:
        amount_needed = requirments[item_desired] * amount
        if amount_needed > 0:
            items[material] -= amount_needed
            if items[material] == 0:
                del items[material]

    items[item_desired] = items.get(item_desired,0) + amount
                
    return True


def plan_crafting(player, item_desired, item_materials):
    """
    Checks if items are enough to craft and lets player
    know what items are missing to craft specific item
    
    Author: Akhila Bhuvanagiri
    Technique: conditional expressions

    Args:
        player(Player)- checking player materials
        item_desired(str)- item wanted by plater
        item_materials(list)- what is still needed to craft

    Side Effects:
        Lets player know if they are ready to craft or 
        are missing specifc materials

    """

    needed_materials = []

    for material, requirements in item_materials:
        
        requiremnt = requirements[item_desired]
        player_owed = player.items.get(material, 0)
        missing = requiremnt - player_owed

        if missing > 0:
            needed_materials.append((material, missing))

    status = "You are ready to craft" if not needed_materials else "You are missing:"
    print(status)
        
    if needed_materials:
        for material, amount in needed_materials:
            print(str(amount) + " more " + material)

# ------------- Player status and health (Bohan) -------------

def load_player(path):
    """
    Load effect and state rules from the data file.
    
    Author: Bohan Ma
    Technique: none

    Args:
        path (str): path to a JSON file with an "effects" dict and a
            "states" dict.

    Returns:
        dict: the parsed rules.
    """
    with open (path ,"r", encoding="UTF-8" ) as f:
        return json.load(f)

class Health:
    """
    Stores the player's health and stamina and their maximums.
    Values are always kept between 0 and the maximum. Only this class
    changes the numbers; everything else goes through change_health().
    
    Author: Bohan Ma
    Technique: none
    """

    def __init__(self, max_health=100, max_stamina=100):
        """Create a Health tracker that starts at full health and stamina.

        Author: Bohan Ma
        Technique: none

        Args:
            max_health (int): the most health the player can have.
            max_stamina (int): the most stamina the player can have.
        """
        
        self.max_health = max_health
        self.max_stamina = max_stamina
        self.health = max_health
        self.stamina = max_stamina

    def current(self, value, maximum):
        """Keep a value between 0 and its maximum.

        Author: Bohan Ma
        Technique: none

        Args:
            value (int): the value to limit.
            maximum (int): the highest value allowed.

        Returns:
            int: value, raised to 0 or lowered to maximum if needed.
        """
        return max(0, min(value, maximum))

    def change_health(self, health_change = 0, stamina_change = 0):
        """Change health and stamina, keeping both within their limits.

        Author: Bohan Ma
        Technique: none

        Args:
            health_change (int): amount to add to health (negative to
                remove).
            stamina_change (int): amount to add to stamina (negative to
                remove).

        Returns:
            tuple of (int, int): how much health and stamina actually
            changed after limits were applied.

        Side effects:
            Updates self.health and self.stamina.
        """
        old_health = self.health
        old_stamina = self.stamina
        self.health = self.current(self.health + health_change, self.max_health)
        self.stamina = self.current(self.stamina + stamina_change, self.max_stamina)
        return self.health - old_health, self.stamina - old_stamina

    def _is_dead(self):
        """Check whether health has reached 0.

        Author: Bohan Ma
        Technique: none

        Returns:
            bool: True if health is 0, otherwise False.
        """
        return self.health ==0

    def __str__(self):
        """Show health and stamina as text, like "HP 80/90 | Stamina 50/100".

        Author: Bohan Ma
        Technique: magic methods other than __init__()

        Returns:
            str: the player's current and maximum health and stamina.
        """
        return (f"HP {self.health}/{self.max_health} | "
                f"Stamina {self.stamina}/{self.max_stamina}")

class Status:
    """
    Tracks every buff/debuff and state on the player (poisoned, exhausted...).
    Holds a Health object and changes it only through Health's methods.
    All effects and thresholds come from the data file.
    
    Author: Bohan Ma
    Technique: none
    """

    def __init__ (self, health_obj, data):
        """Create a Status tracker for a player's effects and states.

        Author: Bohan Ma
        Technique: none

        Args:
            health_obj (Health): the player's Health object, changed only
                through its methods.
            data (dict): effect and state rules, with "effects" and
                "states" dicts from the effects data file.
        """
        self.health_obj = health_obj
        self.effect_rules = data["effects"]
        self.state_rules = data["states"]
        self.effects = {}     # name -> {"turns": turns left, "stacks": stacks}
        self.states = set()

    def take_turn(self, new_effects):
        """
        Run one turn of effects.
        
        Author: Bohan Ma
        Technique: composition of two custom classes

        Args:
            new_effects (list of str): names of the effects caused by this
                turn's action, e.g. ["poisoned", "crafting_cost"].

        Returns:
            dict: how much health and stamina changed, which effects
                started and ended, and whether health reached 0.

        Side effects:
            Updates this Status's effects and states, and changes health
            and stamina through Health.change_health().
        """
        # 1. Save current health, stamina, and effect names
        start_names = set(self.effects) | self.states
        start_health = self.health_obj.health
        start_stamina = self.health_obj.stamina

        # 2. Add new effects
        for name in new_effects:
            rule = self.effect_rules[name]
            for other in rule["cancels"]:
                self.effects.pop(other, None)
            if name not in self.effects:
                self.effects[name] = {"turns": rule["duration"], "stacks": 1}
            elif rule["on_repeat"] == "reset":
                self.effects[name]["turns"] = rule["duration"]
            elif rule["on_repeat"] == "stack":
                self.effects[name]["stacks"] += 1
            # "nothing": leave it as it is
        middle_names = set(self.effects) | self.states

        # 3. Add up all changes, then send the totals to Health in one call
        health_total = 0
        stamina_total = 0
        for name, info in self.effects.items():
            health_total += self.effect_rules[name]["health"] * info["stacks"]
            stamina_total += self.effect_rules[name]["stamina"] * info["stacks"]
        for state in self.states:
            health_total += self.state_rules[state]["health"]
            stamina_total += self.state_rules[state]["stamina"]
        self.health_obj.change_health(health_total, stamina_total)

        # 4. Check thresholds (new states only start working next turn)
        for state, rule in self.state_rules.items():
            value = (self.health_obj.health if rule["stat"] == "health"
                     else self.health_obj.stamina)
            if value < rule["below"]:
                self.states.add(state)
            else:
                self.states.discard(state)

        # 5. Count down every effect and remove the ones that ran out
        for name in list(self.effects):
            self.effects[name]["turns"] -= 1
            if self.effects[name]["turns"] == 0:
                del self.effects[name]
        end_names = set(self.effects) | self.states

        # 6. Set operations: which effects started and which ended
        started = (middle_names | end_names) - start_names
        ended = (start_names | middle_names) - end_names

        return {
            "health_change": self.health_obj.health - start_health,
            "stamina_change": self.health_obj.stamina - start_stamina,
            "started": started,
            "ended": ended,
            "health_zero": self.health_obj._is_dead(),
        }

# ------------- Character Progression (Kasra) -------------

class Player:
    """A player character in the game.
    
    Author: Kasra Pourreza-Djourshari
    Technique: none


    Built from a role's starting data in the campaign's classes data
    file. Holds everything the game's mechanics read and update.

    Attributes:
        name (str): the name the player chose.
        role (str): the chosen role, such as "archer".
        stats (dict of str: int): stat names and their values.
        items (dict of str: int): item names and how many of each.
        skill_levels (dict of str: int): skill names and their levels.
        skill_xp (dict of str: int): skill names and total XP earned.
        level (int): the player's overall level.
        xp (int): general XP from tasks.
        gold (int): how much gold the player has.
        vitals (Health): the player's health and stamina.
        status (Status): the player's active effects and states.
    """
    def __init__(self, name, role, role_data, effect_data):
        self.name = name
        self.role = role
        self.stats = dict(role_data["starting_stats"])
        self.items = dict(role_data["starting_items"])
        self.skill_levels = {}
        self.skill_xp = {}
        for skill in role_data["starting_skills"]:
            self.skill_levels[skill] = 1
            self.skill_xp[skill] = 0
        self.level = 1
        self.xp = 0
        self.gold = 0
        self.vitals = Health(role_data["max_health"], role_data["max_stamina"])
        self.status = Status(self.vitals, effect_data)
        
def character_progression(player, skill_name,xp_amount, skill_xp_needed):
    """Handles how a player gains experience in a skill and levels up that
    skill when enough experience is earned.
    
    Author: Kasra Pourreza-Djourshari
    Technique: none


    Args:
        player (Player): the player whose skill is being trained.
            Must have skill_levels and skill_xp attributes.
        skill_name (str): name of the skill being trained.
        xp_amount (int): how much XP was earned.
        skill_xp_needed (dict of str: list of int): a dictionary where the
            keys are skill names and the values are lists of the total XP
            needed to reach each level of that skill. Index 0 is level 1,
            index 1 is level 2, and so on. The length of the list is the
            skill's max level.

    Returns:
        int: the number of levels skill_name gained. Returns 0 if no
        levels were gained.

    Side effects:
        Changes the amount of XP stored for skill_name in the player's
        skill_xp, and increases the level of skill_name in the player's
        skill_levels for each level gained.
    """
    
    player.skill_xp[skill_name] = player.skill_xp.get(skill_name, 0) + xp_amount
    
    thresholds = skill_xp_needed[skill_name]
    
    current_lvl = player.skill_levels.get(skill_name, 1)
    
    levels_gained = 0
    
    while current_lvl < len(thresholds):
        
        if player.skill_xp[skill_name] >= thresholds[current_lvl]:
            current_lvl += 1
            levels_gained += 1
            
        else:
            break
        
    player.skill_levels[skill_name] = current_lvl
    return levels_gained

def choose_role(class_data, effect_data):
    """Let the player pick a role and name, then build their Player.
    
    Author: Kasra Pourreza-Djourshari
    Technique: f-strings containing expressions


    Shows a numbered list of every role in class_data, then asks the
    player to enter a number until they choose a valid one. Then asks
    for a name until the player enters one that isn't empty.

    Args:
        class_data (dict of str: dict): roles from the classes data file.
            Each value has "name", "description", "starting_stats",
            "starting_items", "starting_skills", "max_health" and
            "max_stamina".
        effect_data (dict): effect and state rules for the Status system.

    Returns:
        Player: the new player, built from the chosen role's data.

    Side effects:
        Prints the role menu and error messages, and reads the player's
        input.
    """
    role_keys = list(class_data.keys())

    print("\nChoose your role:")
    for number, key in enumerate(role_keys, 1):
        role = class_data[key]
        print(f"  {number}. {role['name']} - {role['description']}")

    chosen = None
    while chosen is None:
        answer = input("> ").strip()
        if answer.isdigit() and 1 <= int(answer) <= len(role_keys):
            chosen = role_keys[int(answer) - 1]
        else:
            print("That's not one of the options. Try again.")

    name = ""
    while name == "":
        name = input("What is your name? ").strip()
        if name == "":
            print("Your name can't be empty.")

    return Player(name, chosen, class_data[chosen], effect_data)
    

## ------------- Game Runner (Kasra) -------------

def load_campaign(folder):
    """Load every data file in a campaign folder into one dict.
    
    Author: Kasra Pourreza-Djourshari
    Technique: use of json.load()


    Args:
        folder (str): path to the campaign folder, ending in "/",
            such as "campaigns/demo/".

    Returns:
        dict of str: dict: each file's data, keyed by file name
        (without ".json"), such as data["classes"] or data["npcs"].
        Each NPC's dialogue keys are converted from strings to ints.
    """
    data = {}
    file_names = (["campaign","classes", "skills", "npcs", "tasks", "recipes",
                   "effects","gather"])
    for name in file_names:
        with open(folder + name + ".json", "r", encoding="utf-8") as f:
            data[name] = json.load(f)
    
    for npc in data["npcs"].values():
        new = {}
        for key, value in npc["dialogue"].items():
            new[int(key)] = value
        npc["dialogue"] = new
        
    return data

def ask_number(prompt, highest_num):
    """Ask for a number from 1 to highest. Returns None if blank.
    
    Author: Kasra Pourreza-Djourshari
    Technique: none
    
    Args:
        prompt (str): the text shown before the player types.
        highest_num (int): the largest valid choice.

    Returns:
        int or None: the number the player chose, or None if they
        pressed Enter without typing anything.

    Side effects:
        Reads input and prints an error message for invalid input.
    """
    while True:
        answer = input(prompt).strip()
        if answer == "":
            return None
        if answer.isdigit() and 1 <= int(answer) <= highest_num:
            return int(answer)
        print(f"Enter a number from 1 to {highest_num}, or press Enter to go back.")
        
def award_skill_xp(player, skill, amount, data):
    """Give the player XP in a skill and print any level-ups.
    
    Author: Kasra Pourreza-Djourshari
    Technique: none

    Args:
        player (Player): the player earning XP.
        skill (str): name of the skill, such as "crafting".
        amount (int): how much XP was earned.
        data (dict): all campaign data; uses the skill thresholds in
            data["skills"].

    Side effects:
        Updates the player's skill XP and level through
        character_progression, and prints the XP gained and any new
        level.
    """
    gained = character_progression(player, skill, amount,
                                       data["skills"])
    print(f"  +{amount} {skill} XP")
    if gained:
        print(f" {skill.title()} is now level "
              f"{player.skill_levels[skill]}!")

# ------------- Menu Functions -------------

# talk (Nathan)
def talk(player, active_tasks, data):
    """
    Start a conversation with a NPC
    
    Author: Nathan Figueira
    Technique: none
    
    Args:
        player (Player): Player interacting with a NPC and all the stats
        active_tasks(list): a list of tasks currently assigned to a player
        data (dict): data of NPC from a file
    Side effects:
        Prints NPC response and task to the console and player status is updated
        with new task and can also change the unlocking if dialouge for a 
        character unlocking more of the NPC dict
    """
    
    npcs=list(data["npcs"])
    if not npcs:
        print("There is no one to talk to.")
        return

    print("\nWho do you want to talk to?")
    number=1
    for npc_id in npcs:
        print(f"\n{number}. {data['npcs'][npc_id].get('name', npc_id)}")
        number+=1
    picked= ask_number("Response: ", len(npcs))
    if picked is None:
        return

    npc= data["npcs"][npcs[picked-1]]
    name=npc.get("name", npcs[picked-1])
    dialogue =npc["dialogue"]
    if npc.get("greeting"):
        print(f"\n{name}: {npc['greeting']}")

    while True:
        shown=[key for key, option in dialogue.items() if option.get("available", True)]
        if not shown:
            print(f"\n{name} has nothing more to say.")
            return

        suggestion=suggest_option(dialogue, player)
        print()
        number=1
        for key in shown:
            line= f"\n{number}. {dialogue[key]['text']}"
            missing=incomplete_requirements(dialogue[key], player)
            if missing:
                line+= f"\n[needs: {', '.join(missing)}]"
            if key==suggestion:
                if dialogue[key].get("task") is not None:
                    line+= "\t(Task Option)"
                else:
                    line+="\t (Explore Option)"
            print(line)
            number+= 1

        picked=ask_number("Response: ", len(shown))
        if picked is None:
            print(f"You end the conversation with {name}.")
            return

        chosen_key=shown[picked-1]
        response, task =dialogue_and_choice(dialogue, chosen_key, player)
        print(f"\n{name}: {response}")

        if task is not None:
            dialogue[chosen_key]["available"]=False
            if task not in active_tasks:
                active_tasks.append(task)
                if isinstance(task, dict):
                    label= task.get("name", task)
                else:
                    label=task
                print(f"New task: {label}")
            print("\nYou head off to get started. (Use ' 4. Turn in task' when you're done.)")
            return

#craft (Akhila)
def craft(player,data):
    """
    Allows player to craft a new weapon through the recipe
    and check if it passes the requiremnts given
    
    Author: Akhila Bhuvanagiri
    Technique: none

    Args:
        player(Player)- checks invetory and crafting skill
        data(dict)- data used to check crafting experience

    Returns:
        None

    Side effects:
        Can change players invetory depending on if crafting
        was successful or not

    """
    item_skill_level = data["recipes"]["skill_levels"]
    item_materials = data["recipes"]["materials"]

    recipes = list(item_skill_level.keys())
    
    print("\nWhat would you like to craft?")
    print("1. Craft a weapon")
    print("2. Check required materials")

    picked = ask_number("Choose an option (1-2): ", 2)

    if picked is None:
        return

    if picked == 2:
        print("\nWhich weapon would you like to check?")

        for number, item in enumerate(recipes, 1):
            print(str(number) + ". " + item.title())
            
        check = ask_number("Choose a weapon: ", len(recipes))
        
        if check is None:
            return

        item_desired = recipes[check - 1]
        plan_crafting(player, item_desired, item_materials)
        return

    print("\nWhat would you like to craft?")

    for number, item in enumerate(recipes, 1):
        print(str(number) + ". " + item.title())

    two_picked = ask_number("Choose a weapon (number in list): ", len(recipes))
    
    if two_picked is None:
        return

    item_desired = recipes[two_picked - 1]
    amount = ask_number("How many would you like to craft:", 10)
    if amount is None:
        return
    skill_level = player.skill_levels.get("crafting", 1)

    success = crafting(
        skill_level,
        player.items,
        item_desired,
        item_skill_level,
        item_materials,
        amount=amount
    )

    if success:
        print("\nYou successfully crafted " + str(amount) + " " + item_desired + "!")
        xp_amount = data["recipes"]["xp"][item_desired] * amount
        award_skill_xp(player, "crafting", xp_amount, data)

    else:
        print("\nYou cannot craft this item.")
        print("Check your crafting level and materials.")


def turn_in_tasks(player, active_tasks, tracker, data):
    """
    turn in completed tasks and receive rewards
    
    Author: Justin Cunningham
    Technique: sequence unpacking

    Args:
        player (Player): Player object containing player
            progression, inventory, and other attributes.
        active_tasks (list): List of tasks currently assigned
            to the player.
        tracker (TaskCompletion): Tracks completed tasks and
            handles task completion.
        data (dict): Game data containing task requirements
            and rewards.

    Returns:
        None: Returns if the player cancels or has no active tasks.

    Side Effects:
        Removes completed tasks from active_tasks,
        updates player progression, and displays task rewards.
    """

    if not active_tasks:
        print("\nYou have no active tasks to turn in.")
        return
        
    print("\n========== TURN IN TASKS ==========")

    for number, task in enumerate(active_tasks, start=1):
        if isinstance(task, dict):
            task_label = task.get("name", "Unnamed task")
        else:
            task_label = task

        print(f"{number}. {task_label}")

    choice = ask_number(
        "Choose a task to turn in: ", len(active_tasks)
    )

    if choice is None:
        return

    if choice < 1 or choice > len(active_tasks):
        print("\nInvalid task selection.")
        return

    selected_task = active_tasks[choice - 1]

    if isinstance(selected_task, dict):
        task_name = selected_task.get(
            "name", selected_task.get("id")
        )
    else:
        task_name = selected_task

    if task_name is None:
        print("\nTask information could not be found.")
        return

    if isinstance(selected_task, dict) and (
        "requirements" in selected_task
        or "rewards" in selected_task
    ):
        task_data = selected_task
    else:
        task_data = data.get("tasks", {}).get(task_name, {})

    if not task_data:
        print("\nTask information could not be found.")
        return

    task_requirements = task_data.get("requirements", {})
    task_rewards = task_data.get("rewards", {})

    completed = tracker.complete_task(
        task_name, player, task_requirements, task_rewards
    )
    
    if not completed:
        print("\nYou do not meet the requirements for this task.")
        return

    active_tasks.remove(selected_task)

    print(f"\nYou successfully completed: {task_name}!")

    xp_reward = task_rewards.get("xp", 0)
    print(f"XP earned: {xp_reward}")

    gold_reward = task_rewards.get("gold", 0)
    print(f"Gold earned: {gold_reward}")

    reward_items = task_rewards.get("items", {})

    if reward_items:
        print("\nItems received:")

        for item, amount in reward_items.items():
            print(f"- {item}: {amount}")

    for skill, amount in task_rewards.get("skill_xp", {}).items():
        award_skill_xp(player, skill, amount, data)

    print("\nTask successfully turned in!")

# show_status (Bohan)
def show_status(player, active_tasks, data):
    """
    Print the player's health, stamina, effects, items, skills, gold
    and active tasks. Checking status does not use a turn.

    Args:
        player (Player): the player to show. Uses player.vitals,
            player.status, player.items, player.skill_levels,
            player.skill_xp, player.level, player.xp and player.gold.
        active_tasks (list): tasks the player has picked up but not
            turned in yet, as names (str) or task dicts.
        data (dict): all campaign data; uses the XP thresholds in
            data["skills"] to show how much XP the next level needs.

    Side effects:
        Prints the status screen.
    """
    print(f"\n========== {player.name.upper()} ==========")
    print(player.vitals)
    print(f"Level {player.level} | XP {player.xp} | Gold {player.gold}")

    effects = [f"{name} ({info['turns']} turns left)"
               for name, info in player.status.effects.items()]
    effects += sorted(player.status.states)
    print("Effects: " + (", ".join(effects) if effects else "none"))

    print("\nItems:")
    if not player.items:
        print("  none")
    for item, amount in sorted(player.items.items()):
        print(f"  {item}: {amount}")

    print("\nSkills:")
    for skill, level in sorted(player.skill_levels.items()):
        xp = player.skill_xp.get(skill, 0)
        thresholds = data["skills"].get(skill, [])
        if level < len(thresholds):
            print(f"\t{skill}: level {level} ({xp}/{thresholds[level]} XP)")
        else:
            print(f"\t{skill}: level {level} ({xp} XP, max level)")

    print("\nActive tasks:")
    if not active_tasks:
        print("  none")
    for task in active_tasks:
        name = task.get("name", "Unnamed task") if isinstance(task, dict) else task
        print(f"  - {name}")

# gather (Kasra)
def gather(player, data):
    """Let the player pick a place and gather random materials there.
    
    Author: Kasra Pourreza-Djourshari
    Technique: none

    Shows a numbered list of places from the gather data file. For each
    material at the chosen place, rolls against its chance to decide
    whether the player finds it.

    Args:
        player (Player): the player who is gathering.
        data (dict): all campaign data. data["gather"] maps each place
            name to a dict of material names, where each value is a
            list of [amount (int), chance (float from 0 to 1)].

    Returns:
        list of str: ["gathering"], the effect this action causes, or
        None if the player backed out without picking a place.

    Side effects:
        Adds any found materials to player.items and prints what the
        player found.
    """
    
    cost = -data["effects"]["effects"]["gathering"]["stamina"]
    if player.vitals.stamina < cost:
        print("\nYou're too tired to gather. Rest first.")
        return None
    
    print("\nWhere do you want to gather?")
    places = list(data["gather"].keys())
    for number, place in enumerate(places, 1):
        print(f"  {number}. {place}")
        
    picked = ask_number("> ", len(places))     
    if picked == None:
        return None
    place = places[picked - 1]
    
    found_any = False
    materials = data["gather"][place]
    for material, (amount, chance) in materials.items():
        if random.random() < chance:
            player.items[material] = player.items.get(material, 0) + amount
            print(f" found {amount} {material} ")
            found_any = True
            
    if found_any == False:
        print("\nFound nothing")
    return ["gathering"]
        
#------------- Game Loop (Kasra) -------------
        
def game_loop(player, data):
    """Run the game until the player quits, dies, or wins.
    
    Author: Kasra Pourreza-Djourshari
    Technique: none

    Each turn shows the menu, runs the action the player picks, then
    runs one turn of effects. Checking status does not use a turn.

    Args:
        player (Player): the player character.
        data (dict): all campaign data loaded by load_campaign.

    Side effects:
        Prints the menu and results, reads the player's input, and
        changes the player through each menu action.
    """
    tracker = TaskCompletion()
    active_tasks = []
    win_task = data["campaign"]["win_task"]

    while True:
        print("\n1. Gather  2. Talk  3. Craft  4. Turn in task  5. Status  6. Rest  7. Quit")
        choice = ask_number("> ", 7)
        new_effects = []

        if choice == 1:
            new_effects = gather(player, data)
            if new_effects is None:
                continue
        elif choice == 2:
            talk(player, active_tasks, data)
        elif choice == 3:
            craft(player, data)
        elif choice == 4:
            turn_in_tasks(player, active_tasks, tracker, data)
        elif choice == 5:
            show_status(player, active_tasks, data)
            continue
        elif choice == 6:
            print("\nYou rest for a while.")
            new_effects = ["rested"]
        elif choice == 7:
            print("\nThanks for playing!")
            return
        else:
            continue

        result = player.status.take_turn(new_effects)

        if result["health_zero"]:
            print("\nYou have died. Game over.")
            return
        if win_task in tracker.completed_tasks:
            print(f"\n{data['campaign']['win_message']}")
            return
        
        
        
def main():
    """Load the demo campaign, create the player, and run the game."""
    data = load_campaign("campaigns/demo/")
    player = choose_role(data["classes"], data["effects"])
    game_loop(player, data) 
    
if __name__ == '__main__':
    main()
        
