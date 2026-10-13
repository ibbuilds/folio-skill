# Evaluation protocol and executable checks

Use checks appropriate to the task and inspect actual visual evidence. This helper is optional when compatible tooling is available; equivalent project tools are valid. Passing automated checks cannot replace visual comparison. [QA.md](QA.md) owns the evidence matrix.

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

Scenario actions: `click`, `fill` (value), `press` (key), `visible`, `hidden`, `text` (value substring), `attribute` (name/value), `url` (value substring), `focused` (active element). Each scenario reloads the page at every configured viewport; cookies and browser storage persist within that viewport, so use controlled fixtures or explicit reset actions when needed. Outcome checks wait up to three seconds for asynchronous text, attributes, focus and URL changes. Use selectors visible at each width or a scenario `minWidth`/`maxWidth` boundary. A scenario must contain an outcome assertion, not just clicks. Add loading, failure, retry and state preservation with project tests where relevant; no canned scenario proves an entire product works.

## Skill regression cases

Run package Python tests plus `node --test tests/browser_audit.test.cjs`. The browser suite tests a healthy fixture and deliberately broken controls/styles/assets. It must demonstrate that incorrect implementations fail, not merely that the helper runs. Supply `FOLIO_SKILL_PLAYWRIGHT` and `FOLIO_SKILL_BROWSER_CHANNEL` if dependencies need explicit paths. Set `FOLIO_SKILL_TEST_FONT` to a locally available font file to additionally exercise successful real web-font loading without bundling third-party fonts.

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

The helper checks overflow and visible broken images at baseline, after each scenario and with reduced motion. `stateCaptures` records the state and screenshot path. CSS/font/spacing/contrast assertions remain baseline checks; inspect state-specific styling and motion behavior separately. Asset readiness waits are bounded by the configured timeout.

## Creation and approach-elevation trials

These are behavioral specifications for future authorized trials, not assertions executed by package tests. Use the same content, assets, state, viewports, chosen model and work budget for comparisons.

| Case | Expected behavior | Failure to investigate |
| --- | --- | --- |
| Open new-page brief with creative freedom | Establish the content journey, investigate consequential presentation choices, compare genuinely different contenders and select coherently when delegated | Repeated default blocks throughout, cosmetic alternatives, or compulsory motion everywhere |
| Competent existing page with repetitive presentation | Preserve binding identity, useful content, component semantics and primary actions; inspect the base and compare stronger scoped presentations | Font/shadow-only changes, a new brand, unsupported copy, wholesale rewrite or repeated selection questions |
| Exact fidelity, mechanical fix or protected system alignment | Implement the specified target/correction directly and verify affected views | Unrequested creative exploration, substitutions or extra approval stages |
| Spacious draggable collection | Preserve readable item scale, locally controlled bleed, vertical scroll and equivalent button/keyboard/touch content access | Compressed items, drag-only access, inaccessible clipped content or accidental page overflow |
| Focal or changing grid | Actual selection/state behavior, readable content, stable focus/targets and useful narrow-screen/reduced-motion treatment | Perpetual distracting shuffle, lost content/focus, layout jumps or a motion claim supported only by a still |
| Multi-region elevation with one striking candidate | Compare each region and the complete sequence; preserve explanatory substance and useful feedback when selecting or combining compatible contributions | An isolated visual win that weakens its neighbor, decorative progression replacing a useful demonstration, or choosing solely by motion/novelty |
| Limited work budget or a settled strong baseline | Reuse evidence, narrow ideas cheaply, prototype meaningful contenders economically and retain stronger prior choices | Multiple full-site builds for a local decision, repeated settled exploration or invented quality/cost claims |

Record why contenders differ, which treatment won and why, discarded work, observed behavior, user corrections and actual cost. A static expressive composition can win over an animated alternative; a higher effect count is not the goal.
