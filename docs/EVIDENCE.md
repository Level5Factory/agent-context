# Evidence for the design

What is measured here can be run again. What others published was read in December 2026, and their figures have not been rerun. An **inference** is marked as one.

## How many tokens a text takes

A budget needs a count, and each vendor cuts a text in its own way. So the caller can bring the vendor's own count. Without one, this package estimates.

`python bench/tokens.py TOKENIZERS TEXTS` compares estimates with real tokenizers. This is how many real tokens there are for each estimated one, on 27 December 2026: the median over all tokenizers, and what 99% of the texts stay below with the worst of them. Above 1 the estimate is too low, and a prompt can get too long. The head of the script says which files it needs.

| Text | This package | Bytes / 3 | Characters / 4 |
| --- | --- | --- | --- |
| English | 0.55, 0.77 | 0.54, 0.75 | 0.73, 1.00 |
| Python | 0.60, 0.97 | 0.73, 1.83 | 0.97, 2.44 |
| JSON records with many digits | 0.67, 0.86 | 1.48, 1.97 | 1.97, 2.63 |
| Log lines | 0.67, 0.97 | 1.64, 2.39 | 2.19, 3.18 |
| Hashes and ids | 0.75, 1.03 | 1.96, 2.74 | 2.61, 3.66 |
| Numbers | 0.71, 0.99 | 2.13, 2.97 | 2.84, 3.97 |
| Base64 | 1.15, 1.29 | 2.13, 2.38 | 2.84, 3.17 |
| 17 large languages in Latin letters | 0.76, 1.16 | 0.83, 1.59 | 1.15, 2.68 |
| 14 large languages in other scripts, Chinese in two | 0.45, 1.41 | 0.67, 2.04 | 1.82, 7.50 |
| Other languages, 300 parts from about 200 of 355 files | 0.98, 1.62 | 1.11, 2.99 | 1.54, 11.16 |

- **The tokenizers** are those of DeepSeek-V3, GLM-4.6, gpt-oss, Mistral Nemo and Qwen3, and an older one of Claude, as published on Hugging Face. The languages are the Universal Declaration of Human Rights, in the collection that comes with NLTK. The other kinds are made up by the script, and the Python is from its standard library.
- **JSON differs.** The row is for lists of small records: ids, names, readings and times. On 300 parts of the JSON files that programs on one machine came with, such as settings and package descriptions, it was 0.62 and 1.21 for this package, and 1.02 and 2.29 for bytes / 3. So a third of the bytes is about right there in the median. What took more than this package estimates was Base64 and tables of rare signs. This was run once.
- **Why not simply divide by a number:** what agents read a lot of, records, logs and ids, takes about three times as many tokens for each letter as English does. An estimate that is right for English is then always too low.
- **What it costs:** for English, the estimate leaves about 45% of a budget unused. Whoever knows the vendor's own count should bring it.
- **What it does not cover:** Base64 and many languages, as the table shows, and texts that somebody wrote to be counted too low. Letters without any sense take up to 1.8 times, and letters of rare scripts twice. Nor does it cover closed tokenizers, among them those of newer Claude and Gemini models. [Anthropic says](https://platform.claude.com/docs/en/build-with-claude/token-counting) that newer Claude models count about 30% more tokens for the same text. **Inference:** for English that still fits, and for code, logs and records it can be too few. A study of ten tokenizers also found that [the ratio of letters to tokens differs widely by kind of text and vendor](https://arxiv.org/html/2601.11518v1).

## How to share a budget

`python bench/sharing.py PROMPT_ENGINEERING AGENT_MEMORY` asks for two things at once: sections of a guide that a message needs, as labelled by hand in [prompteng](https://github.com/Level5Factory/prompt-engineering), and memories that a question needs, from the invented histories of [agent-memory](https://github.com/Level5Factory/agent-memory), at the commits 5eb80e4 and 6e6b00b. Each tool ranks its own finds. The table says in how many of 832 steps both needs were met, on 27 December 2026.

| Way of sharing | 250 tokens | 500 | 1,000 | 2,000 | 4,000 |
| --- | --- | --- | --- | --- | --- |
| **By turns, by size (the rule of this package)** | 4.8% | 8.7% | 20.2% | 40.5% | 50.4% |
| The same, but the next piece counts too | 2.9% | 9.0% | 19.2% | 40.6% | 50.5% |
| Guides, then memory | 4.8% | 7.5% | 17.9% | 32.7% | 49.0% |
| Memory, then guides | 0% | 0% | 0% | 0% | 0% |
| Equal shares, the rest unused | 0% | 7.8% | 16.7% | 35.8% | 49.5% |
| Equal shares, the rest passed on | 0.8% | 9.0% | 18.4% | 39.8% | 50.4% |
| In turn, one piece each | 4.7% | 9.1% | 20.8% | 39.9% | 51.0% |
| By rank and size | 3.0% | 10.3% | 20.1% | 36.5% | 47.7% |

- **One after another can fail completely.** A tool that always finds something uses up the room, and the other gets none. Here memory was asked for up to 6,000 tokens, more than any of these budgets.
- **Against guides first**, sharing by turns gained 7.8 points with 2,000 tokens, and 95% of 1,000 draws lie between 6.4 and 9.5. With 250 tokens there is no gain. Against one piece each in turn there is no clear difference at any size. This package shares by size because then a source can have a larger share.
- **One long piece can take more than the share of its source.** If the size of the next piece counts too, a long one waits until the others have had as much. That lost 1.9 points with 250 tokens (1.3 to 2.5), and made no clear difference with more. So the simpler rule stays.
- **Limits.** The data are invented, no model took part, and memory is a stand-in that finds by words. The 832 steps come from 2 guides and 16 invented histories. Whole histories were drawn for the intervals, but with other guides the numbers can be others. The tags are not counted, so with small budgets this package gives fewer pieces than the table suggests. **Inference:** that half of the steps fail even with 4,000 tokens is mostly due to what the tools find, and not to how they share. The seeds from 0 to 5 were for trying things out, and the table is from 10 to 25.

## Whether the promises hold

What an agent believes depends on all blocks it has read, so single examples say little. The tests go through every state that can be reached in a small world: two sources with three pieces, texts that change, end or try to close their own tag, a source that is down, and eight budgets. There are 468 states and 104,832 steps from them, and then nothing new comes, so this covers sessions of any length in that world. Two states count as one if only the order differs in which the agent learned things. With that order kept apart there are 5,835 states and 1,307,040 steps, which was run once and found no fault either.

A reader that shares no code with the package says after each step what an agent would believe. A second writer says what the text should be, and that no piece and no note was left out that would have fitted. Both are as good as the questions they ask, and three times they asked too few:

- **The reader alone** found a piece that was called missing although the agent had its text under another name, which reading the code had not shown. It could not see that a long list of names that no longer hold kept out a rule that had to come. AI agents that knew nothing of the project and tried to break it found that, and the writer was added.
- **The first writer** allowed for too much. A second round of such agents found that a source could take a text away from another with a longer copy that had no room itself, that a piece could be kept out for good by the line that says that there is more, and that one long name silenced all notes after it. So the rule for choosing was written anew, and the writer now asks whether each single piece and note would have fitted.
- **Both** asked only what the sources say now. A fresh reviewer, an AI agent too, found a passage that changed while there was no room to say so, and that the next search didn't bring again. The package forgot it, and called the answer complete. Now `seen` keeps such names, and the reader remembers what it has seen end.

Twenty-seven faults planted in the code, one at a time, are all found. The second round had also planted five that no test noticed, and they are noticed now.

**Limits.** It shows nothing about larger worlds. For those, 3,200 steps with chance texts found no fault, and neither did 160,000 others that were run once. That is weaker. Whose turn it is when the room is shared is tested apart, in small cases. With a count that rounds each text, a piece that would only just have fitted can be left out, for a few tokens. And an agent that believes exactly what it reads is an ideal: how a real model takes "no longer holds" is not tested.

## What one use costs

`python bench/cost.py COMMAND` times the command and a call from Python. On 27 December 2026, in a cloud container with 4 cores and Python 3.13, as the median of 15 runs:

| Pieces of 100 words | The command | From Python |
| --- | --- | --- |
| 10 | 58 ms | 0.9 ms |
| 50 | 66 ms | 8.9 ms |
| 500 | 137 ms | 79 ms |

- **Starting Python** alone takes 16 of these milliseconds, and loading this package about 40. A program in Python that calls the function pays that once.
- **Memory:** the command took 22 MB at most.
- **Installing** from a clone took 1.2 seconds with an empty cache, and 320 KB. That was timed once by hand, and the network is not in it.
- **Many pieces that must come and don't all fit** take 0.3 seconds from Python, for 1,000 of 100 words of which half fit.

## Adding or rewriting

| Result | Where it holds |
| --- | --- |
| Replacing old text at once removed 56% of the input tokens and still raised the cost of input by 3.7%, because the cache was lost. Replacing in larger batches, when it pays, cut the cost by 34% to 47%, with up to 4 points fewer tasks solved. ([CADOC](https://arxiv.org/pdf/2609.37012)) | The first figure is one example. The rest are the authors' own runs on three public benchmarks, with 89, 18 and 50 tasks. |
| Against only adding, rewriting read 31% fewer tokens in all, and lost some of the cache. It pays if a cached token costs more than about 14.5% of a full one. ([ContextPipe](https://arxiv.org/pdf/2609.00749)) | 3 of 79 tasks, called preliminary by the authors |
| Keeping the start of a prompt the same and cutting in batches cut the cost by 56% to 87%, with scores about the same or slightly lower. ([TokenPilot](https://arxiv.org/html/2606.17016)) | Two benchmarks, one model |

Anthropic and OpenAI charge 2.5% to 10% of the full price for a cached token on their current models, as [agent-cognition looked up](https://github.com/Level5Factory/agent-cognition/blob/main/docs/PLAN.md#prompts-that-a-server-can-keep) in their price lists on 22 December 2026. With Anthropic a request has to ask for the cache, and it ends after some minutes. **Inference:** at these prices, adding is right for a step. Cutting belongs to whoever owns the conversation, seldom and in large parts, and this package starts afresh after that.

## How much to read

- [Chroma](https://www.trychroma.com/research/context-rot) gave models about 300 tokens that mattered, or the same within about 113,000. All families of models did better with the short text. The study has 18 models, and not all were in this test.
- In [The Complexity Trap](https://arxiv.org/html/2508.21433v3), just hiding old output of tools solved as many tasks as having a model summarize it. In four of five settings it cost about half of keeping everything, and in the fifth 10% less. These were software tasks only.

**Inference:** leaving out is worth more than its savings in tokens, and summaries don't have to come first. How much this package gains by it is not measured.

## Which pieces to choose

No rule for choosing wins everywhere. In one comparison [the best way changed with the data and the model](https://arxiv.org/html/2606.02245), and in another a rule against repetition [gained about 2 points on one measure and lost on another](https://arxiv.org/html/2605.00336v1). The gain was with a model that wrote from a small selection, which is what this package makes, and the authors recommend such a rule there. They compared it with the start of a document, not with a source's own ranking. **Opinion:** the order that a source gives is good enough to begin with. This package removes only exact repetitions, because it compares no texts by what they mean. A source can do that before.

## Where a piece stands

- Four models showed [no clear difference](https://arxiv.org/html/2505.15561v2) between orders of five found texts, in a realistic setting.
- Small models that read pictures did [16 to 26 points better](https://arxiv.org/html/2606.16494v1) with the right one first than with it last.
- Some models lose much on a task [in the middle of a long text](https://arxiv.org/html/2605.23170v1). Newer ones lost less if solved problems stood around it, but still 16 to 56 points if only questions did.

**Inference:** there is no best place for all models, so the order stays the caller's.

## What there is already

| Tool | What it has | What it lacks for us |
| --- | --- | --- |
| [priompt](https://github.com/anysphere/priompt) (MIT), and priomptipy for Python | Pieces with priorities, up to a limit | By its own words no support for prompts that a cache can keep. Priorities have to be comparable. |
| [contextcram](https://pypi.org/project/contextcram/) (MIT) | Named pieces, levels of priority, the names of what was dropped | No reasons, no sources, no second step |
| [llm-contextkit](https://pypi.org/project/llm-contextkit/) (MIT) | Layers by kind of source, for any model | No sharing by turns, no second step |
| [Prompt Poet](https://pypi.org/project/prompt-poet/) (MIT) | Templates, priorities, and cutting in a way that keeps the start of the prompt for the cache | No sources, no reasons for what was cut |
| [@vscode/prompt-tsx](https://www.npmjs.com/package/@vscode/prompt-tsx), by Microsoft | Priorities and shares | Tied to VS Code |

**Inference** from their pages, not from running them: none keeps track of what an agent has read already, or tells it what no longer holds. An [open letter of December 2026](https://interoperable-context.org/letter) by OpenAI, Notion, Microsoft and NVIDIA is about moving instructions, skills and documents from one agent to another. It names no format for a prompt so far. It is one to watch.
