# Browser and visual release gates

Run these checks for the actual requested scope. Small changes reuse existing evidence and test affected views; whole-page work must cover the full page. Store evidence in the target's work directory and final deliverables in its designated output location.

## Required evidence matrix

| Gate | Evidence needed | Failure handling |
| --- | --- | --- |
| Scope/content | All requested regions; correct copy; no invented proof/contact claims | Implement missing content or identify the unavailable fact |
| Exact brand | Original assets; real font files/loading; tokens and semantic usage; requested spacing in source and consumers | Correct implementation; missing font remains unresolved |
| Runtime | Build/type/lint checks appropriate to stack; no relevant console errors or failed critical assets | Reproduce and repair |
| Responsive | Full-page and key-detail captures at desktop, mobile, tablet and an intermediate width; check smallest supported width and breakpoint edges | Repair wraps, overflow, crops, action access and ordering |
| Behavior | Exercise primary CTA, nav, menus, FAQ/form/dialog states that exist; success/failure/recovery where relevant | Fix dead/misleading controls; disclose missing backend |
| Accessibility | Automated axe or equivalent when available; keyboard/focus, accessible names, contrast, 200% zoom/reflow and reduced-motion checks | Repair in scope; disclose untested coverage |
| Performance | Inspect media/font loading and layout shifts; measure suspected slowness against project budgets | Optimize measured causes; no invented Lighthouse/CWV scores |
| Visual fidelity | Actual implementation vs the settled target at comparable scale; for authorized elevation compare the selected stronger approach with the baseline while preserving binding constraints | Correct material drift; a deliberate scoped recomposition can improve the baseline, and automation does not certify taste |
| Consequential open presentation choice | When comparison can resolve the decision: materially different contenders, comparable content/state, selection rationale and actual behavior where it defines the idea. Settled specified approaches bypass exploration. | Revisit cosmetic alternatives or unsupported mechanisms; retain the baseline if contenders lose |

Default capture widths for a new responsive website: 1440, 1024, 768, 390 and 320 CSS px unless the supported range differs. Check just below/above affected breakpoints. Wait for fonts and required images, scroll to load lazy media, then capture; record failed loads. A tiny full-page thumbnail cannot verify copy or optical detail: inspect readable crops at 100%.

## Automated baseline

Run `node scripts/browser_audit.cjs path/to/audit-config.json`. Read [EVALS.md](EVALS.md) for configuration. The helper writes viewport screenshots, machine findings, scoped assertions and explicit unverified areas. A nonzero exit is a finding to diagnose. The helper has no authority to certify beauty, full accessibility, backend persistence or project-wide token compliance.

Inspect configured coverage: absent assertions are untested, not passed. Check every supplied exact requirement with an assertion or documented manual evidence. Review generated JSON and screenshots, not merely the exit code.

## Visual review — mandatory after rendering

Compare the live result with the lead reference and each mapped supporting decision:
1. Does the dominant composition survive with this product's content and brand?
2. Do type size, wraps, optical spacing, image crop and whitespace work at actual scale?
3. Does each section advance the story with deliberate density and pace?
4. Are important controls easy to identify and consistent in states?
5. Are assets meaningful, sufficiently sharp and free from fake or generic placeholders?
6. Is there a material regression outside the target?

Write concrete findings, their location and expected correction. Distinguish a requirement violation, a material craft/usability defect, and an optional preference. Repair the first two autonomously within scope and repeat affected tests/screenshots. Stop once required gates are met; do not invent a mandatory pass count or endlessly chase effects. If capability/budget/input blocks a gate, deliver an explicitly incomplete result with evidence and the exact blocker.

Only mark **verified** for observed checks; mark **accepted** only after user acceptance. No self-awarded premium score, fabricated independent review, or assertion that automated tests guarantee design quality.
