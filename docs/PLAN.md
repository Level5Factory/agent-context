# Plan

What this package does, what it leaves to others, how it is built, and what comes next. **Decided by the owner:** any agent from any lab can use it, and it is a product of its own. **Everything else here is a proposal** that the owner can change. What it promises below holds for this version.

## What it owns

**What goes into a prompt, and how much of it.** An agent's working memory is its prompt. Too little, and it guesses. Too much, and it costs more and is read less well. Several tools want to put something in, and none of them can judge the others' share.

| Question | Who answers it |
| --- | --- |
| What does the agent do next, what has it done, and how is its conversation cut? | Whatever runs the agent |
| What was decided or tried here before? | A memory |
| What is true in the outside world? | A search, or a library of facts |
| Which instructions fit this message? | A folder of rules, or a tool that picks from it |
| **What of all this does the model get to read now?** | **This package** |

It does not look anything up, keep anything, call a model, shorten or reword a text, or judge whether a text is true.

**It needs none of the others.** Where the pieces come from makes no difference: a file, a database, a search, a tool of any maker. Four projects of this organization fit the rows above, [agent-cognition](https://github.com/Level5Factory/agent-cognition), [agent-memory](https://github.com/Level5Factory/agent-memory), [agent-knowledge](https://github.com/Level5Factory/agent-knowledge) and [prompteng](https://github.com/Level5Factory/prompt-engineering). The package imports none of them, and no promise below depends on them. Two places know them: the reader of tool answers takes the form that agent-memory and agent-knowledge print, with one rule for a kind of entry of agent-memory, and [one experiment](EVIDENCE.md#how-to-share-a-budget) uses data of two of them.

## What it promises

1. **No text is over the budget**, as the caller counts, or with the command, as it estimates. The budget is for one text. How long the whole conversation gets is up to whoever runs the agent.
2. **A piece goes in whole or not at all**, word for word. So a doubt or a limit that a text states can't get lost on the way.
3. **Nothing is left out in silence.** Each piece is in the text, or in the answer with a reason. A piece that must come and doesn't fit makes the answer incomplete.
4. **"Could not look" is never "nothing found".** What a source could not do is always told to the caller, and to the agent if there is room for the line.
5. **What was given before never changes.** Each call writes a new block. What changed or no longer holds is said in the new one. So a vendor's cache can keep all that is above.
6. **After each step the agent believes only what holds**, or the answer says that it is incomplete.
7. **No text can pass for another.** The tags around a piece are ones that no piece contains, and whether something is a rule is said by the caller and never by the text.
8. **The same call gives the same bytes.** No clock, no chance, no state of its own.
9. **No vendor is built in**, and nothing is installed but the package.

## How it chooses

1. Leave out what the agent has already. A text that two sources have is given once. If it is a rule in one of them, it is given as the rule, and if it must come in one of them, it must come.
2. Take the pieces that must come, in the order of the request. One that doesn't fit is passed over.
3. Set room aside for the notes, in this order: each name of what no longer holds, the short ones first, then what is missing, the problem of each source, and how much more there is, if that is news. A note that doesn't fit beside those before it is passed over. Names that have no room come in the next text, and until then the answer is incomplete.
4. Share the rest by turns: the next piece always comes from the source that has had the least for its share, starting with the piece that the source finds the most useful. A piece that doesn't fit is passed over, and smaller ones still get their chance. Of a text that two sources have, the first one whose turn comes is taken. This goes on until nothing more fits beside the notes. If no piece at all fits beside the line that there is more, the line gives way.
5. Write the pieces in the order of the request, and then all notes that fit now.

A text that two sources have is known under the one name that stands in the block. If the source of that name drops it, the agent is told that it no longer holds, and gets it again when the other source gives it again.

Sources give no scores, because two scores that were made in different ways can't be compared. They only say which of their pieces comes first.

## Layers

Each part imports only the parts above it, and a test checks that.

| Part | What it does |
| --- | --- |
| `pieces` | What can be packed: pieces of text and their sources, and when they are sound |
| `tokens` | Estimates how many tokens a text takes |
| `sharing` | Shares the room among the sources |
| `packing` | Chooses the pieces, writes the text and says what became of each |
| `readers` | Pieces from the answers of other tools |
| `wire` | Requests and answers as JSON |
| `cli` | The command |

A program in Python uses `pieces`, `packing` and `readers`. All others use the command, whose JSON has a version, `v`.

There is no server for the Model Context Protocol. **Opinion:** its tools are called by the model, and here somebody has to decide before the model reads anything.

## What good means

| Measure | How it is taken | Now | Limit |
| --- | --- | --- | --- |
| The promises hold | Every step from every state that can be reached, with 2 sources, 3 pieces and 8 budgets. A reader that knows only the texts says what an agent would believe, and that is compared with what holds. A second writer says how the text should look, and that no piece and no note is left out that would fit. | 177 states, 39,648 steps, 0 faults | 0 faults |
| They hold in larger cases | 3,200 steps with chance texts, budgets and counts | 0 faults | 0 faults |
| The checks would notice | 24 faults planted in the code, one at a time | 24 found | All |
| What it adds to a prompt | [`tests/limits.toml`](../tests/limits.toml), in estimated tokens | 20 for a piece with short names, 36 for the first block, 12 for a later one, 0 if nothing is new | As now |
| The estimate is on the safe side | [Six real tokenizers](EVIDENCE.md#how-many-tokens-a-text-takes) | At most 1.03 real tokens for each estimated one in 99% of English, code, JSON records, logs, hashes and numbers. Base64 and many other languages take more. | 1.05 |
| It brings in what is needed | [832 steps with two needs each](EVIDENCE.md#how-to-share-a-budget) | Between no gain with 250 tokens and 7.8 points with 2,000, against the better tool first and then the other | Better than one after another |
| It is quick | 200 pieces of 700 characters from two sources, a budget of 20,000 tokens, on one core: [`bench/cost.py`](EVIDENCE.md#what-one-use-costs) | 44 ms. If hundreds of pieces must come and don't all fit, it can take seconds. | 100 ms |
| It is cheap to use where an agent runs | A cloud container with 4 cores: [one call of the command](EVIDENCE.md#what-one-use-costs) with 50 pieces of 100 words, and installing it | 66 ms and 22 MB of memory. 1.2 seconds and 320 KB. | 100 ms, 5 seconds |
| **An agent does better work with it** | Same tasks in three ways, solved or not, and tokens for each solved task: with this package, with one source after another until the budget is full, and with everything in the prompt | **Not measured** | Better than one after another |
| **A stranger can use it** | Someone new follows the README | Three AI agents that knew nothing of it did so: the example worked at once, and two built a loop of ten steps with it. Each had to find out things by trying, which the README says now. **No person has tried it.** | Ten minutes, no question |

The last two matter most, and nothing above them can stand in for them.

**If it has to run elsewhere,** such as on a server of your own, nothing here is in the way: it keeps nothing between two calls, and a text goes in and a text comes out. This package has no way of its own to send work elsewhere, because at 66 ms for a call there is little to win.

## Work ahead

| Step | Done when |
| --- | --- |
| 1. Pack, as a command and a library | This version |
| 2. Show how to use it with agents that somebody else built, over their hooks | It works with agents of two vendors, and someone who has not seen this project gets it to run from the guide |
| 3. Compare on real tasks, in the three ways above | At least 30 tasks for each, with the difference and how sure it is. The owner decides on the run, because it costs money. |
| 4. Publish it as a package under a name of its own | The owner has chosen the name. `agent-context` on PyPI is a different project. |
| 5. Connect it to agent-cognition, as an optional part | A run with a stand-in model shows it, and the start of the prompt is the same bytes after a restart |
| 6. Learn from use: which pieces were left out and asked for later | Someone uses it for real work |

**When to stop.** If step 3 shows no gain over one source after another, this package gets no more features, and its README says so. Until then nothing is added for a need that nobody has: no scores, no summaries, no store, no settings for one vendor.

## Choices, and what would change them

| Choice | Kind | What would change it |
| --- | --- | --- |
| Blocks are added and never rewritten | Inference from [published results](EVIDENCE.md#adding-or-rewriting) and from prices as they are now | Reading from a cache costs a vendor's customers more than about 15% of the full price |
| Room is shared by turns, by size | [Measured here](EVIDENCE.md#how-to-share-a-budget) with invented data. Simple turns do as well, but know no shares. | Step 3 |
| One long piece can take more than the share of its source | [Measured here](EVIDENCE.md#how-to-share-a-budget): making it wait gained nothing. Opinion: what a source finds the most useful should not lose against the tenth find of another. | Use in which one source crowds out the others |
| The order in the text is the caller's | Backed by published results that [contradict each other](EVIDENCE.md#where-a-piece-stands) | One order that wins with several vendors' models |
| Tags that look like XML | Opinion: they can be closed safely, and all vendors' models know them. Not compared with other forms. | A comparison with models of two vendors |
| A sentence says that information is no instruction | Assumption: it does no harm, and it is no protection | The same |
| Tokens are estimated high rather than low | Opinion: too long a prompt fails, and too short a one only holds less | A caller for whom it is the other way round brings an own count |
