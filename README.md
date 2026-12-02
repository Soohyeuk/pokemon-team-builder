# Pokémon Team Builder

A local Python / Plotly Dash visualization for choosing the next member of a Pokémon team. Compare defensive type matchups and base stats, preview a candidate, and apply a change only when you are ready.

This is a separate final project extending [Pokémon Master Explorer](https://github.com/Soohyeuk/pokemon-master-explorer). It reuses the source CSV, Dash/Plotly foundation, and quiet green panel styling; team editing, matchup calculations, and candidate comparison are new.

## Run locally

Python 3.9+ is supported; the current setup was verified with Python 3.9. For a fresh installation:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Windows activation: `.venv\Scripts\activate`.

Open **http://127.0.0.1:8051**. Stop with Ctrl+C. To use another port: `python app.py --port 8052`.

`requirements.txt` pins the two application dependencies. `requirements-lock.txt` records the full environment used for validation and can be installed instead for exact reproduction. Internet is required for installation only; both datasets and all visual assets are local. No accounts, database, API key, or paid service are required.

## Example walkthrough

1. Click **Load example**, then **Reset filters**. The five-member example includes Charizard, Butterfree, Gyarados, Pikachu, and Venusaur, with slot 6 empty.
2. Inspect the Rock column: three members are weak, including two with a 4× multiplier. Click a cell in that column to focus the candidate chart on incoming Rock attacks.
3. Select **slot 2 (Butterfree)**. Search **Swampert** in the candidate picker (choose the base form).
4. Compare the preview: Rock-weak members change from 3 to 2, and Rock-resistant members from 0 to 1. Electric weakness changes from 3 to 2 and one Electric immunity is added. Grass weakness changes from 0 to 1, and Ground immunities fall from 3 to 2.
5. Compare stats: Speed falls from 70 to 60; Defense rises from 50 to 90; Special Defense from 80 to 90; HP from 60 to 100. This is a tradeoff, not an unconditional improvement.
6. **Cancel preview** leaves the team unchanged. **Replace member** commits it. Additions use **Add to team**; removal and clearing are separate controls.

The example is an illustrative, deliberately imperfect team, not a recommendation or competitive roster.

## Interactions

- Six slots; exact duplicate entries are prevented. Alternate forms remain separate and are not restricted by competitive species or Mega Evolution rules.
- Select a slot, then click a scatterplot point or search a name. The current heatmap remains unchanged while the proposed heatmap and member-count comparison show the preview.
- Filter by either type, generation, minimum Speed, and legendary status. Current team entries are excluded from candidates.
- Click a heatmap cell or use **Incoming attack focus**. Candidate colors and marker shapes indicate immunity, resistance, neutrality, or weakness to that type.
- **Only resistance / immunity** keeps candidates whose focused multiplier is below 1. With no focus selected, this control does not filter.
- Filter changes clear previews only when they exclude the selected candidate. **Reset filters** restores the full candidate pool without changing the team.
- The team, selected slot, and pending preview are saved in browser-local storage. Dropdown filters reset on reload. No team is sent to a remote service.

## Data and model

The bundled Barradas CSV contains 800 entries, 721 Pokédex numbers, and generations 1–6. Both primary and secondary types are retained. Numeric columns are parsed and Total is checked against the sum of the six stats. Blank secondary type means single-type; there is no imputation.

For each attacking type, the defensive multiplier is the product of its factors against the member's type(s). Summaries separately count weakness (>1), resistance (>0 and <1), immunity (=0), and neutral (=1). The visible summary shows the first three. Counts describe members, not combined team damage.

The type table is a bundled snapshot of PokéAPI's current efficacy table, retrieved December 2, 2026. The modern type chart (Generation VI onward) is applied consistently to every entry. Historical Pokémon base stats remain those in the source CSV. See [data/SOURCES.md](data/SOURCES.md).

## Visualization choices

- Heatmap: categorical, annotated multiplier levels (0×, ¼×, ½×, 1×, 2×, 4×). Text provides meaning without color. Summary counts use a separate HTML table and repeat type headings.
- Scatterplot: Speed on x; Defense + Special Defense on y; fixed axes preserve comparisons. Focused matchups use both marker shape and color. Names, types, HP, and component stats are in tooltips.
- Comparison: current-to-proposed counts are printed explicitly; color is supplementary. No opaque aggregate team score.
- Layout: grouped panels, consistent green controls, text labels, and responsive stacking continue the previous project. Wide matchup charts scroll horizontally on small screens instead of shrinking their cells.

## Limits

Type-only defensive model: no abilities, items, moves, STAB, weather, EVs, IVs, level, battle format, or offensive coverage. Defense + Special Defense is a base-stat sum, **not effective durability**; it omits HP. A stronger type profile does not establish a stronger competitive team. No peer usability study has been completed. Full keyboard interaction with Plotly marks is limited; named candidate selection and attack-focus dropdowns provide alternatives.

## Code map

- `app.py`: server entry point and port selection.
- `team_builder/data_loader.py`: offline data loading and validation.
- `team_builder/matchups.py`: pure multiplier, summary, and comparison functions.
- `team_builder/team_state.py`: slot validation, duplicate prevention, candidate filtering.
- `team_builder/charts.py`: Plotly figure builders.
- `team_builder/layout.py`: page structure.
- `team_builder/callbacks.py`: one state reducer plus read-only rendering callbacks.
- `assets/style.css`: responsive presentation.
- `tests/test_core.py`: correctness and HTTP regression checks.

## Verification

```sh
python -m unittest discover -s tests -v
```

See [VALIDATION.md](VALIDATION.md) for the checks actually performed. CI runs the same suite on pushes and pull requests.

## Attribution

Pokémon stats: Alberto Barradas, [Pokémon with stats](https://www.kaggle.com/datasets/abcsds/pokemon), via the mirror documented in `data/SOURCES.md`. Type data: [PokéAPI](https://github.com/PokeAPI/pokeapi). Pokémon names belong to their respective owners; this is an educational visualization.

OpenAI Codex assisted with implementation, tests, styling, documentation, and validation. The heatmap and linked candidate-stat workflow follow Soohyeuk Choi's final-project abstract. Review and understand the submitted code and its limitations.
