# Exact foundation in source and browser

Record source, role, implementation owner and verification for each binding choice.

- **Fonts:** use supplied/licensed files or authorized official sources. Inspect family/weight/variable axes, declare actual ranges with @font-face, verify requests and loaded FontFace entries, then inspect rendered glyphs/wraps. A fallback or unavailable weight is an open requirement, not a close-enough match. Match the user language's glyph coverage. Do not download paid fonts without authorization.
- **Icons:** follow [icon sourcing in REFERENCES.md](REFERENCES.md#icon-sourcing-workflow) for source selection, actual asset acquisition, family consistency and license/provenance records.
- **Logos:** for an existing identity, import original SVGs and recolor only authorized fills without redrawing paths. When a concept brief delegates brand creation, design an original native vector identity and preserve its geometry across uses. Use the supplied symbol for favicon when requested. Inspect at real header/mobile/icon sizes. Do not stretch.
- **Color:** map palette ramps to canvas, text, action, focus, border and status roles. Success/warning/error/data colors retain their meanings. Do not use every swatch to prove compliance. Check actual foreground/background pairs, including alpha/images, rather than trusting labels in a palette sheet.
- **Spacing:** honor the requested base (e.g. 4px) for authored margin/padding/gap tokens and responsive values. Audit declarations and computed representative consumers. Auto centering and fluid track widths are layout distribution, not invented spacing tokens; document legitimate exceptions. Do not quietly exempt an explicit user constraint. Border widths, font metrics and transforms are not spacing unless the user includes them.
- **Geometry/media:** define purposeful radii, borders, crops and state treatment. Keep reference imagery's compositional role with appropriate assets. Placeholders may unblock layout but cannot satisfy final art direction.
- **Copy:** distinguish verified facts, historical facts, illustrative data and unknown current details. Preserve useful meaning and avoid fabricated proof or unsupported service claims.

Use existing project tokens. New tokens should express roles, not arbitrary per-component hex values. Do not universalize one project's palette, fonts or spacing rule into all folio-skill projects.
