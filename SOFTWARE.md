# Frontend implementation is the default

Use the project's existing runtime, architecture, semantic tokens and components. For a greenfield page use the simplest editable frontend that fulfills behavior and delivery needs; do not require a framework or image generation. Inspect repository instructions and user changes before edits.

Implement the requested composition directly. Build a complete vertical slice early: real fonts and SVG, actual layout, truthful copy, meaningful media, responsive behavior and primary action. Extract components from genuine reuse; do not build a speculative design system before a page.

Use semantic HTML, accessible names, visible keyboard focus and correct link/button behavior. Menus, FAQ, dialogs and forms must function. Exercise open/close, Escape, focus restoration, input validation and error recovery where present. Existing APIs may be consumed within scope; do not create a backend without authorization. A frontend-only form must not pretend it sent anything.

Use stable responsive layout rather than screenshot-specific absolute positioning. Deliberate edge bleed or wide exploration tracks belong to local containers with reachable content and working controls; do not hide accidental page overflow with a global clip. Maintain the chosen composition's reading order and media role on mobile, not merely stack arbitrary desktop columns. Account for long copy, zoom/reflow and real font loading. Implement motion only for a concrete purpose, inspect it running, and respect prefers-reduced-motion.

Run appropriate build/type/lint and browser checks from [QA.md](QA.md). Add tests for meaningful behavior/risk, not assertions that merely restate class names. Prefer existing tooling; [scripts/browser_audit.cjs](scripts/browser_audit.cjs) can supply a baseline audit where Playwright is available. It is not a complete accessibility or visual evaluator.

Deliver runnable source and actual browser preview. Publication and external writes remain separately authorized. Preserve a usable result and report specific unresolved contracts instead of replacing functionality with fabricated success.
