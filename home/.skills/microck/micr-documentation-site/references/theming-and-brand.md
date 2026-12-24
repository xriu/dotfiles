# Brand identity and dual-mode theming for Fumadocs

Make the documentation site feel native to the product in both light and dark modes. Style through Fumadocs's Tailwind v4 `--color-fd-*` tokens, clean dual-mode SVG marks, matched typography, and coordinated Shiki code themes rather than brittle component CSS overrides.

## 1. Extract the product's brand first

Search the target repository before inventing colors or graphics:

- **Logo and icons:** inspect `assets/`, `public/`, `brand/`, `docs/`, `icons/`, `README.md` header images, app navbars, and favicons.
- **Colors:** check CSS custom properties (`--primary`, `--accent`, `--brand`), Tailwind `@theme` / `tailwind.config.*`, `manifest.json` `theme_color`, app themes, and logo SVG fills.
- **Typography and mood:** check existing font imports (`next/font`, `@fontsource`, Google Fonts, `@font-face`), default light vs dark preference, and visual register (minimal technical, editorial, playful, industrial).

If the repository has no existing brand assets:
- Craft a clean, original geometric SVG mark (20x20 or 24x24 `viewBox`, simple balanced shapes that stay crisp at 16px favicon size). Never reuse a generic stock book/sparkle icon.
- Pick one intentional brand accent hue suited to the product domain and keep neutral surfaces clean and restrained.

## 2. Wire logo, wordmark, and favicon for both light and dark modes

### Navbar logo (`lib/layout.shared.tsx`)

Render the brand in `nav.title` as a compact inline flex container (logo mark at 20px to 24px height, optically aligned with the product name, or logo alone when it is a wordmark):

- **Single-color mark:** use `fill="currentColor"` (or `stroke="currentColor"`) so it automatically flips between dark ink in light mode and light ink in dark mode.
- **Multi-color or fixed-ink mark:** provide both light and dark variants using Tailwind `dark:hidden` and `hidden dark:block` (or CSS custom properties inside the SVG) so dark shapes never vanish on dark headers and light shapes never wash out on white headers.
- **Accessibility:** set `aria-hidden="true"` on the SVG when visible text sits beside it; provide an accessible name when the logo stands alone.

### Favicon

Place a square mark at the framework's exact favicon location (printed by `npx @fumadocs/cli@latest agent`, such as `app/icon.svg` for Next.js or `public/favicon.svg` for Astro). For a monochrome SVG favicon, include a `prefers-color-scheme: dark` `<style>` rule inside the SVG so browser tabs stay visible in both light and dark browser chrome:

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
  <style>
    .mark { fill: #111111; }
    @media (prefers-color-scheme: dark) { .mark { fill: #f5f5f5; } }
  </style>
  <!-- geometric mark paths using class="mark" -->
</svg>
```

## 3. Engineer a cohesive light and dark mode palette

Check `node_modules/fumadocs-ui/css/lib/default-colors.css` (and `https://www.fumadocs.dev/docs/ui/theme.md`) for the exact token list of the installed version. Import a clean base (`fumadocs-ui/css/neutral.css` or `shadcn.css` if the project uses Shadcn UI) plus `fumadocs-ui/css/preset.css`, then override the semantic tokens in `@theme` (light) and `.dark` (dark) after all imports.

Use **OKLCH** (`oklch(L C H)`) so lightness, chroma, and hue stay predictable and contrast fixes only require adjusting `L`:

### Token roles to set in both light and dark modes

| Token | Role | Light mode guidance | Dark mode guidance |
| --- | --- | --- | --- |
| `--color-fd-background` | Page canvas | Near-white (`L 0.98-0.995`, neutral or subtle brand tint `C <= 0.008`). | Deep surface (`L 0.14-0.17`, `C <= 0.012`); avoid harsh pure black unless the brand uses OLED black. |
| `--color-fd-foreground` | Main body ink | Deep ink (`L 0.16-0.22`, high contrast >= 10:1 on background). | Soft off-white (`L 0.92-0.96`, crisp without harsh glare). |
| `--color-fd-card` / `--color-fd-popover` | Elevated panels, cards, search modal | Slightly distinct from background (`L 0.96-0.99`). | Stepped slightly lighter than background (`L 0.18-0.22`) so elevation reads clearly. |
| `--color-fd-muted` / `--color-fd-secondary` | Sidebar pills, code headers, subtle fills | Soft step (`L 0.94-0.96`, `C <= 0.012`). | Subtle lifted step (`L 0.21-0.25`, `C <= 0.015`). |
| `--color-fd-muted-foreground` | Descriptions, metadata, inactive nav | Mid-dark (`L 0.42-0.48`, must pass >= 4.5:1 on background and muted). | Mid-light (`L 0.68-0.75`, must pass >= 4.5:1 on background and muted). |
| `--color-fd-border` | Hairlines, dividers, card frames | Subtle crisp edge (`L 0.87-0.91` or low-alpha ink). | Low-glare edge (`L 0.25-0.30` or `oklch(1 0 0 / 0.10-0.14)`). |
| `--color-fd-primary` | Active sidebar link, primary buttons, code highlights | Brand hue darkened enough to read as text on light background (`L 0.42-0.52`, >= 4.5:1 on `--color-fd-background`). | Brand hue lightened and slightly desaturated for dark surfaces (`L 0.72-0.84`, >= 4.5:1 on `--color-fd-background`). |
| `--color-fd-primary-foreground` | Text inside filled primary buttons | Near-white (`L 0.98`) when `primary` is dark, or dark ink if `primary` is bright yellow/lime (>= 4.5:1 on `primary`). | Dark ink (`L 0.15-0.20`) on lightened dark-mode `primary` (>= 4.5:1 on `primary`). |
| `--color-fd-accent` / `--color-fd-accent-foreground` | Hover states and active selections | Soft brand-tinted wash (`L 0.92-0.95`, small chroma) + dark foreground. | Subtle tinted dark surface (`L 0.23-0.28`) + bright foreground. |
| `--color-fd-ring` | Keyboard focus ring | Brand hue with >= 3:1 contrast against adjacent surfaces. | Brightened brand hue with >= 3:1 contrast on dark surfaces. |

Also check:
- **Sidebar dark overrides:** Fumadocs `neutral.css` styles `.dark #nd-sidebar`; override `.dark #nd-sidebar` tokens too if you customize dark muted/secondary surfaces so the sidebar never clashes with the canvas.
- **Status tokens (`@theme static`):** `--color-fd-info`, `--color-fd-warning`, `--color-fd-error`, `--color-fd-success`, and `--color-fd-idea` exist for callouts and diffs. Keep them readable in both modes and visually distinct from `--color-fd-primary` (at least 15 degrees of OKLCH hue apart when possible).
- **Never invert light tokens blindly** or reuse one hex value for both light and dark `--color-fd-primary`. A saturated brand color that works on white usually fails contrast or causes visual halation on dark gray.
- **Gamut safety:** keep `oklch()` values inside sRGB unless you declare an sRGB value first and upgrade inside `@media (color-gamut: p3)`.

### Contrast bar (mandatory before shipping)

Verify every rendered pair in both light and dark modes (compute exact WCAG contrast ratios via a short script or browser inspection):
- Body text (`foreground` on `background` and `card`): >= 7:1 preferred, >= 4.5:1 required.
- Secondary text (`muted-foreground` on `background`, `card`, and `muted`): >= 4.5:1.
- Active navigation and links (`primary` on `background`, `card`, and `muted`): >= 4.5:1.
- Primary button labels (`primary-foreground` on `primary`): >= 4.5:1.
- Focus rings (`ring` on `background`): >= 3:1.

## 4. Typography, code highlighting, and default theme

- **Single font source:** choose fonts that match the product (or install a Fumadocs art style via `npx @fumadocs/cli@latest feature home --yes --template <minimal|y2k|plotter>`, which writes `theme.css`). Remove duplicate `next/font` or Google Fonts links from the root layout when `theme.css` loads typefaces.
- **Default appearance:** configure `<RootProvider theme={{ defaultTheme: 'system' | 'light' | 'dark', enableSystem: true }}>` to match the product's native default look, and keep `suppressHydrationWarning` on `<html>`.
- **Shiki code block themes:** configure matched light and dark Shiki themes in MDX config (for example `github-light` / `github-dark`, `vitesse-light` / `vitesse-dark`, or `catppuccin-latte` / `catppuccin-mocha`) that share the warmth and contrast of your palette.
- **Layout width and spacing:** adjust `--fd-layout-width` only when wide API tables or playgrounds need breathing room (default works well for prose).

## 5. Site metadata, home page, and Open Graph branding

- **`lib/shared.ts`:** set `appName` and `gitConfig` to the real product and repository.
- **`metadataBase`:** set `metadataBase` in the root layout (reading an env var with a sensible fallback) so OG URLs resolve properly outside Vercel.
- **Edit-on-GitHub links:** keep `githubUrl` pointing to the real docs directory in the repo; delete `githubUrl` if the docs live outside that git remote.
- **Home page:** if the product has no marketing site, install `feature home` and fill every field of `content` in `components/home-page.tsx` with real copy, links, and a working code snippet. If the product already has a standalone website, either redirect `/` to `/docs` and link the website in the navbar, or build a concise docs landing hub.
- **Open Graph images:** pass a translucent tint of the brand accent as `primaryColor` and the product logo as `icon` in the OG route (`fumadocs-ui/og` or Takumi).

## 6. Dual-mode visual verification checklist

Inspect the running production build in both light mode and dark mode (desktop and mobile widths):

1. Header logo and wordmark are sharp, properly sized, and never blend into the header background.
2. Favicon renders clearly on both light and dark browser tabs.
3. Active sidebar item, inline links, TOC highlight, and primary buttons are clearly legible in both themes.
4. Code blocks, tabs, callouts, cards, and the `Cmd+K` search modal show clear surface separation and readable text in both themes.
5. Theme toggle switches smoothly with no hydration warnings or unstyled flash.
6. Home page (or redirect) and OG image route render real product branding with zero template placeholders.
