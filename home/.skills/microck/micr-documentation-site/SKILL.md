---
name: micr-documentation-site
description: Generate, structure, theme, and verify complete Fumadocs documentation sites for a repository. Use when building a Fumadocs docs site from a codebase, adding Fumadocs to an existing app, setting up a Fumadocs brand logo and light/dark palette, selecting Fumadocs integrations (OpenAPI, GraphQL, AsyncAPI, AutoTypeTable, Twoslash, search, llms.txt, MCP, AI chat, OG images), or writing Fumadocs MDX pages. Do not use for non-Fumadocs docs frameworks (Starlight, Docusaurus, Mintlify, VitePress), standalone README/spec/PR prose rewrites (technical-writing), or general marketing and app UI builds.
---

# Documentation site with Fumadocs

Build a complete, accurate, branded Fumadocs documentation site directly from a repository's real source code. Keep every Fumadocs setup detail grounded in **live sources** instead of memory, write **single-mode prose**, and ship a verified **dual-mode palette** with matching light and dark logos.

## Live source rule

Fumadocs updates frequently. Pull setup, imports, CLI flags, and integration syntax from the live sources below before writing Fumadocs code:

1. **CLI agent guides and project audit:** run `npx @fumadocs/cli@latest agent` (plus its subguides `plan`, `write`, `design`, `features`) inside the docs folder, and `npx @fumadocs/cli@latest feature -h` or `npx create-fumadocs-app@latest --help` for current options.
2. **Live docs catalog:** fetch `https://www.fumadocs.dev/llms.txt` to see every current package, layout, plugin, and integration, then fetch the framework index (`https://www.fumadocs.dev/docs/<framework>/llms.txt`) or any specific page as Markdown (`https://www.fumadocs.dev/docs/<path>.md`).
3. **Installed package types:** read `node_modules/fumadocs-*/` exports, `.d.ts` definitions, and `node_modules/fumadocs-ui/css/` stylesheets to match the exact installed version.

## Step 1: Audit the repository and confirm scope

Inspect the target repository before scaffolding anything:

- **Product surface:** read the README, package manifests (`exports`, `bin`, dependencies), public types, CLI `--help` output, HTTP/GraphQL/AsyncAPI schemas, configuration files, examples, and tests.
- **Brand assets:** find existing logos, SVGs, favicons, screenshots, CSS theme tokens, font choices, and whether the product already has a marketing site.
- **Placement and hosting:** check whether docs belong in a subfolder of this repo (such as `apps/docs` or `docs/`), inside an existing React/Next/Astro app, or in a standalone folder, and whether hosting requires static output (GitHub Pages, static CDN) or supports a server runtime.

If the repository contains no inspectable source code, schemas, CLI binary, or product docs, stop and ask the user for the product source or specification instead of inventing documentation. Otherwise, ask the user once only for decisions the repo cannot answer: standalone site vs existing app integration, target framework if non-default, static vs server deployment when ambiguous, and any paid/API-key features (Ask AI chat, hosted search) or multi-language translations. If the user already specified them or asked for defaults, state your choices in three lines and proceed.

**Done when:** you have a concrete inventory of the product's public surfaces, brand assets, deployment mode, and every repository fact you need without guessing.

## Step 2: Scaffold or attach Fumadocs and select capabilities

Read [references/capabilities.md](references/capabilities.md) to map what the repository contains to the exact Fumadocs framework, layout, doc generators, and features it earns.

1. **Scaffold, initialize, or attach:**
   - New site: run `npx create-fumadocs-app@latest <dir> --template <template> --install --yes` (default `+next+fuma-docs-mdx`; use `+next+fuma-docs-mdx+static`, `react-router-spa`, `tanstack-start-spa`, or `astro` for static hosting).
   - Existing app without Fumadocs: run `npx @fumadocs/cli@latest init` inside the app directory (add `--i18n` only when translations are requested).
   - Existing Fumadocs site: skip `create-fumadocs-app` and `init`, inspect the current content source, layouts, and global CSS, and continue directly to step 2 below.
2. **Pull live guides:** inside the docs directory, run `npx @fumadocs/cli@latest agent`, then `npx @fumadocs/cli@latest agent features` to see every CLI-managed feature supported by this framework and output mode.
3. **Enable earned features through the CLI first:** check which features `agent features` marks as already set up, then prefer `npx @fumadocs/cli@latest feature <id>` over hand-wiring boilerplate for the rest. Enable automated generators before writing pages so you never hand-write tables or API specs that Fumadocs generates from source (`type-table`, `twoslash`, OpenAPI, GraphQL, AsyncAPI, Python docgen). Keep `llms` and `og` enabled by default on public docs; add `mcp`, `feedback`, `epub`, `changelog`, or `story` when they fit the repo; ask before adding `ai` or hosted `search` because they need external credentials.
4. **Fetch current docs for non-CLI integrations:** for OpenAPI, GraphQL, AsyncAPI, Python, blog, changelog, Mermaid, Math, or link validation, fetch their current `.md` pages from `https://www.fumadocs.dev/llms.txt` before configuring them.

**Done when:** the Fumadocs app builds cleanly with every selected generator and feature wired, and no sample template placeholders remain unexamined.

## Step 3: Plan the information architecture

Run `npx @fumadocs/cli@latest agent plan`, then design the page tree around user tasks rather than source-code folders or README sections:

- **Core sequence:** `index` (one-sentence purpose, one working example, navigation cards), Quick Start (shortest path from install to working result with defaults only), task-focused Guides (one page per user goal, common path only), and Reference (every flag, option, type, command, and endpoint, generated by tools wherever possible).
- **Navigation shape:** keep one flat tree with `meta.json` section dividers (`"---Section---"`) by default. Use `"root": true` tabs only for distinct sub-products with different readers, `"root": "version"` for supported older versions, and `[language]` dynamic folders with `<show>` when identical tasks span multiple SDKs or frameworks.
- **Folder index hygiene:** in sub-folder `meta.json`, set `title` and omit `index` from `pages` so clicking the folder opens its index page instead of duplicating it as a child item. Include every page in `pages` (or add `"..."`) so nothing hides from the sidebar.
- Delete starter template sample pages before creating real pages.

**Done when:** every planned page exists with `title` and `description` frontmatter, every `meta.json` maps cleanly with zero hidden or missing entries, and every major public capability of the repository has an unambiguous home.

## Step 4: Author the documentation

Run `npx @fumadocs/cli@latest agent write` and read [references/technical-writing.md](references/technical-writing.md) before drafting pages.

Apply every rule in [references/technical-writing.md](references/technical-writing.md) as you write:

- **Single-mode prose:** pick one Diátaxis mode per page or section (Tutorial/Quick Start, How-to, Reference, or Explanation). Keep modes separated by headings.
- **Source-verified facts only:** take every command, flag, type, default, endpoint, and response from the real repository. Omit unverified claims and report any remaining gaps to the user at the end.
- **Complete, runnable examples:** show real imports, real inputs, and the actual output or response right after commands and requests. Use `ts twoslash` when Twoslash is enabled so the build type-checks samples.
- **Right Fumadocs syntax:** start pages with text or `##` (never `# Title`), use `npm` code fences for package installs, group equivalent variants with `tab="..."`, register any extra UI components (`<Steps>`, `<Files>`, `<Accordions>`, `<TypeTable>`) in `components/mdx.tsx` or install them with `npx @fumadocs/cli@latest add`, and generate file trees with `npx @fumadocs/cli@latest tree`.
- **Unhappy paths:** document real error messages, failure causes, limits, and explicit non-goals where readers hit friction.

**Done when:** every planned page is complete, passes the self-check in [references/technical-writing.md](references/technical-writing.md), and contains zero placeholder copy, hand-copied type tables that a generator should own, or speculative APIs.

## Step 5: Apply complete brand identity and theming

Run `npx @fumadocs/cli@latest agent design` and read [references/theming-and-brand.md](references/theming-and-brand.md) before styling the site.

Complete every surface of the brand setup:

1. **Identity and metadata:** replace every template default (`appName`, `gitConfig`, `metadataBase`, site description, navbar links, and `githubUrl` edit links, removing `githubUrl` if the docs do not live in that git remote).
2. **Dual-mode logo and favicon:** use the repository's real logo (or craft a crisp minimal geometric SVG mark if none exists). Make it legible in both light and dark themes (using `currentColor` or explicit light/dark variants) and install a matching square favicon at the framework's exact favicon path.
3. **Dual-mode palette:** engineer matching light (`@theme`) and dark (`.dark`) `--color-fd-*` tokens in OKLCH derived from the brand color. Tune lightness and chroma separately for light and dark modes, tint neutrals lightly if it fits the brand, harmonize status tokens if needed, and verify WCAG AA contrast (>= 4.5:1 for text, active links, and buttons; >= 3:1 for UI chrome) across both modes.
4. **Layout, typography, code blocks, and OG images:** pick the layout (`docs`, `notebook`, `spacious`, `flux`, `glass`) and art style (`feature home --template`, or redirect `/` to `/docs` when a marketing site already exists). Keep one font system with zero conflicting font loaders. Match Shiki light and dark code themes to the site's polarity. Pass the brand logo and accent tint into Open Graph image generation.

**Done when:** the logo, favicon, light palette, dark palette, typography, Shiki code theme, layout, home page, and OG metadata all match the product with zero contrast failures and zero template leftovers.

## Step 6: Build, audit, and visually verify

Run the full verification loop and fix every issue it surfaces:

1. **Production build and typecheck:** run the project's build command (and lint/typecheck if configured). Fix every MDX, Twoslash, TypeScript, and broken-link error.
2. **Fumadocs automated audit:** run `npx @fumadocs/cli@latest agent` inside the docs folder and resolve every printed hint until the audit reports zero actionable warnings.
3. **Link and endpoint checks:** verify `/docs`, representative subpages, search (`/api/search` or static index), `/llms.txt`, `/llms-full.txt`, per-page `.md` routes, and any OpenAPI/GraphQL/OG endpoints return valid responses.
4. **Visual check in both themes:** start the built app and inspect the home page, a guide page, a reference page, a code block, a callout, and the search modal in **both light mode and dark mode** (desktop and mobile widths). Confirm the logo is crisp in both modes, active sidebar items and primary buttons read cleanly, no horizontal overflow occurs, and no hydration or console errors appear. If no browser is available in the environment, run programmatic contrast checks on the declared token pairs and report the visual check as unverified.

**Done when:** the production build succeeds, `npx @fumadocs/cli@latest agent` prints zero unresolved hints, every enabled route responds cleanly, and light/dark appearance and contrast are verified.

## Failure modes

| Failure mode | Protection |
| --- | --- |
| `fumadocs.dev` or `@fumadocs/cli` is unreachable | Fall back to installed `node_modules/fumadocs-*/` types, CSS stylesheets, and local `--help`; if neither network nor local packages exist, stop and report the blocker instead of guessing APIs from memory. |
| Target directory is non-empty before scaffolding, or `init --yes` overwrites app files | Check that the target folder is empty before running `create-fumadocs-app`; inside an existing app, run `npx @fumadocs/cli@latest init` without `--yes` and review `git diff` so existing layouts, CSS, and framework configs are merged rather than clobbered. |
| Server-only features (`ai`, `mcp`, dynamic server routes) enabled on static or SPA output | Refuse server-only features when hosting is static/SPA or adapter-less Astro unless the user explicitly switches to a server runtime; keep static search and prerendered `llms.txt`. |
| Failing contrast, broken dark-mode logo, or unresolved `agent` hints | Refuse to mark the site done while any light/dark token pair fails WCAG AA (>= 4.5:1 text/buttons, >= 3:1 UI/focus) or `npx @fumadocs/cli@latest agent` reports unresolved template, link, or `meta.json` hints. |
| Preview server or scratch artifacts left behind after verification | Stop every dev or production server started in Step 6 and confirm `git status` contains no temporary scripts or scratch files before finishing. |

## References

- [references/capabilities.md](references/capabilities.md): repository-to-Fumadocs decision matrix, frameworks, layouts, content/API generators, search, AI/MCP endpoints, and live doc discovery URLs.
- [references/technical-writing.md](references/technical-writing.md): Diátaxis mode rules, Google developer style, ISO 24495-1 plain language, STE limits, Global English disambiguation, final-state rule, and Fumadocs MDX checks.
- [references/theming-and-brand.md](references/theming-and-brand.md): brand extraction, dual-mode SVG logos and favicons, OKLCH light and dark `--color-fd-*` palette engineering, contrast targets, Shiki matching, and visual verification.
