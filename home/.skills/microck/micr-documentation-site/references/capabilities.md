# Fumadocs capability map and live discovery

Use this reference in Step 2 to choose the right Fumadocs architecture and integrations for a repository without over-installing or hardcoding version-specific boilerplate.

## Live discovery endpoints

Before configuring any framework, layout, or integration, fetch its current documentation from Fumadocs's live Markdown endpoints or CLI:

| Need | Live source |
| --- | --- |
| Full current capability index | `https://www.fumadocs.dev/llms.txt` |
| Framework-specific index | `https://www.fumadocs.dev/docs/<framework>/llms.txt` (`next`, `react-router`, `tanstack-start`, `waku`, `astro`) |
| Single doc page as clean Markdown | `https://www.fumadocs.dev/docs/<path>.md` |
| Whole section bundle | `https://www.fumadocs.dev/docs/<section>/llms-full.txt` (`ui`, `headless`, `mdx`, `cli`) |
| Live MCP docs server | `https://www.fumadocs.dev/api/mcp` |
| Context-aware guides and project linter | `npx @fumadocs/cli@latest agent [plan|write|design|features]` |
| CLI feature options | `npx @fumadocs/cli@latest feature -h` |
| App scaffolder options | `npx create-fumadocs-app@latest --help` |

When a docs site is already installed, also inspect `node_modules/fumadocs-ui/css/` and the installed package `exports` / `.d.ts` files so every import matches the exact installed version.

## Framework and hosting selection

Pick the framework and output mode that match the repository and target host:

| Situation | Template (`create-fumadocs-app --template`) | Notes |
| --- | --- | --- |
| Default standalone docs with server capabilities (Vercel, Node, Docker) | `+next+fuma-docs-mdx` | Supports all features: server search, AI chat, MCP, dynamic OG, `Accept: text/markdown`. |
| Static hosting (GitHub Pages, Cloudflare Pages static, S3, Netlify static) | `+next+fuma-docs-mdx+static`, `react-router-spa`, `tanstack-start-spa`, or `astro` | Uses static search index and prerendered `llms.txt` / Markdown files; server-only features (`ai`, `mcp`) are unavailable without an adapter. |
| Existing Next.js, React Router, TanStack Start, Waku, or Astro app | Run `npx @fumadocs/cli@latest init` inside the app | Mounts docs in an isolated route group beside existing app routes. |
| Repository already standardized on React Router, TanStack Start, Waku, or Astro | `react-router`, `tanstack-start`, `waku`, or `astro` | Match the repo's stack so contributors stay in one toolchain. |

## Repository artifact to Fumadocs capability matrix

Inspect the repository and enable every capability whose trigger holds. Never hand-write reference pages that a Fumadocs generator builds from source.

| What the repository has | Fumadocs capability | Setup path |
| --- | --- | --- |
| Exported TypeScript types, options, or React props | Auto Type Table (`fumadocs-typescript`, `<auto-type-table>`) | `npx @fumadocs/cli@latest feature type-table` |
| TypeScript code examples | Twoslash type-checked snippets with hover types (`fumadocs-twoslash`) | `npx @fumadocs/cli@latest feature twoslash` |
| OpenAPI / Swagger spec (`openapi.yaml` / `.json`) | Interactive API reference and playground (`fumadocs-openapi`) | Fetch `/docs/<framework>/integrations/openapi.md` |
| GraphQL schema (`.graphql` / introspection) | Schema and operation reference (`@fumadocs/graphql`) | Fetch `/docs/<framework>/integrations/graphql.md` |
| AsyncAPI schema (events, queues, WebSockets) | Channel and message reference (`@fumadocs/asyncapi`) | Fetch `/docs/<framework>/integrations/asyncapi.md` |
| Python package with docstrings and type annotations | Python API reference (`fumadocs-python`) | Fetch `/docs/<framework>/integrations/content/python.md` |
| Reusable React UI component library | Interactive component stories with controls (`@fumadocs/story`) | Fetch `/docs/<framework>/integrations/story.md` |
| GitHub releases or structured release notes | Changelog section (`@fumadocs/changelog`) | Fetch `/docs/<framework>/integrations/changelog.md` |
| Technical blog or engineering updates | Blog with authors and tags | Fetch `/docs/<framework>/integrations/blog.md` |
| Existing Markdown vault, Notion DB, Linear docs, or Sanity CMS | External/local content source adapter | Fetch `/docs/<framework>/integrations/content.md` |
| Architecture flows, state machines, or sequences | Mermaid diagrams | Fetch `/docs/<framework>/markdown/mermaid.md` |
| Mathematical formulas or algorithms | KaTeX math rendering | Fetch `/docs/<framework>/markdown/math.md` |
| Large site with many cross-page links | Automated link validator (`next-validate-link` / build check) | Fetch `/docs/<framework>/markdown/validate-links.md` |
| Shared snippets repeated across pages | `<include>` directive (`remark-include`) | Fetch `/docs/mdx/include.md` |
| Directory trees in guides | `<Files>`, `<Folder>`, `<File>` generated via `npx @fumadocs/cli@latest tree` | `npx @fumadocs/cli@latest add files` |

## Search, AI, and distribution features

| Feature | CLI command | When to enable |
| --- | --- | --- |
| Built-in search | Included out of the box (Orama / ZBSearch, static or server) | Always keep enabled; no account needed. |
| Hosted search (Algolia, Meilisearch, Typesense, Orama Cloud, Mixedbread) | `npx @fumadocs/cli@latest feature search --provider <p>` | Only when the user requests it and provides credentials. |
| LLM-ready Markdown (`/llms.txt`, `/llms-full.txt`, per-page `.md`, copy button) | `npx @fumadocs/cli@latest feature llms` | Enable by default on developer and public docs sites. |
| Open Graph social images (Takumi or `next/og`) | `npx @fumadocs/cli@latest feature og` | Enable by default so shared doc links carry branded previews. |
| Docs MCP server (`/api/mcp`) | `npx @fumadocs/cli@latest feature mcp` | Enable on server-rendered docs when AI agents should search and read the docs directly. |
| Ask AI chat panel | `npx @fumadocs/cli@latest feature ai --provider <p>` | Ask the user first because it requires an LLM provider API key and server runtime. |
| WebMCP browser tools | `npx @fumadocs/cli@latest feature webmcp` | Experimental; enable only when asked. |
| Page feedback widget | `npx @fumadocs/cli@latest feature feedback` | Enable when the user wants reader feedback wired to GitHub or an endpoint. |
| EPUB / PDF / RSS export | `feature epub` or guides in `/docs/<framework>/guides/` | Enable for offline handbooks, releases, or blogs when requested. |
| Linter setup | `npx @fumadocs/cli@latest feature lint --linter <oxlint|biome|eslint>` | Match the repository's existing linter. |

## Layout and navigation selection

| Layout (`fumadocs-ui/layouts/<name>`) | Best fit | Caveat |
| --- | --- | --- |
| `docs` | Most documentation sites: left sidebar, page body, right TOC. | Default; zero extra CSS imports. |
| `notebook` | Large multi-section docs needing a compact page and top navigation bar. | Good pair with `"root": true` section tabs. |
| `spacious` | Modern inset-panel feel with top-right page actions and docked AI chat panel slot. | Client component; import `fumadocs-ui/css/generated/spacious.css` in global CSS. |
| `flux` | Small, focused libraries or CLIs wanting minimal floating navigation. | Avoid on deeply nested hierarchies. |
| `glass` | Strong visual brands wanting floating translucent panels. | Check text contrast over translucent surfaces in both light and dark modes. |

For custom layout surgery without forking the package, vendor the layout source with `npx @fumadocs/cli@latest customize` or individual components with `npx @fumadocs/cli@latest add <component>`.

## UI components worth registering in `components/mdx.tsx`

Install or import only the components your pages actually use:

- **Default MDX components:** headings, links (wrapped with `createRelativeLink`), code blocks, tables, `<Callout>`, `<Cards>` / `<Card>`.
- **Interactive components (import from `fumadocs-ui/components/<name>`):** `Tabs` / `Tab`, `Steps` / `Step`, `Files` / `Folder` / `File`, `Accordions` / `Accordion`, `TypeTable`, `AutoTypeTable`, `InlineTOC`, `ImageZoom`, `Banner`, `GitHubInfo`, `GraphView`, `DynamicCodeBlock`.
- **Markdown ergonomics:** `npm` code blocks (automatic npm/pnpm/yarn/bun tabs), adjacent code blocks with `tab="..."`, Shiki markers (`// [!code highlight]`, `// [!code ++]`, `// [!code --]`, `// [!code focus]`, `// [!code word:token]`), and `remark-ts2js` when documenting libraries for both TypeScript and JavaScript readers.
