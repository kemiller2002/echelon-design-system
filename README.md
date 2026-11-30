# Echelon Foundry Design System

Authoritative, versioned design contracts for the Echelon Foundry ecosystem.

## Purpose

This repository defines shared brand foundations, semantic design tokens, typography, layout conventions, component specifications, accessibility requirements, and print design contracts. It is **not** a second UI component library.

- **Forma** implements interactive UI components and themes.
- **Forma Studio** documents and previews the design system.
- **Folio** maps the design contracts to reports and print output.
- **Percepta** verifies applicable experience contracts.
- **Dokimos** integrates quality and compliance evidence.
- **Conditor** installs pinned, compatible design-system releases into new projects.

Applications consume immutable, versioned artifacts, not the moving `main` branch.

## Status

**Brand source audit recorded; v1 palette freeze remains pending.** Balanced Charcoal and Bronze is the selected direction. [`brand/AUDIT.md`](brand/AUDIT.md) records the verified source values and historical findings. Owner-approved corporate and Signal marks are recorded in [`brand/logos/catalog.json`](brand/logos/catalog.json); its dated approvals supersede older statements that no approved logo exists. The released Echelon theme carries verified existing colors and does not freeze the candidate palette below. Do not publish candidate values as final brand tokens.

## Consumer review findings

[Signal visual-design findings, 2026-11-10](docs/reviews/signal/2026-11-10/README.md) centralizes the branding audit, screen-by-screen findings, architecture ownership, 136 before-and-after screenshots, report PDF, separate functional evidence, corrected failures and remaining acceptance gates. The complete source evidence is preserved with checksums. This review does not grant whole-application visual acceptance or alter released theme contracts.

### Candidate palette (unverified)

| Role | Candidate |
| --- | --- |
| Charcoal | `#20252A` |
| Bronze | `#B7844B` |
| Warm white | `#F8F7F4` |
| Surface white | `#FFFFFF` |
| Slate | `#64717D` |
| Border | `#DDDAD4` |
| Dark background | `#171B1F` |
| Dark bronze | `#D4A66C` |

These are proposals, **not** frozen or accessibility-approved tokens.

## Echelon theme package (EDS-ADR-002)

This repository owns the Echelon brand for Forma: `theme/` holds the brand manifest, the marketing tokens and the theme CSS; `logos/` holds the owner-approved corporate marks; `dist/` holds the compiled CSS, `asset-manifest.json` and `checksums.txt`, packaged as `@echelon-foundry/echelon-theme` (`1.1.3`, released as GitHub release assets). `tools/build_theme.py` compiles it with Forma's own F# compilers from a pinned Forma checkout (`forma-pin.json`, currently v1.0.0 with `data-forma-brand`); CI checks the committed output, validates assets and scope, runs adversarial fixtures, and proves parity with the Forma v0.14.0 release. Colors are carried from Forma 0.14.0, not a frozen v1 palette. Consumers: [`docs/CONSUMING-THE-ECHELON-THEME.md`](docs/CONSUMING-THE-ECHELON-THEME.md).

### Changes

- **1.1.3** — Brings the marketing theme's light `text-muted` to WCAG AA (4.5:1) on every marketing surface it is used on, by owner decision OWNER-2026-11-30-04 (extending OWNER-2026-11-30-01; recorded in `kemiller2002/echelon-organization-administration`, `work-queue/DECISIONS.md`), approved on 2026-11-30. Light `text-muted` `#686d68` to `#606560`: 5.18:1 on parchment, 5.51:1 on parchment-light and 4.50:1 on stone (it was 4.00:1 on stone). The value is `#686d68` with its lightness lowered at the same hue and saturation, and `#606560` is the lightest such colour that reaches 4.5:1 on stone. It stays lighter than `text-secondary` (`#5f635f`, 4.62:1 on stone), so the hierarchy is kept, with the two now one step apart. The new primitive `graphite-muted-aa` carries it, following the `-aa` pattern of 1.1.2; `graphite` keeps `control.track` (light and dark). Dark `text-muted` (`#e3e0d7`) already passes (at least 8.04:1 on its three surfaces) and is unchanged. Only the marketing sources and `dist/echelon-marketing.css` (plus the version stamps, `asset-manifest.json` and `checksums.txt`) change; `dist/echelon.css` and the application layer carry no `text-muted` and are unchanged. The Forma pin stays v1.0.0. The Forma v0.14.0 parity check allows exactly this value, one primitive addition and one role repoint, in the `marketingCssDeviations` and `marketing` sections of `tests/fixtures/approved-brand-deviations.json`, and only for the marketing CSS.
- **1.1.2** — Extends the five AA colours of 1.1.1 to the marketing theme and the application layer, by owner decision OWNER-2026-11-30-01 (recorded in `kemiller2002/echelon-organization-administration`, `work-queue/DECISIONS.md`), as approved on 2026-11-30. Changed by role, not by hex: only tokens that play the text-secondary, accent-primary or accent-secondary role move. Marketing: light `text-secondary` `#686d68` to `#5f635f`, light `accent-primary` `#905831` to `#8c5530`, light `accent-secondary` `#47756b` to `#406a61`, dark `accent-primary` `#a87e5e` to `#ab8364`, dark `accent-secondary` `#698d84` to `#6f9289` (the same five values as 1.1.1). Application layer: `--echelon-accent-rule` and `--echelon-action-primary` `#905831` to `#8c5530` in light, and `--echelon-accent-rule` `#a87e5e` to `#ab8364` in dark; the dark `--echelon-action-primary` (`#c9a07f`) is not one of the five and is unchanged. Three primitives were shared with out-of-scope roles and are split: new `graphite-aa`, `oxide-bronze-aa` and `oxide-bronze-light-aa` carry the new values for `text-secondary` and `accent-primary`, while `graphite` (`control.track` and `text-muted`), `oxide-bronze` and `oxide-bronze-light` (both `control.active`) keep theirs; `verdigris` and `verdigris-light` only feed `accent-secondary` and change in place. `control.track`, `control.active` and `text-muted` keep their values. No token is added, renamed or removed in the CSS. The Forma pin stays v1.0.0. The Forma v0.14.0 parity check allows exactly these values and primitive splits, listed in `tests/fixtures/approved-brand-deviations.json` (the `marketing` section), and nothing else.
- **1.1.1** — Brings five Echelon brand colours to WCAG AA (4.5:1) on `surface-secondary`, by owner decision OWNER-2026-11-30-01 (recorded in `kemiller2002/echelon-organization-administration`, `work-queue/DECISIONS.md`). Light `text-secondary` `#686d68` to `#5f635f`, light `accent-primary` `#905831` to `#8c5530`, light `accent-secondary` `#47756b` to `#406a61`, dark `accent-primary` `#a87e5e` to `#ab8364`, dark `accent-secondary` `#698d84` to `#6f9289`; ratios on `surface-secondary` are now 4.62, 4.60, 4.60, 4.61 and 4.60 (truncated, as `tools/contrast.py` does). Only `theme/echelon.brand.json` and the files compiled from it change (`dist/echelon.css`, plus the version stamps, `asset-manifest.json` and `checksums.txt`). No token is added, renamed or removed; `control.track`, `control.active`, the marketing theme, the application layer and the logos keep their values. The Forma pin stays v1.0.0. The Forma v0.14.0 parity check now allows exactly these five values, listed in `tests/fixtures/approved-brand-deviations.json`, and nothing else.
- **1.1.0** — Adds the Echelon application layer and self-hosted fonts (owner decisions of 2026-11-09: approve the "foundry ledger" direction, self-host the fonts, keep these capabilities in the Echelon theme as Echelon branding, not in Forma). New `dist/echelon-app.css` (`@layer echelon.app`, every rule scoped to `[data-forma-brand="echelon"]`: tokens, app bar, nav tabs, panels, type roles, button emphasis on Forma buttons, chips, loading), `dist/echelon-fonts.css`, latin WOFF2 subsets of Newsreader, Manrope and IBM Plex Mono in `dist/fonts/` with their SIL OFL 1.1 texts in `dist/fonts/licenses/`. The build fetches the fonts from npm (`tools/fonts.py`) and checks them against recorded integrity and sha256. The validator now checks manifest and checksum coverage of `dist/`, fonts and licences, brand scope, the Forma namespace (use, never define) and font URLs; a Playwright job checks contrast, focus, reflow, motion, chips, fonts and forced colours on Forma 1.0.1. `dist/echelon.css` is unchanged and the Forma pin stays v1.0.0. Load order: Forma `all.css`, `echelon.css`, `echelon-fonts.css`, `echelon-app.css`.
- **1.0.0** — Echelon theme against Forma v1.0.0 (`data-forma-brand`).

## Required first implementation gates

1. Audit the website source, approved EF logo assets, existing Forma and Folio styling, and document exact values with file paths and revisions.
2. Define machine-readable primitive, semantic, light/dark, typography, spacing, component, and print contracts, with schemas and validation.
3. Verify WCAG 2.2 AA contrast and interaction requirements, including foreground/background pairs and non-color status cues.
4. Release immutable, checksummed contracts with compatibility metadata and semantic versioning.
5. Update Forma and Forma Studio; then Folio, Percepta, Dokimos, and Conditor.
6. Migrate one representative application, then plan and verify the remaining applications in waves.

## Governance

- F# first and WASM-first where applicable.
- Reuse existing Echelon tooling and APIs rather than introducing redundant infrastructure.
- No hard-coded application colors without documented, scoped exceptions.
- New application releases pin a known design-system version.
- Changes require unit tests, schema validation, contrast checks, and independent verification.
- Do not merge incomplete work or represent unexecuted tests as passing.

## Planned layout

```text
brand/          # Verified identity, logos, and audit
tokens/         # Primitive and semantic design tokens
components/     # Component behavior and state contracts
patterns/       # Application shell and page patterns
accessibility/  # Testable accessibility requirements
print/          # Folio-compatible print semantics
schemas/        # Machine-readable contract validation
tests/          # Positive and adversarial fixtures
generated/      # Reproducible, versioned artifacts
docs/           # Adoption and migration guides
```

The directories are a planned structure; create them as validated contracts and tests are implemented.
