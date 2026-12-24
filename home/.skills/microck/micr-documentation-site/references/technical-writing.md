# Technical writing standard for documentation pages

Apply these five passes in order to every documentation page so a tired engineer understands it on the first read.

## 1. Pick one Diátaxis mode per page or section

Each page or section answers one kind of question, and the reader can tell which from the first line. Never mix facts, persuasion, and steps in the same paragraph.

- **Tutorial / Quick Start:** guide a newcomer from zero to one working result using defaults only.
- **How-to guide:** steps to complete a goal a competent reader already has. Action only, minimal background, rare options linked to Reference.
- **Reference:** lookup facts. Describe options, flags, types, limits, defaults, and errors with no opinion and no procedural walkthrough.
- **Explanation:** the why. Architecture, design tradeoffs, constraints, and alternatives. Opinion and rationale live here and nowhere else.

Give a page one primary mode. When a page needs two modes (such as a short conceptual note before a procedure), separate them with a heading and keep each section pure.

## 2. Scope and reader-first structure

- **Write for the user, not the implementer:** leave out internal classes, queues, refactors, and storage mechanics unless observable behavior depends on them (rate limits, retry counts, file locations, conflict rules, and persistence guarantees do belong).
- **Organize by user task:** name guides after what the reader wants to accomplish ("Rotate API keys", "Stream responses"), not internal module names.
- **Stand-alone pages:** readers land from search, not page 1. State prerequisites, permissions, and limits before Step 1. Link to background concepts instead of assuming the reader saw an earlier page.
- **Pick one recommended path:** document the default approach first. Move rare alternatives to a short note at the end or to Reference.
- **Cover the unhappy path:** document real error messages, what causes them, and the exact recovery action. State what a feature does not do when users predictably expect it. Put warnings about destructive actions above the step, never below.
- **Real examples only:** use realistic domain values, real imports, and exact command outputs or API responses. Avoid `foo`, `bar`, `test123`, or lorem ipsum.

## 3. Google developer style

- Address the reader as "you" in the present tense.
- Use active voice with a named actor: "the server retries three times", not "retries are performed".
- Write instructions as commands, with the condition first: "To clear the cache, run `acme cache purge`."
- Put the common case first and exceptions after.
- Use sentence case for headings, and make each heading carry the point. Use numbered lists for sequences and bullet lists for parallel facts.
- Format code, flags, paths, and identifiers in inline code, and UI labels in **bold**. Format code names inside headings as inline code too (such as `## `beforeRequest` `).
- Use serial commas. Cut empty words ("simply", "just", "easy", "obviously", "click here") and promotional adjectives ("powerful", "seamless", "robust", "intuitive").

## 4. ISO 24495-1 plain language and STE sentence limits

- Put the answer or outcome first, then supporting detail.
- State a claim and its consequence together in the same bullet or paragraph.
- Write one instruction per sentence (under 20 words). Write one thought per sentence everywhere else (under 25 words).
- Keep paragraphs short (1 to 2 sentences, under 40 words). Move parallel items into a list or table.
- Keep articles ("remove the backup file", not "remove backup file").
- Use one name per concept across the whole site, matching the UI or API verbatim. Use one verb per action everywhere ("start", never alternating between "start", "initiate", and "launch").
- Prefer finite verbs over "-ing" phrases.

## 5. Global English disambiguation

- Place "only" and "not" right next to the word they modify.
- Break noun strings longer than three words ("the script that validates links", not "the link validation check script").
- Make every "it", "this", and "they" point to one concrete noun; repeat the noun when ambiguous, and never point "this" at an entire clause.
- Give every clause its own verb. Repeat articles in a list when the items are separate things.
- Clarify what "and" or "or" groups when a sentence can read two ways.
- Use periods instead of semicolons. Start a new sentence or use a comma instead of an em dash. Avoid slashes (`and/or`), `(s)`, idioms, and Latin abbreviations (`e.g.`, `i.e.`, `etc.`).

## 6. Final-state rule and Fumadocs MDX rules

Write how the product works now. Never describe past designs, supersession history, "previously", "we tried", "for now", "new", "recently", or "coming soon". Never tell the reader where you learned a fact ("the README says", "the schema declares"): state the fact directly.

Fumadocs MDX rules:

- Never put `# Heading` in the page body; frontmatter `title` and `description` render the page header.
- Escape literal `<` and `{` in prose with inline code (`Array<string>`, `/users/{id}`), and use `{/* comment */}` instead of HTML comments.
- Use `npm` fences for package install commands so Fumadocs renders package-manager tabs automatically.
- Show command outputs or API responses in a titled code block (`title="Output"` or `title="Response"`) immediately after the command, with no filler sentence narrating "The response returns...".
- Write the sentence before a code block to tell the reader *when* or *why* to use it. If the heading already says that, omit the sentence.
- Omit filler introductions, "In this guide you will learn...", summaries, "Step 1:" prefixes in headings, and decorative emojis.

## Pre-publish page check

Audit every page against these seven questions before building:

1. Does each section keep one pure Diátaxis mode, with a heading break where modes change?
2. Does every instruction open with its condition and stay under 20 words?
3. Are all paragraphs under 40 words, with every multi-thought sentence split?
4. Does every "only", "it", and "this" point to one obvious noun, with zero em dashes, semicolons, or filler adjectives?
5. Does every concept keep one exact name matching the codebase or UI?
6. Does every sentence describe the current final state with zero source-narration ("the spec says") or time-relative words?
7. Do all code samples run as written, cover the unhappy path, and avoid duplicating generated reference tables?
