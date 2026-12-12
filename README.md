Due: 12/11/2026

**Members**:

Akhila Bhuvanagiri  
Justin Cunningham  
Nathan Figueira  
Bohan Ma  
Kasra Pourreza-Djourshari

**Group Name**: Iron (Fe)  
**File purpose:**

campaign.json: The file stores the game's name and load. It holds the information for the main story, introduction, beginning and end screen, and what the end goal of the game is.

classes.json: The file stores the different classes the player can choose from when they make their character. It determines the attributes of the player like the starting items, health, stamina, dexterity, wisdom, strength, and skills.

effects.json: The file stores the effects that can be on the player/the state the player is in. The state of the player effects the health and stamina of the player based on what is happening, 

gather.json: The file stores the locations a player can go to get materials and the resources that can be collected from that area including the amount.

npcs.json: The file stores dialogue and interactions with different NPCs. When a character wants to talk to someone this file holds the responses and tasks that could be available depending on the player's progression. 

recipes.json: The file stores the players skill level, materials and xp for different parts of the game. 

skills.json: The file stores different skills the players unlock when they level up and gain xp.

tasks.json: The file stores quests that can be given to the player which includes the title of the quest, requirements for the quest, and the rewards when the quest is completed.

final\_project.py: Main engine of the game which is a text RPG. This file connects all the files together. Connects all the mechanics of the game so it can be run which include conversation, completing tasks, and managing the players progression and status. 

collaborative.py: Putting our names to make sure our git repository was working and we could push and pull from it.

**How to run the program:**  
python final\_project.py

**How to use the program:**  
After you load the game, pick a role that determines stats and items your character starts with, then you will choose a custom name. From here, you can have options to do many things like explore/gather, talk to NPCS, check your status, rest, craft, or quit the game from the corresponding number to the menu item. If you press enter without typing a number it will take you back to the menu. NPC’s can give you tasks to do and you can complete their requirments by gathering, or crafting and then turning in the task. Gathering will cost stamina so when low resting will recover stamina. For the demo campaign provided Trevor the III’s task will let you win the game. 

**Annotated bibliography:**

**“Correct Way of Loading JSON From File Into a Python Dictionary.” *Stack Overflow*, 5 June 2015, stackoverflow.com/questions/30667171/correct-way-of-loading-json-from-file-into-a-python-dictionary.**  
**Used to help make the load\_campaign function which loads all the external json files into the game**  
**Python Software Foundation. “Random — Generate Pseudo-Random Numbers.” *Python Documentation*, docs.python.org/3/library/random.html.**  
**Was used to help create the randomness in gather so that a random amount of material can be given to the player after going to gather every time.**  
**.**  
**W3Schools. “Python Random Random() Method.” *W3Schools*, www\.w3schools.com/python/ref\_random\_random.asp.**  
**Used to help randomness in gather so that the player gets a random amount of materials every time.**

**Attribution:**

| Method/Function | Primary Author | Techniques demonstrated |
| :---- | :---- | :---- |
| complete\_task() | Justin Cunningham | Set operations |
| turn\_in\_tasks() | Justin Cunningham | Sequence unpacking |
| crafting() | Akhila Bhuvanagiri | Optional Parameters |
| plan\_crafting() | Akhila Bhuvanagiri | Conditional expressions |
| incomplete\_requirements | Nathan Figueira | comprehensions or generator expressions |
| suggest\_option | Nathan Figueira | use of a key function (which can be a lambda expression) with one of the following commands: list.sort(), sorted(), min(), or max() |
| Health.\_\_str\_\_()  | Bohan Ma | Magic methods other than \_\_init\_\_()  |
| Status.take\_turn()  | Bohan Ma | Composition of two custom classes  |
| choose\_role | Kasra Pourreza-Djourshari | f-strings containing expressions |
| load\_campaign | Kasra Pourreza-Djourshari | Use of json.load() |
|  |  |  |

