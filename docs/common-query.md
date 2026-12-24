# Common Query

<!-- agent-hint
covers: how the Common Query pipeline loads and calls the plugin
source: ovos_flashrank_solver/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: models.md
-->

This page tells you what the [Common Query pipeline](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin) does with the plugin. Use it when an answer is not the one that you expect, or when there is no answer.

## Selection of an answer

The pipeline loads the plugin when it starts. For each question that it accepts, it does these steps:

1. It collects answers from the Common Query skills.
2. It removes each answer with a skill confidence below `min_self_confidence`.
3. It gives the answer texts to the plugin. With `ignore_skill_scores` set to `false`, it gives only the answers with the highest skill confidence.
4. The plugin scores each answer against the question. It removes each answer below its `min_conf`.
5. The pipeline removes each answer below `min_reranker_score`.
6. The pipeline takes the answer with the best score. When no answer is left, Common Query gives no answer.

## Pipeline keys

The pipeline reads these keys from `intents.ovos-common-query-pipeline-plugin`. Their source is the pipeline repository, not this one.

| Pipeline key | Default | Effect |
| :--- | :--- | :--- |
| `reranker` | `ovos-flashrank-reranker-plugin` | The name of the reranker plugin to load |
| `ignore_skill_scores` | `true` | With a reranker loaded, the reranker score replaces the skill confidence in the selection |
| `min_self_confidence` | `0.5` | The lowest skill confidence that can enter the selection |
| `min_reranker_score` | `0.2` | The lowest reranker score that can win |

The two score filters work together. A `min_conf` value below `min_reranker_score` removes no more answers than the pipeline removes.

The pipeline section also has a `min_conf` key. It is a different filter, which applies to the skill confidence. To filter on the reranker score, set `min_conf` in the object with the name of the plugin.

## Log lines

| Log line | Meaning |
| :--- | :--- |
| `CommonQuery ReRanker: ovos-flashrank-reranker-plugin` | The plugin is loaded |
| `No CommonQuery ReRanker loaded!` | No plugin with the name in `reranker` is available |
| `Failed to load plugin entry point` | A plugin did not import, so it is not available. The error follows |
| `Failed to load ReRanker plugin:` | The plugin raised an error when the pipeline created it. The error follows |

Without a reranker, the pipeline selects an answer by skill confidence only.

---
[Home](index.md) · [Next →](models.md)
