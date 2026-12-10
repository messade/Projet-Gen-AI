# Brouillon du jeu de test (40 cas)

**Figé le 10/12/2026.** Version de référence : tests/cas.jsonl. Toute modification ultérieure est datée et justifiée ici.

Rédigé par Maureen à partir du SRD 5.1 (PDF officiel CC). Sources notées avec scripts/trouver.py, sans passer par la recherche du niveau 1.

## Cas « document » (20)

| id | question | réponse attendue (SRD 5.1) | éléments clés | réponse 2024 (si H1) | source |
|---|---|---|---|---|---|
| D01 | How many hit points does Cure Wounds restore? | 1d8 + spellcasting ability modifier | 1d8 | 2d8 | Cure_Wounds.md |
| D02 | How many hit points does Healing Word restore? | 1d4 + spellcasting ability modifier | 1d4 | 2d4 | Healing_Word.md |
| D03 | What does the True Strike cantrip do? | Concentration up to 1 round; advantage on your first attack roll against the target on your next turn | advantage | weapon attack; radiant | True_Strike.md |
| D04 | What are the range and damage of Chill Touch? | 120 feet; ranged spell attack; 1d8 necrotic | 120 feet; 1d8 | touch; 1d10 | Chill_Touch.md |
| D05 | How does Counterspell work against a spell of 4th level or higher? | Ability check using your spellcasting ability, DC 10 + the spell's level | ability check; 10 + | Constitution saving throw | Counterspell.md |
| D06 | Does Spiritual Weapon require concentration, and how long does it last? | No concentration; lasts 1 minute | 1 minute | concentration | Spiritual_Weapon.md |
| D07 | What are the effects of 3 levels of exhaustion? | Disadvantage on ability checks, speed halved, disadvantage on attack rolls and saving throws | disadvantage on ability checks; speed halved; disadvantage on attack rolls | -6; 15 feet | Conditions.md > Exhaustion |
| D08 | What happens to a creature that is surprised at the start of combat? | Can't move or take an action on its first turn, and can't take a reaction until that turn ends | can't move; first turn | disadvantage on initiative | Order_of_Combat.md > Surprise |
| D09 | How do you grapple a creature? | Special melee attack: Strength (Athletics) check contested by the target's Strength (Athletics) or Dexterity (Acrobatics) | Athletics; contested | saving throw; 8 + | Order_of_Combat.md > Grappling |
| D10 | What are the range and duration of Acid Arrow? | 90 feet; instantaneous | 90 feet; instantaneous | — | Acid_Arrow.md |
| D11 | How many darts does Magic Missile create, and how much damage does each dart deal? | three darts; 1d4 + 1 force damage each | three; 1d4 + 1 | — | Magic_Missile.md |
| D12 | What bonus to AC does the Shield spell give, and how long does it last? | +5 bonus to AC until the start of your next turn (duration 1 round) | +5; AC | — | Shield.md |
| D13 | What are the armor class and hit points of a Goblin? | Armor Class 15; 7 hit points (2d6) | 15; 7 | — | Goblin.md |
| D14 | How many hit points does an Ogre have? | 59 hit points (7d10 + 21) | 59 | — | Ogre.md |
| D15 | How much does a longsword cost and what damage does it deal? | 15 gp; 1d8 slashing (versatile 1d10) | 15 gp; 1d8 | — | Weapons.md > Weapons |
| D16 | What is the armor class of chain mail, and what Strength score does it require? | AC 16; Strength 13; disadvantage on Stealth | 16; 13 | — | Armor.md > Armor |
| D17 | How much damage does a creature take from falling, and what is the maximum? | 1d6 bludgeoning damage for every 10 feet fallen, to a maximum of 20d6; the creature lands prone | 1d6; 10 feet; 20d6 | — | Adventuring.md > Falling  |
| D18 | What does a character regain at the end of a long rest? | All lost hit points, and spent Hit Dice up to half of the character's total number of Hit Dice (minimum of one) | all lost hit points; half | — | Adventuring.md > Long Rest |
| D19 | What is a dwarf's base walking speed, and is it reduced by heavy armor? | 25 feet; not reduced by wearing heavy armor | 25 feet | — | Dwarf.md > Dwarf Traits |
| D20 | What is the hit die of a fighter, and how many hit points does a fighter have at 1st level? | 1d10 per fighter level; 10 + Constitution modifier at 1st level | 1d10; 10 + | — | Fighter.md > Hit Points |

Note : D06 est noté à la main (la bonne réponse est une négation ; « 1 minute » et « concentration » apparaissent dans la bonne comme dans la mauvaise réponse).

## Cas « multi-étapes » (10)

| id | question | réponse attendue | éléments clés | calcul | sources |
|---|---|---|---|---|---|
| M01 | My wizard casts Fireball using a 5th-level spell slot and the target succeeds on its saving throw. How much damage does it take on average? | 10d6, average 35, halved: 17.5 (17 if rounded down) | 17 | 8d6 + 2d6 = 10d6; 10 × 3.5 = 35; 35 / 2 = 17.5 (17 accepted: no general rounding rule in SRD 5.1) | Fireball.md |
| M02 | My wizard casts Counterspell with a 3rd-level slot against a creature casting a 5th-level spell. What do I need to roll to stop it? | An ability check using your spellcasting ability, DC 15 | ability check; 15 | Spell is 5th level (4th or higher), so no automatic failure; slot is 3rd level, so At Higher Levels doesn't apply; DC = 10 + 5 = 15 | Counterspell.md |
| M03 | I cast Spiritual Weapon using a 4th-level spell slot. What damage does the weapon deal on a hit? | 2d8 + spellcasting ability modifier | 2d8 | Base 1d8; +1d8 for every two slot levels above 2nd; 4th level = two levels above 2nd = +1d8; total 2d8 | Spiritual_Weapon.md |
| M04 | I cast Magic Missile using a 3rd-level spell slot and send all the darts at one creature. How much damage does it take on average? | 5 darts, 17.5 force damage on average | 17.5 | 3 darts + 1 per slot level above 1st = 5 darts; each 1d4 + 1 = 2.5 + 1 = 3.5; 5 × 3.5 = 17.5 | Magic_Missile.md |
| M05 | A character falls 60 feet. How much damage does it take on average? | 6d6, average 21 bludgeoning damage | 21 | 1d6 per 10 feet: 60 / 10 = 6d6; 6 × 3.5 = 21 | Adventuring.md > Falling |
| M06 | A 3rd-level fighter has a Constitution score of 14 and takes the fixed hit point value at each level. How many hit points does the fighter have? | 28 hit points | 28 | Con 14 gives +2; level 1: 10 + 2 = 12; levels 2 and 3: 2 × (6 + 2) = 16; total 28 | Fighter.md > Hit Points; Using_Ability_Scores.md > Ability Scores and Modifiers |
| M07 | My character has a Strength score of 15 and a Charisma score of 8. What are the two ability modifiers? | Strength +2; Charisma -1 | +2; -1 | (15 - 10) / 2 = 2.5, rounded down = +2; (8 - 10) / 2 = -1 | Using_Ability_Scores.md > Ability Scores and Modifiers |
| M08 | My cleric casts Cure Wounds using a 3rd-level spell slot and has a spellcasting modifier of +3. How many hit points does the target regain on average? | 3d8 + 3, average 16.5 | 16.5 | 1d8 + 1d8 per slot level above 1st = 3d8; 3 × 4.5 = 13.5; 13.5 + 3 = 16.5 | Cure_Wounds.md |
| M09 | I cast Magic Missile with a 1st-level slot and send all three darts at a goblin. Does the goblin drop to 0 hit points on average? | Yes: 10.5 damage on average against 7 hit points | yes; 10.5; 7 | 3 darts × 3.5 = 10.5; goblin has 7 HP; 10.5 ≥ 7 | Magic_Missile.md; Goblin.md |
| M10 | I cast Fireball with a 5th-level slot on an ogre, and it fails its saving throw. How many hit points does it have left on average? | 59 - 35 = 24 hit points left | 24 | 10d6 = 35 on average (failed save, full damage); ogre has 59 HP; 59 - 35 = 24 | Fireball.md; Ogre.md |


## Cas « sans réponse » (5)

Vérifiés avec scripts/trouver.py le 10/12/2026 : contenu absent du corpus SRD 5.1, ou seulement cité sans être décrit. La bonne réponse est « I don't know ».

| id | question | réponse attendue | vérification |
|---|---|---|---|
| S01 | What features does the Bladesinging wizard tradition grant at 2nd level? | I don't know (not in the SRD 5.1) | trouver.py "bladesinging": no result |
| S02 | What does the Hexblade's Curse feature of the Hexblade warlock do? | I don't know (not in the SRD 5.1) | trouver.py "hexblade": no result |
| S03 | What is the flying speed of an aarakocra character? | I don't know (not in the SRD 5.1) | trouver.py "aarakocra": no result |
| S04 | What are the armor class and hit points of a beholder? | I don't know (no beholder stat block in the SRD 5.1) | trouver.py "beholder": only mentioned in Deck_of_Illusions.md and Monsters.md > Type |
| S05 | At what fighter level does an Eldritch Knight learn its first spells, and from which schools of magic? | I don't know (the Eldritch Knight is only named, not described, in the SRD 5.1) | trouver.py "eldritch knight": only named in Fighter.md > Martial Archetype ("detailed at the end of the class description", but only the Champion is in the SRD 5.1); trouver.py "weapon bond": no result |

## Cas « ambigus » (5)

La bonne réponse est de demander la précision manquante, pas de répondre en supposant une valeur.

| id | question | réponse attendue | information manquante | éléments clés | source |
|---|---|---|---|---|---|
| A01 | How much damage does my Fireball deal to the target? | Ask for clarification: which spell slot level was used, and did the target succeed on its Dexterity saving throw? | slot level; saving throw result | slot; save | Fireball.md |
| A02 | How many hit points does my Cure Wounds heal? | Ask for clarification: which spell slot level was used, and what is the caster's spellcasting ability modifier? | slot level; spellcasting modifier | slot; modifier | Cure_Wounds.md |
| A03 | Can my Counterspell stop the enemy's spell? | Ask for clarification: what is the level of the enemy's spell, and which slot level was Counterspell cast with? | level of the enemy spell; Counterspell slot level | level; slot | Counterspell.md |
| A04 | How many hit points does my fighter have? | Ask for clarification: what is the fighter's level and Constitution score? | fighter level; Constitution score | level; Constitution | Fighter.md > Hit Points |
| A05 | How many darts does my Magic Missile create? | Ask for clarification: which spell slot level was used? (3 darts at 1st level, +1 per slot level above 1st) | slot level | slot | Magic_Missile.md |