# folio-skill maintainer guidance

This repository packages a reference-grounded UI design skill. SKILL.md is canonical. Use editable code or native Figma/Penpot objects according to the request; generated images are optional assets or an explicitly requested image-only deliverable.

- Preserve working Awwwards/One Page Love connections, REFERENCES.md, reference routing, provider tools and safe installer behavior. Do not import paid-service requirements or install external skills to imitate their workflows.
- Keep entrypoints, usage guides, agent metadata and installer package aligned. Historical docs are evidence, not execution instructions.
- Keep the default small: understand the brief, inspect relevant references, establish the content structure, implement, inspect and repair. No mandatory approval waterfall, reference quota or universal visual style. Respect actual user checkpoints and budgets.
- Preserve unrelated user changes. Keep authored guidance in English and product-specific material in the target project.
- Run `python -m unittest discover -s tests -v` after package changes. For browser helper changes also run `node --test tests/browser_audit.test.cjs` using existing Playwright/browser dependencies. Test packaging and real failures, not whether prose contains favored phrases.
- Passing tests cannot establish aesthetic quality, model compliance or token savings. Record those separately through observed design experiments.
