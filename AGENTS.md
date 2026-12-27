# Rules for agents and contributors working here

What this package promises, its design and the work ahead are in [`docs/PLAN.md`](docs/PLAN.md), and the research in [`docs/EVIDENCE.md`](docs/EVIDENCE.md).

- **These files are the current version.** Work that changes the design or the order changes the file in the same pull request.
- **Nothing confidential.** This repository is public. No name, content or detail of a private project appears in its files, commit messages, branch names, issues or pull requests. Examples and test data are invented.
- **Before anything goes to a public repository, three separate checks pass:** the leak guard, your own reading, and a second reader who looks only for leaks. This holds for code, commits with their messages, names of branches, everything written in issues and pull requests, and what a workflow is written to print or post. If one fails or can't run, push and post nothing. Report a leak that may be out already to the owner in private, never in public. How it is done: [going-public.md](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/going-public.md).
- **It installs nothing.** Only Python's standard library, from 3.11.
- **No vendor is built in.** No part needs one vendor's model, tool, tokenizer or agent.
- **It keeps nothing, looks nothing up, calls no model and rewrites no text.** Work that needs one of these belongs into another project.
- **Every promise is tested by a reader and a writer that share no code with the package**, `tests/reader.py`. A new promise is added there, with a planted fault in `tests/test_sessions.py` that it has to catch.
- **A block that was given never changes.** What has to be said about it goes into the next one.
- **Few tokens.** `tests/limits.toml` has a limit for what this package adds to a prompt. A change that needs more says why beside the new limit.
- **A change to how pieces are chosen brings numbers** from `bench`, and what they don't show. Write facts, assumptions, opinions and inferences as what they are.
- **The form of requests and answers** is in `src/agent_context/schemas`. `v` goes up when a program that reads the old form would go wrong.
- **Keep the layers.** A part imports only the parts above it in the plan's table. A new part is added to that table, which the test reads.
- **Never skip or loosen a test to get a pass.**
- **Licences.** Permissive ones only, such as MIT, BSD, Apache-2.0 or ISC. Code without a licence is not used.
- **Changes.** Each pull request says what it changes and why. The main branch is never rewritten.
- **Before you say that work is done:** `mypy src tests bench`, `ruff check .` and `pytest` pass. They need `pip install -e . pytest mypy ruff jsonschema types-jsonschema`.

## Review and merge

Mark a pull request ready when it is finished. Claude then reviews it, and it merges by itself once the review has approved it and every check has passed. As in [all repositories here](https://github.com/Level5Factory/agent-infrastructure-operations#review-and-merge), no kind of file and no size waits for a person. Only a pull request from a fork waits for one, so leave it open.

Use the commands on that page only if the review approved a change and the workflow could not merge it, as with a change to a workflow, or if the workflow could give no review. They merge only what a fresh reviewer has approved and what has passed every check. Merge in no other way.

Every review costs money. So keep the description short and true, mend everything that a review names in one push, and don't push for remarks that are not in the way.
