# Data provenance

## Pokémon stats

- Author: Alberto Barradas.
- Dataset: https://www.kaggle.com/datasets/abcsds/pokemon
- CSV mirror: https://raw.githubusercontent.com/prasertcbs/basic-dataset/master/Pokemon.csv
- Retrieved for the previous project November 12, 2026; copied unchanged from its bundled dataset.
- Local file: `pokemon.csv`; 800 rows, 721 distinct Pokédex numbers, generations 1–6.
- Primary and secondary type are used. Alternate forms retain distinct row IDs; IDs correspond to zero-based CSV row order.
- Source totals and six numeric stats are validated on load. Boolean Legendary values are normalized.

## Type effectiveness

- Maintainer: PokéAPI.
- Source table: https://github.com/PokeAPI/pokeapi/blob/master/data/v2/csv/type_efficacy.csv
- Type IDs: https://github.com/PokeAPI/pokeapi/blob/master/data/v2/csv/types.csv
- Documentation: https://pokeapi.co/docs/v2#types
- Retrieved December 2, 2026 from the raw GitHub CSVs.
- Transformation: keep the 18 standard types, map IDs to title-case names, divide `damage_factor` by 100, preserve attack-row / defense-column orientation.
- Local file: `type_effectiveness.json`; complete 18×18 matrix with retrieval and source metadata.
- Uses the modern type chart, consistently across all entries. No historical type-chart switching or ability adjustments.

Neither dataset is fetched at application runtime. Source data is attributed separately from application code; no new license over third-party data is asserted.
