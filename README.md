# FlashRank Reranker Plugin for OVOS

<!-- agent-hint
covers: what the plugin does, install, Common Query configuration, one Python example
source: ovos_flashrank_solver/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin ranks candidate answers against a question with [FlashRank](https://github.com/PrithivirajDamodaran/FlashRank) models. The [Common Query pipeline](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin) uses it to select the best answer from the skills that reply. The package also has an evidence solver, which finds a sentence in a text, and a summarizer.

## Install

```bash
uv pip install --prerelease=allow ovos-flashrank-reranker-plugin
```

Use `--prerelease=allow`. The `min_conf` filter and a reading-comprehension entry point that loads are in prereleases only.

Run the command in the environment that runs OpenVoiceOS. Then restart OpenVoiceOS. FlashRank stores the models in `/tmp`. When the model is not there, FlashRank downloads it, so that load needs a network connection. This includes the first load after the system clears `/tmp`.

For Common Query, you also need the `ovos-common-query-pipeline-plugin` package and at least one Common Query skill.

## Configuration

The Common Query pipeline selects this plugin by default. This `mycroft.conf` block sets the same value and gives the plugin its own settings:

```json
{
  "intents": {
    "ovos-common-query-pipeline-plugin": {
      "reranker": "ovos-flashrank-reranker-plugin",
      "ovos-flashrank-reranker-plugin": {
        "min_conf": null
      }
    }
  }
}
```

The default `intents.pipeline` list does not contain Common Query. Add `ovos-common-query-pipeline-plugin` to that list, before the fallback stages. Keep the other entries of the list.

The plugin reads these keys from the object with its own name:

| Key | Default | Effect |
| :--- | :--- | :--- |
| `model` | `ms-marco-MultiBERT-L-12` | The name of the FlashRank model. FlashRank says not to use the default model for English. |
| `min_conf` | `null` | The plugin removes each answer with a score below this value. `null` and `0` keep all answers. |

See [Models and score threshold](docs/models.md) before you select a value.

## Example

```python
from ovos_flashrank_solver import FlashRankMultipleChoiceSolver

solver = FlashRankMultipleChoiceSolver({"model": "ms-marco-TinyBERT-L-2-v2"})
answer = solver.select_answer("what is the speed of light", [
    "very fast", "10m/s", "the speed of light is C"
])
print(answer)  # the speed of light is C
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Common Query](docs/common-query.md) | How the pipeline uses the plugin, its filters and its log lines |
| [Models and score threshold](docs/models.md) | How to select a model and a `min_conf` value |
| [Solvers in Python](docs/solvers.md) | The solver classes, their keys and their methods |
| [OVOS technical manual: Common Query pipeline](https://openvoiceos.github.io/beta-technical-manual/cq-pipeline/) | The pipeline that runs this plugin |

## Credits

![image](https://github.com/user-attachments/assets/809588a2-32a2-406c-98c0-f88bf7753cb4)

This work was sponsored by VisioLab, part of [Royal Dutch Visio](https://visio.org/). Royal Dutch Visio is a test, education, and research center for innovative assistive technology for blind and visually impaired people and professionals. It explores technological developments in voice, VR, and AI, and shares the resulting knowledge with everyone.

## License

MIT, as `pyproject.toml` declares.
