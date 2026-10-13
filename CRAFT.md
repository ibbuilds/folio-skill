# Visual system craft

Read before developing or changing visual foundations, components or UI, and for a review of those concerns. Apply only the affected sections. [SKILL.md](SKILL.md) owns the procedure and user checkpoints. This resource defines what to inspect and demonstrate within that scope.

## Make the requested quality observable

Set the review lens from the user's complaint and accepted direction. For craft repair or protected system alignment, investigate type, colors, spacing, control families, assets and material treatment first; retain adequate behavior and accepted composition. For authorized presentation elevation, assess composition and interaction opportunities through [APPROACHES.md](APPROACHES.md) first, then use this resource to verify their execution. Investigate navigation/content/flow when relevant evidence puts them in scope. A system-level cause can be a shared padding rule or missing color role, without any page-layout change.

Keep a compact visual contract in the target's existing record or working notes: `affected role/family -> expected relationship or explicit requirement -> source/rationale -> canonical owner -> actual view/measurement -> unresolved mismatch`. Reuse the accepted reference map and source paths. Separate mandatory requirements, protected source treatments and proposed aesthetic choices. Capture numerical rules and explicit exclusions accurately; a vague vibe summary must not replace them. Preserve scoped approvals and distinguish accepted originals from unreviewed additions.

For every requested defect, establish a concrete failure in the current view or source, then its expected result. If access is insufficient, mark that item unobserved. Do not infer that it passes from a design MD, successful build, matching token names or another component's capture. Propose necessary craft improvements beyond defects through the same scoped review, with their expected visible contribution.

## Consistency before evolution

When the request is to complete or align a library with accepted products, use those products' actual controls, tokens and assets as visual authority. Reuse the confirmed aesthetic and sufficient evidence without reopening vibe discovery or imposing a new reference quota. Find the closest accepted implementation: component variant, composed pattern, template or working screen. Prefer its actual APIs/instances and layout relationships to regenerating an approximation from prose or token names. Inspect existing stories/examples and production usage when available; documentation access alone does not establish reuse. Compare derivatives/additions at equivalent sizes/states and preserve correct originals. Where no counterpart exists, extend the closest relevant pattern and review the proposed relationship; source conflicts need a scoped resolution rather than an average of both treatments.

For whole-library work, derive a compact coverage map from actual exports/catalog entries, real consumers and required missing pieces: `shared rule/owner -> affected families/variants/states/containers + consumers -> observed evidence -> fixed/verified/open`. Keep it beside the visual contract in the existing target record across batches and context changes. A repair can be implemented but still unverified. Group equivalent cases under their shared rule; justify representative inspection and list exceptions rather than capturing every duplicate. Include the library's own presentation when in scope. New feedback that applies across the UI updates this map and reopens affected verification, instead of becoming another isolated patch.

Close the requested consistency baseline only when its required cases are verified; deferred/unobserved cases keep a whole-library claim incomplete. Use the map to show what a batch resolved and what remains, then present it at the user-requested checkpoint or final delivery. Refining already valued originals, adding speculative variants or changing the identity is a separate open design choice requiring the user's scope; it is not necessary to complete the library. A broad improvement request can authorize evolution, but does not erase protected treatments.

Calibrate visual judgment on an accepted composition before extending it: identify the intended attention order, relative type/control scale, spacing rhythm and level of asset detail. Add only useful relationships to the existing visual contract, with their source and allowed variation. Compare the new pieces together in a real composition at the same viewing scale: does a secondary mark outshine the primary identity, does supporting text compete with headings, or do equivalent controls feel unrelated in weight/density? Then inspect the discrepant region closely and trace its owner. Equal token values, a valid grid and individually correct tiles can still produce an incoherent ensemble. Use this comparison to find unreported siblings of the user's examples; the user supplies direction, not an exhaustive defect inventory.

## Color roles, not just swatches

Map the roles the actual interface needs to canonical tokens: canvas and layered surfaces; primary/secondary/supporting text; passive and interactive borders; filled/subtle actions and their foregrounds; selected/pressed/hover treatments; focus; disabled; and applicable status/feedback roles. Separate decorative/brand colors from operational semantics. A monochrome identity can have rich surface, border and state distinctions without acquiring unrelated hues.

Identify missing or overloaded roles from the rendered consumers. Reuse or derive the needed values within the approved palette and theme strategy; increasing shade count alone is not improvement. Document purpose, pairing, state and usage beside the existing definitions, with aliases when supported. Specify only required themes; new themes or a fixed palette size are not defaults.

Inspect actual text/background and control/background pairs in the applicable states and themes. Test readable hierarchy and distinguishability in context; measure required contrast using the effective background, including transparency/layers. A palette preview cannot establish contrast for its consumers. Check that intended state differences survive implementation and that arbitrary local hex values do not create competing role definitions.

## Typography as applied styles

Define the necessary styles by content role, such as display/title, section heading, body, control label, supporting text, metadata and numeric/code content. These are candidates, not a mandatory inventory. For each used role, specify its canonical family, loaded weight, size, line-height, tracking, case/features and responsive rule where relevant, plus when to use it. A font name and heading scale alone do not resolve a system.

Render real labels, paragraphs, mixed lengths and relevant numeric/code content. Verify the actual font and weight load; inspect fallback/synthetic-weight drift, baseline alignment, wrapping, measure and rhythm at the intended size/container. Compact labels and long-form copy may need different leading. Choose role relationships that express the confirmed aesthetic rather than imposing a universal font, ratio or tracking prescription. Keep repeated roles consistent and purposeful exceptions explicit.

## Spacing and geometry have owners

Reuse the project's required grid/scale. When the user requires strict multiples of a unit, check affected gaps, margins and paddings against it; propose a necessary exception explicitly instead of silently inventing an optical exemption. A grid for spacing does not automatically govern borders, font sizes or every geometry value.

Trace effective rendered values to the owning layer: intrinsic control padding; icon/label gap; field label/help/error spacing; row/stack gap; container inset; or page rhythm. Inspect cascade/variant overrides and actual bounds. Repair the shared owner when it causes repeated symptoms; avoid compensating local margins that leave the underlying rule inconsistent.

Compare text-only and icon-bearing controls of the same size. Verify logical leading/trailing insets, icon-to-label gap, text baseline, actual icon bounds and stable height. Reserve space for trailing adornments/chevrons so content cannot collide with them or the outer edge. Distinguish padding from border-box dimensions and visible glyph bounds. Inspect tight/long content and narrow containers; central alignment or a declared token does not prove adequate breathing room.

## Component families and states

Group affected variants by their shared visual rules. Check related controls together in the same theme, scale, content conditions and container, then in a real consumer. Preserve differences their jobs require; consistency means stable relationships, not making every control identical.

| Family in scope | Relationships to demonstrate |
| --- | --- |
| Actions | Height, label style, insets, icon gap/size, geometry and state feedback across needed sizes and text/icon variants. Introduce an icon-only action only when a real use requires it. |
| Text input, textarea, select and search | Shared label/text/border/surface language, appropriate height or line behavior, content/adornment clearance, and consistent focus/error/disabled rules. Preserve an approved search composition. |
| Checkbox, radio and other selection controls | Indicator geometry, mark treatment, label gap, baseline and selected/unselected/focus/disabled distinction. Preserve the correct selection and keyboard semantics when adapting appearance. |
| Field wrappers | Label, help/error, required indication and spacing around the actual input. Distinguish wrapper responsibilities from the input primitive; reconcile duplicate presentation/API roles without deleting meaningful semantics. |
| Repeated panels, rows and overlays | Shared surface/elevation, borders, insets and content hierarchy; inspect both isolated specimens and affected compositions. |

Use existing component APIs and state mechanisms. For each affected family, exercise the required default, hover/pressed, focus, selected, disabled, loading and invalid states as applicable. Inspect the visual outcome, not just prop coverage. A few static happy-path tiles cannot certify the family. Keep the inventory tied to current work rather than inventing unused variants or future controls.

## Icons, marks, assets and finish

Follow [icon sourcing in REFERENCES.md](REFERENCES.md#icon-sourcing-workflow) whenever icons are needed. Inventory existing assets and protected icon choices; otherwise select through the curated catalog. Keep stroke, weight, sizing and alignment coherent within the chosen family. Inspect the effective SVG/viewBox bounds and appearance at actual control sizes. Do not extrapolate one control's icon/text ratio to every family: compare roles, density and optical bounds, retaining purposeful source differences. Access to a broad icon set is not a requirement to display every icon.

Distinguish a base symbol, wordmark/lockup and approved contextual rendering. Compare the source asset and accepted in-product treatment before proposing changes. Preserve valued enhancements and identity relationships; possession of a raw asset does not establish the final appearance. New artwork or changes to the base mark require the actual scope/authorization. Check clipping, resolution, cropping, transparency, theme/background fit and consistency across needed uses.

For asset derivation, distinguish the available original's location/format and required region from the requested outputs and treatment. Use the supplied source when sufficient; do not demand the output format as a missing original. Preserve the original, inspect the extraction, then apply the authorized product treatment before generating dependent artwork. Source fidelity does not override an accepted target palette, exclusions or primary/secondary brand hierarchy. Trace derivatives to their treated source; a correction to that source requires regenerating or rechecking affected derivatives and consumers. Judge the result in its composition as well as in isolation. SVG vectorization requires vector geometry; wrapping a bitmap in SVG is still raster content and must be described accurately. Record genuine fidelity/access limits without substituting an invented source.

Choose material, depth, texture and motion from accepted direction and reference achievements. Evaluate their role, intensity and coherence on real content. Useful finish can raise visual quality; adding every source effect or cloning its brand cannot. Inspect actual motion when it is part of the claim, including the relevant reduced-motion behavior.

## Responsive in every UI batch

Plan responsive behavior while developing the treatment, including system specimens, components and sections. Reuse the target's supported viewport/container range and existing breakpoints; clarify a material unknown instead of assuming desktop-only scope. For an embedded panel or desktop host, inspect its resizable containers rather than claiming unsupported phone behavior. Responsive work stays inside the requested region while checking affected dependencies.

Inspect the actual result at narrow, medium and wide supported sizes, on both sides of affected breakpoints and at intermediate widths where content starts to fail. Select representative widths from the layout and real content, not only familiar device presets. Resize the working view or canvas constraints when supported; static small/large captures alone do not establish behavior between them. A component must work in its real parent, not merely in a full-width specimen.

Check intrinsic sizing, min/max constraints, grid/flex wrapping, spacing and type hierarchy; long labels, multiline help/errors and populated states; image aspect/crop; and overlay/menu anchoring and viewport edges where applicable. Preserve meaningful actions and content as composition adapts. Diagnose unintended clipping, collisions and page overflow at the owning rule instead of hiding them with global overflow suppression. A table or other deliberately scrollable region needs an intentional, usable treatment. Hover-only affordances need an appropriate touch/keyboard equivalent when those inputs are supported.

Repair affected responsive failures inside the batch and recheck the relevant sizes/states and shared consumers. Show concise actual narrow/wide evidence plus the significant intermediate/state findings at the requested review milestone or final delivery; record the inspected viewport/container range and remaining limits. In canvas/design-only work, verify the supported resizing/layout constraints and label behavior not executable there. One desktop capture, breakpoint declarations or a successful build cannot justify a responsive-complete claim. Missing inspection remains an explicit unverified requirement.

## Evidence before the batch is presented

Use the existing preview and canonical implementation, with loaded fonts/assets. Batch inspection of affected families and their consumers; show readable actual captures in the user's preferred medium. Use the source and current/proposed views under equivalent states/content/viewport when comparison matters. For code, pair visual findings with computed styles, bounds and token/component ownership; for canvas, inspect actual properties and bindings. Retain useful evidence once rather than running a separate capture trip per rule.

Reconcile each visual-contract item with an observed result or explicit unresolved gap. A repaired example does not close unseen variants. Reinspect affected states/consumers after a shared repair. Update the affected canonical design documentation to describe the verified roles/usage, linking values/APIs instead of duplicating them. Present the visible contribution, protected treatments retained and remaining gaps at the requested review milestone or final delivery. Mechanical consistency and aesthetic acceptance remain distinct; a positive summary certifies neither.
