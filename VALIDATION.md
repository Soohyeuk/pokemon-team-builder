# Validation

Checked December 2, 2026, with Python 3.9, Dash 2.18.2, and Plotly 5.24.1.

## Automated checks

`python -m unittest discover -s tests -v` — all 9 tests passed.

- Source size, unique entry IDs, and complete 18×18 matrix.
- Ten known matchup cases including 4× weaknesses, ¼× resistance, and immunity.
- Disjoint team summary categories; empty team behavior.
- Pure candidate previews and before/after delta consistency.
- Slot bounds, duplicate prevention, and filling the sixth slot.
- Normalization of malformed browser state.
- Candidate filters, secondary-type matching, and empty results.
- Figure serialization for empty and populated views; replacement preview.
- Root, layout, dependencies, and stylesheet HTTP endpoints.

## Actual browser interactions

- Selected Butterfree's slot, searched Swampert, and verified the preview showed Rock weakness 3→2, Rock resistance 0→1, Speed 70→60, HP 60→100, Defense 50→90, and Special Defense 80→90.
- Applied the replacement; reloaded and confirmed Swampert remained in the saved team.
- Clicked a scatterplot point (Shuckle) to open its preview, then canceled; the current team stayed unchanged.
- Clicked a Rock heatmap cell; focus changed to Rock. With resistance/immunity filtering active, 131 candidates remained for the example team.
- Set minimum Speed to 180; one candidate remained. Reset restored filters.
- Cleared the team and verified the empty state (0/6).
- Added Swampert to slot 6 (6/6), then removed it (5/6).
- Excluded the active preview with the Speed filter; preview cleared with an explanation and Apply became disabled.
- Inspected desktop layout at 1440×1000 and mobile layout at 390×844. Corrected narrow-screen overflow; final document width matched the 390-pixel viewport. Matchup maps and summary tables scroll inside their own containers.
- No browser console errors appeared in the captured app logs during the verified interactions.
- Restored the example team and reset filters for the final handoff.

These are engineering checks, not participant usability testing. No user-study findings, comprehensive accessibility audit, or competitive team-quality claims are made. Remote CI is configured separately; this document records local checks.
