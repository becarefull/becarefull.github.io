# Don't Eat the Poisoned Doner

A small arcade game made with Python and Pygame. Move left and right to catch good doners and avoid poisoned ones.

## Run the game

From the repository root:

```powershell
python -m pip install -r game/requirements.txt
python game/game.py
```

Use the left/right arrow keys or A/D to move. A good doner adds 10 points. Touching a poisoned doner costs one life. Press R to restart after Game Over, or Esc to quit.

## Version history

- **V1:** Player movement, falling good and poisoned doners, score, lives, and Game Over/restart.
- **V2:** Doners fall faster and spawn more frequently as score increases; a short pulsing sick animation follows poisoned-doner collisions.
- **V3:** A dedicated start screen, saved high score, and a clearer Game Over screen are added.

The Git tags `v1`, `v2`, and `v3` mark these milestones. Each tag points to the matching version's `game/game.py`.
