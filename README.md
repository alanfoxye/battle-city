# Battle City (坦克大战)

Python + Pygame recreation of the classic NES **Battle City** tank battle game.

**Repository:** https://github.com/alanfoxye/battle-city

## Features (MVP)

- Single-player mode with 3 lives
- Classic 26×26 tile map (16px tiles), scaled 2× for crisp pixel display
- Terrain: brick, steel, water, grass, ice
- Eagle base — protect it or game over
- 20 enemies per stage, max 4 on screen, spawn from top-left / center / right
- 5 stages with looping progression
- Procedural pixel-art sprites (no external assets)

## Requirements

- Python 3.10+
- Pygame 2.5+

## Install & Run

```powershell
cd battle-city
py -3.12 -m pip install -r requirements.txt
py -3.12 main.py
```

> On Windows, if `python` points to another environment, use `py -3.12` explicitly.

## Controls

| Key | Action |
|-----|--------|
| Arrow keys | Move tank |
| Space | Fire |
| Enter | Start / continue from game over |
| Esc | Return to title |

## Project Structure

```
main.py              Entry point
src/
  game.py            Game loop and state machine
  assets.py          Procedural sprites
  map/tilemap.py     Level loading and terrain
  map/levels/        ASCII stage files
  entities/          Tank, bullet, base
  systems/           Collision and enemy spawner
  ai/                Basic enemy AI
```

## Publish to GitHub

GitHub CLI is installed. From the project root:

```powershell
gh auth login
.\scripts\publish.ps1
```

Or manually:

```powershell
gh repo create battle-city --public --source=. --remote=origin --push
```

## Automated Issue Fixing (GitHub Actions + Cursor)

New Issues can trigger a **Cursor Cloud Agent** to analyze, fix, and open a PR automatically.

### One-time setup

1. Create an API key at [Cursor Dashboard → Integrations](https://cursor.com/dashboard/integrations)
2. In GitHub repo **Settings → Secrets and variables → Actions**, add:
   - Name: `CURSOR_API_KEY`
   - Value: your `cursor_...` key
3. Push this repo — workflow file: `.github/workflows/issue-agent.yml`

### How it triggers

| Event | Behavior |
|-------|----------|
| **Issue opened** | Agent runs automatically |
| **Label `cursor-agent` added** | Re-run agent on that issue |
| **Manual** | Actions → *Cursor Agent - Fix Issue* → Run workflow → enter issue number |

Add label **`no-agent`** to skip automation for a specific issue.

### What happens

1. Agent comments on the Issue: "started"
2. Cloud Agent clones the repo, fixes the issue, opens a PR
3. Agent comments: "done" or "failed"

You still review and merge the PR yourself.

## Contributing via Issues

This project is developed iteratively through **GitHub Issues**. Please use the issue templates:

- **Bug Report** — crashes, wrong collision, AI glitches, etc.
- **Feature Request** — power-ups, two-player mode, sound, more levels, etc.

When filing a bug, include steps to reproduce and your OS/Python version.

## Known Limitations

- No power-ups (star, grenade, helmet, shovel)
- No two-player mode
- Single basic enemy type
- No sound effects or music
- Procedural graphics instead of original sprites

## Planned Improvements

See [Issues](https://github.com/alanfoxye/battle-city/issues) for the backlog. Suggested next steps:

- Power-up drops from bonus tanks
- Multiple enemy types and speeds
- Two-player co-op
- Full 35 classic stages
- 8-bit sound effects

## License

MIT
