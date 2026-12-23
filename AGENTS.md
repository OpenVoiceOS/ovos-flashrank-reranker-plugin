# ovos-flashrank-reranker-plugin

This package is an OVOS plugin that ranks text with FlashRank models. It gives the OVOS plugin manager three solvers: multiple choice, reading comprehension and summarization.

## Map

| Path | Holds |
| :--- | :--- |
| `ovos_flashrank_solver/__init__.py` | All solver classes |
| `ovos_flashrank_solver/version.py` | The version block that the release workflow writes |
| `pyproject.toml` | Package metadata, dependencies and the three entry points |
| `test/test_entry_points.py` | Tests of the entry points in the installed package |
| `test/test_min_conf.py` | Tests of the `min_conf` filter, with a stub ranker |
| `docs/` | User documentation |
| `docs/check_examples.py` | Compares the documentation tables with the source |

## Test

`.github/workflows/build_tests.yml` calls the shared `build-tests` workflow of `OpenVoiceOS/gh-automations`. It builds the package, installs the wheel and runs `pytest test`. The same steps in a local environment:

```bash
uv venv
uv build
uv pip install --python .venv/bin/python --prerelease=allow dist/*.whl pytest
.venv/bin/pytest test -v
```

No workflow in this repository runs a linter.

Check the documentation tables with the standard library only:

```bash
python3 docs/check_examples.py
```

## Rules that the tests enforce

- The package declares exactly three entry points.
- Each entry point loads the class that it names.
- Each class is a subclass of the base class of its entry point group.
- With no `min_conf`, `rerank` keeps every option.
- When no option passes `min_conf`, `select_answer` returns `None`.

## Facts for a change

- `FlashRankMultipleChoiceSolver` does the ranking for all the other classes.
- The Common Query pipeline calls `rerank`, and reads `(score, text)` pairs.
- The classes use `ovos_plugin_manager.templates.solvers`, which the plugin manager marks as deprecated.
- `tokenizers<1` is a constraint. `pyproject.toml` gives the reason.
- Do not edit `version.py` by hand. The release workflows write it.
