# Solvers in Python

<!-- agent-hint
covers: entry points, configuration keys, classes and methods
source: ovos_flashrank_solver/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: models.md
-->

This page is for a program that calls the solver classes. All classes are in the `ovos_flashrank_solver` module.

## Entry points

| Group | Name | Class |
| :--- | :--- | :--- |
| `opm.solver.multiple_choice` | `ovos-flashrank-reranker-plugin` | `FlashRankMultipleChoiceSolver` |
| `opm.solver.reading_comprehension` | `ovos-evidence-solver-flashrank` | `FlashRankEvidenceSolverPlugin` |
| `opm.solver.summarization` | `ovos-summarizer-solver-flashrank` | `FlashRankSummarizer` |

The module also has `FlashRankCorpusSolver` and `FlashRankQACorpusSolver`. They have no entry point, so you import them.

## Configuration keys

Give the keys to the constructor as a dictionary.

| Key | Default | Used by | Effect |
| :--- | :--- | :--- | :--- |
| `model` | `ms-marco-MultiBERT-L-12` | all classes | The FlashRank model name |
| `min_conf` | `null` | all classes | The lowest score that a result can have |
| `strategy` | `multi` | `FlashRankSummarizer` | How the summarizer divides the document |
| `max_sentences` | `3` | `FlashRankSummarizer` | The largest number of pieces in the summary |
| `n_answer` | `1` | `FlashRankCorpusSolver`, `FlashRankQACorpusSolver` | The largest number of results in the spoken answer |

## Methods

| Class | Method |
| :--- | :--- |
| `FlashRankMultipleChoiceSolver` | `rerank(query, options, lang=None, return_index=False)` |
| `FlashRankMultipleChoiceSolver` | `select_answer(query, options, lang=None, return_index=False)` |
| `FlashRankEvidenceSolverPlugin` | `get_best_passage(evidence, question, lang=None)` |
| `FlashRankSummarizer` | `get_tldr(document, lang=None)` |
| `FlashRankCorpusSolver` | `load_corpus(corpus)` |
| `FlashRankCorpusSolver` | `retrieve_from_corpus(query, k=3)` |
| `FlashRankCorpusSolver` | `get_spoken_answer(query, context=None)` |
| `FlashRankQACorpusSolver` | `load_corpus(corpus)` |
| `FlashRankQACorpusSolver` | `retrieve_from_corpus(query, k=1)` |

## Rank options

`rerank` returns a list of `(score, text)` pairs, in the order that FlashRank gives. With `return_index=True`, each pair has the position of the option in place of the text. When two options are equal, both get the position of the first one.

`select_answer` returns the text, or the position, of the first pair. It returns `None` when `min_conf` removes all options.

## Find a sentence in a text

`get_best_passage` splits the text at line breaks and then into sentences. It returns the sentence that ranks first for the question, or `None`.

```python
from ovos_flashrank_solver import FlashRankEvidenceSolverPlugin

solver = FlashRankEvidenceSolverPlugin({"model": "ms-marco-TinyBERT-L-2-v2"})

text = """Mars is the fourth planet from the Sun. It is a dusty, cold, desert world with a very thin atmosphere.
Mars is also a dynamic planet with seasons, polar ice caps, canyons, extinct volcanoes, and evidence that it was even more active in the past.
Mars is one of the most explored bodies in our solar system, and it's the only planet where we've sent rovers to roam the alien landscape.
NASA currently has two rovers (Curiosity and Perseverance), one lander (InSight), and one helicopter (Ingenuity) exploring the surface of Mars.
"""
query = "how many rovers are currently exploring Mars"
answer = solver.get_best_passage(evidence=text, question=query)
print("Answer:", answer)
# Answer: NASA currently has two rovers (Curiosity and Perseverance), one lander (InSight), and one helicopter (Ingenuity) exploring the surface of Mars.
```

## Summarize a document

`get_tldr` gives the document to FlashRank as the query and ranks the pieces of the document against it. It returns up to `max_sentences` pieces, one on each line, in rank order.

FlashRank reads at most 512 tokens of the query and one piece together. Thus it ranks a long document against only a part of its text.

The summarizer splits the document at each line break first. Each line counts as one paragraph, so put each paragraph on one line.

| `strategy` | Pieces in the summary |
| :--- | :--- |
| `multi` | Sentences from the three paragraphs that rank first |
| `paragraphs` | Paragraphs |
| any other value | Sentences |

```python
from ovos_flashrank_solver import FlashRankSummarizer

solver = FlashRankSummarizer({"strategy": "paragraphs", "max_sentences": 2})
with open("article.txt") as f:
    print(solver.get_tldr(f.read()))
```

## Answer from a corpus

`FlashRankCorpusSolver` ranks a list of texts. `get_spoken_answer` joins up to `n_answer` results with `. `. It returns `None` when there is no corpus or no result.

```python
from ovos_flashrank_solver import FlashRankCorpusSolver

solver = FlashRankCorpusSolver({"model": "ms-marco-TinyBERT-L-2-v2"})
solver.load_corpus([
    "a cat is a feline and likes to purr",
    "a dog is the human's best friend and loves to play",
    "a bird is a beautiful animal that can fly",
    "a fish is a creature that lives in water and swims",
])
print(solver.get_spoken_answer("does the fish purr like a cat?"))
# a cat is a feline and likes to purr
```

`FlashRankQACorpusSolver` takes a dictionary of questions and answers. It ranks the questions and returns their answers.

```python
from ovos_flashrank_solver import FlashRankQACorpusSolver

solver = FlashRankQACorpusSolver({"model": "ms-marco-TinyBERT-L-2-v2"})
solver.load_corpus({
    "what is a cat": "a cat is a feline",
    "what is a fish": "a fish lives in water",
})
print(solver.get_spoken_answer("tell me about cats"))
```

`retrieve_from_corpus` returns every result that passes `min_conf`. The `k` argument has no effect.

## Load through the plugin manager

```python
from ovos_plugin_manager.solvers import find_reading_comprehension_solver_plugins

plugins = find_reading_comprehension_solver_plugins()
solver = plugins["ovos-evidence-solver-flashrank"]()
```

The base classes of the plugin manager add `extract_answer`, `tldr` and `spoken_answer`. Without a `lang` argument, these methods first detect the language of the text. That step uses the language detection plugin of your OVOS configuration. Give `lang` as a keyword argument, for example `lang="en"`, to skip it, or call the methods in the table above.

---
[← Prev](models.md) · [Home](index.md)
