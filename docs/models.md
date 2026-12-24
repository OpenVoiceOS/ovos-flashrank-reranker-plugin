# Models and score threshold

<!-- agent-hint
covers: the model key, the model list, min_conf, language behaviour
source: ovos_flashrank_solver/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: solvers.md
-->

This page helps you select the FlashRank model and the score threshold.

## Keys

| Key | Default | Effect |
| :--- | :--- | :--- |
| `model` | `ms-marco-MultiBERT-L-12` | The model name that the plugin gives to FlashRank |
| `min_conf` | `null` | The lowest score that the plugin keeps |

The plugin gives only the model name to FlashRank. All other FlashRank settings keep their defaults.

## Select a model

The [FlashRank documentation](https://pypi.org/project/FlashRank/) lists the model names, their sizes and their model cards. This command prints that table:

```bash
curl -s https://pypi.org/pypi/flashrank/json | jq -r .info.description | grep '^| '
```

In that table, "Default model" is the default of FlashRank. The default of this plugin is `ms-marco-MultiBERT-L-12`.

FlashRank says these things about three of the models:

- `ms-marco-MultiBERT-L-12` is multilingual and supports [more than 100 languages](https://github.com/google-research/bert/blob/master/multilingual.md#list-of-languages). Do not use it for English.
- `ms-marco-MiniLM-L-12-v2` is its best cross-encoder reranker.
- `ms-marco-TinyBERT-L-2-v2` is the smallest model.

To use a different model, set `model` in the object of the plugin:

```json
{
  "intents": {
    "ovos-common-query-pipeline-plugin": {
      "ovos-flashrank-reranker-plugin": {
        "model": "<model name from the FlashRank table>"
      }
    }
  }
}
```

Do not select the listwise model `rank_zephyr_7b_v1_full`. FlashRank returns no scores for it, and this plugin needs a score for each option. [Issue 22](https://github.com/OpenVoiceOS/ovos-flashrank-reranker-plugin/issues/22) tracks this limit.

## Set a score threshold

A reranker scores each option, also when no option answers the question. Without a threshold, the solver always selects one of the options.

Set `min_conf` to remove the options with a low score. `null` and `0` turn the filter off. When the filter removes all options, `select_answer` returns `None`.

The scores depend on the model. A question that no option answers can still get a score far above zero. Test your value with your own questions, and test it again when you change the model.

## Languages

The plugin does not translate text. It does not use the `lang` argument to rank text. The languages that work are the languages of the model.

---
[← Prev](common-query.md) · [Home](index.md) · [Next →](solvers.md)
