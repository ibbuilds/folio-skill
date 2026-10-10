# Design Kit

Build reference-grounded websites and UI in editable frontend code. Start with [SKILL.md](SKILL.md). Understand the domain and structure the content before styling; use supplied references, take responsibility for assets, and inspect the actual result. Creative freedom does not require a giant prompt or an approval waterfall.

Core guides: [design playbook](DESIGN_PLAYBOOK.md), [reference routing](REFERENCE_ROUTER.md), [assets and foundations](FOUNDATION.md), [implementation](SOFTWARE.md), [visual/technical QA](QA.md), [evaluations](EVALS.md). Image generation supports [optional assets or explicit image-only work](IMAGE_WORKFLOW.md). [Experiment records](EXPERIMENTS.md) distinguish first-pass quality from revision quality and cost.

## Install or update

From this repository, `python scripts/install.py --scope user --host codex` installs globally into the user's `.agents/skills/design-kit`. Add `--check` to inspect drift without writing. Existing managed copies update safely; locally edited or unmanaged files are refused. Back up and reconcile those edits before replacing a modified installation. Run `python scripts/install.py --help` for other hosts and project scope. Installation does not alter MCP/model settings or publish upstream.

## Validate

```
python -m unittest discover -s tests -v
node --test tests/browser_audit.test.cjs
```

The second command needs existing Playwright/browser dependencies; see EVALS.md. Technical passes do not certify taste. The [October audit](docs/2026-10-10-AUDIT.md) records source comparison, observed experiments and limitations. Earlier docs under `docs/` are historical evidence unless explicitly identified as current usage guides.
