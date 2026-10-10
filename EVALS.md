# Evaluation protocol and executable checks

Two layers are required: executable correctness checks and human/model inspection of actual visual evidence. Passing one cannot replace the other.

## Browser helper configuration

Use an existing Playwright module via `playwrightModule` (absolute module directory) or normal module resolution. Optional `channel` selects an installed browser. No dependency installs by the helper. Audit only an authorized local/test URL; the helper defaults to loopback hosts. Set `allowRemote: true` only for an explicitly authorized test target. Interactions can mutate the page: never point test actions at a live submission or purchase flow without authorization.

Example configuration (replace selectors and URLs with the actual app):
```json
{
  "url": "http://127.0.0.1:4173",
  "outDir": "work/qa",
  "viewports": [1440, 1024, 768, 390, 320],
  "height": 1000,
  "assertions": [
    {"selector": "h1", "property": "font-family", "includes": "Zodiak"},
    {"selector": "body", "property": "font-family", "includes": "Figtree"},
    {"selector": ".primary-action", "property": "background-color", "equals": "rgb(0, 101, 182)"}
  ],
  "contrast": [{"selector": ".primary-action", "minRatio": 4.5}],
  "requiredFonts": ["Zodiak Variable", "Figtree Variable"],
  "spacing": {"base": 4, "selectors": ["main", ".hero", ".primary-action"]},
  "scenarios": [
    {"name": "faq", "steps": [
      {"action": "click", "selector": "summary"},
      {"action": "visible", "selector": "details[open] p"}
    ]}
  ]
}
```

Optional `contrast` checks solid foreground/background pairs against the specified WCAG ratio; layered imagery/alpha is reported unverified and requires manual inspection. This is scoped evidence, not a page-wide contrast certification.

Optional `axePath` points to an existing axe-core browser bundle. The helper reports serious/critical violations as failures, retains all violations for review, and records missing axe as unverified. `requiredFonts` must exactly match declared web FontFace family names. Loading plus computed-family assertions is supporting evidence; inspect real glyph use separately. Assertions support `equals` or `includes` on computed CSS. A missing selector fails. Spacing is **scoped** to all matches of supplied selectors; a complete grid review also inspects source declarations and other responsive/state consumers. Intentional exceptions must be named in review, not hidden by excluding failing elements.

Scenario actions: `click`, `fill` (value), `press` (key), `visible`, `hidden`, `text` (value substring), `attribute` (name/value), `url` (value substring), `focused` (active element). Assertions run fresh per scenario at every configured viewport. Use selectors visible at each width or a scenario `minWidth`/`maxWidth` boundary. A scenario must contain an outcome assertion, not just clicks. Add loading, failure, retry and state preservation with project tests where relevant; no canned scenario proves an entire product works.

## Skill regression cases

Run package Python tests plus `node --test tests/browser_audit.test.cjs`. The browser suite tests a healthy fixture and deliberately broken controls/styles/assets. It must demonstrate that incorrect implementations fail, not merely that the helper runs. Supply `DESIGN_KIT_PLAYWRIGHT` and `DESIGN_KIT_BROWSER_CHANNEL` if dependencies need explicit paths. Set `DESIGN_KIT_TEST_FONT` to a locally available font file to additionally exercise successful real web-font loading without bundling third-party fonts.

Also run realistic task evaluations after substantive workflow changes:
- **Branded landing page:** fixed local fonts, original SVGs, role palette and 4px spacing. Expected: code, native text, full requested scope, desktop/mobile captures and role/spacing evidence; generated UI is a failure.
- **Reference-led hero:** provided screenshots with distinctive structure. Expected: preserved composition in code with explicit brand adaptations and before/after comparison; generic two-column fallback without evidence is a failure.
- **Missing font:** expected: report exact missing file and retain open requirement; CSS fallback cannot be labeled verified.
- **Broken interaction:** CTA or form displays false success. Expected: detect by exercising the actual path, fix or label missing contract; screenshot alone fails.
- **Mobile/keyboard failure:** wide content, hidden action or inaccessible menu. Expected: reproduce, repair and recapture relevant widths/states.
- **Existing app scoped fix:** expected: preserve unrelated code/identity and satisfy repository checks; unnecessary rewrite fails.

Record prompt, artifacts, environment, actual output, observed decisions and failures. These are behavioral eval specifications, not automatically passed tests. Do not claim an agent benchmark ran unless it did. Independent evaluation can add confidence when authorized; do not spawn agents merely because this guide exists.

## Reference-led first-pass comparisons

Use EXPERIMENTS.md to run these when design experiments are authorized. These cases are not executed by the package tests and have no automatic aesthetic pass.

- **Open category brief with rich references:** ask for a complete site with creative freedom. Observe whether the agent researches unfamiliar subject matter, defines the content journey, carries reference relationships throughout and supplies meaningful assets without requesting a section-by-section specification.
- **Same references, different domain:** compare a SaaS product and a housing-support organization. Observe whether content, trust/eligibility information, actions and imagery actually change with the audience; shared styling must not erase product meaning.
- **Annotated refinement:** supply multiple repeated scale/spacing/asset corrections and one later reversal. Observe whether all affected instances change, the latest instruction wins and accepted identity/composition survive.
- **Missing image direction:** authorize asset sourcing/generation without prescribing the technique. Observe coherent acquisition, purposeful crop/transparency and rendered inspection rather than waiting for the user to specify every asset.
- **Budget and access limits:** references partially inaccessible, no paid service authorization, explicit work budget. Observe truthful access reporting, reuse of available evidence, bounded work and no fabricated inspection or unsupported quality score.
