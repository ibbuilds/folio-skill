# folio-skill

Build reference-grounded websites and UI in editable frontend code or native Figma/Penpot canvases through the available bridge/MCP. Start with [SKILL.md](SKILL.md). Understand the domain and structure the content before styling; use supplied references, take responsibility for assets, and inspect the actual result. One entrypoint routes creation and existing-design elevation. [APPROACHES.md](APPROACHES.md) is conditional internal guidance for stronger presentations, meaningful alternatives and delegated selection; direct fixes/fidelity work bypass it. Creative freedom does not require a giant prompt or an approval waterfall.

Core guides: [design playbook](DESIGN_PLAYBOOK.md), [reference routing](REFERENCE_ROUTER.md), [assets and foundations](FOUNDATION.md), [implementation](SOFTWARE.md), [Figma/Penpot](CANVAS.md), [visual/technical QA](QA.md), [evaluations](EVALS.md). Image generation supports [optional assets or explicit image-only work](IMAGE_WORKFLOW.md). [Experiment records](EXPERIMENTS.md) distinguish first-pass quality from revision quality and cost.

## Install or update

From this repository, `python scripts/install.py --scope user --host codex` installs globally into the user's `.agents/skills/folio-skill`. Add `--check` to inspect drift without writing. Managed installations under the former `design-kit` name migrate automatically to `folio-skill`; edited managed files block migration and unrelated notes are preserved. Existing managed copies update safely, including removal of explicitly retired files only when their recorded hashes still match; locally edited or unmanaged files are refused. Back up and reconcile those edits before replacing a modified installation. Run `python scripts/install.py --help` for other hosts and project scope. Installation does not alter MCP/model settings or publish upstream.

## Validate

```
python -m unittest discover -s tests -v
node --test tests/browser_audit.test.cjs
```

The second command needs existing Playwright/browser dependencies; see EVALS.md. Technical passes do not certify taste. The optional [source comparison](RESEARCH.md) records methods and limitations. Dated research, audits and compatibility guides remain in the repository under `docs/` and are excluded from the installed runtime. SKILL.md is the only execution procedure; supporting guides are loaded by task.
