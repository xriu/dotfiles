---
name: kid-explain
description: Turn a change, PR, or concept into a kid-friendly before/after HTML chart with simple daily-life stories, emoji, and a short real brief on the same page. Use when the user asks to explain something for a kid, asks for a more visual chart, or says the current explanation is hard to understand.
disable-model-invocation: true
---

# Kid explain

Explain the current topic as one self-contained HTML page. Each card has two layers. The kid layer is a short story in a grey dashed before box and a solid after box. The real layer is a short technical brief in the same card, inside a closed `<details>` block. Open the page with `open` and keep the chat reply to a numbered list.

## Steps

1. **List the changes to explain.** Read the diff, PR, files, or evidence in the topic. Write one line per change: what it did before, what it does now, and why.
   - Every before and every after must cite one piece of evidence: a commit, a log line, a test, or a file line. If there is no evidence, drop the card.
   - Done when every change has a before, an after, a why, and one evidence reference.

2. **Give each change one daily-life story.** Pick a familiar scene a 7-year-old knows: a door and a guard, a clock and a queue, a diary and dates, a coupon and a month. Use the scene as the card title.
   - Keep the story to one or two short sentences. Each sentence has 12 words or fewer. Use grade 2 words.
   - Use emoji as the pictogram. Every emoji span gets `role="img"` and an `aria-label` that names the scene.
   - Do not put code names, file paths, or error codes in the kid story. Say "stop" or "try again" instead.
   - The "Why" strip names the cost in one sentence.
   - Done when each card names one familiar scene, shows one before and one after, uses short grade 2 sentences, and needs no code knowledge to read.

3. **Write the real brief in the same card.** Keep the kid layer and the real layer on one page. Put the real brief inside a closed `<details>` block in each card.
   - The brief opens with one bold lead line. Then 2 to 5 short bullets: what breaks, why, effect, and fix.
   - Use short lines and bold key facts. No long paragraphs.
   - Done when each card has a real brief that names the real behavior, the evidence, and the fix, and a reader can skip it to stay in the kid layer.

4. **Build one HTML file.** Copy the skeleton at the end of this skill. One card per change, 2 to 4 cards per page. For more changes, split into more pages and add a small index line at the top ("Page 1 of N") with links to the other local files.
   - Use a warm background, rounded cards, numbered titles, a grey dashed `before` box, a solid `after` box, and a "Why" strip at the bottom of each card.
   - Put a legend at the top that shows the dashed before box and the solid after box.
   - Keep the file free of external scripts and links so it works offline. Use `<details>` for the real brief, not JavaScript.
   - Make it mobile-first: one column on small screens, two columns from 720px.
   - Set the `<html lang>` value to the page language. Use a language suffix in the file name when the language is not English.
   - Done when the page opens with no network access, the real brief is closed by default, and each card reads left to right on a phone.

5. **Match the requested language.** Write every visible string in the page in the language the user asked for. Keep the chat reply in English.
   - Set the `<html lang>` value to match the page language.
   - Done when every visible string in the page is in the requested language.

6. **Open and report.** Write the file to a temp path such as `/tmp/show-me-<topic>-kid.html` (add `-<lang>` when not English) and run `open <path>`. Reply with the page path and a numbered list of the card titles, one line each.
   - Done when the page is open and the reply lists every card title.

## Skeleton

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>TOPIC for a kid</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; padding: 28px 18px 60px; background: #fff8ef; color: #26201a;
         font-family: ui-rounded, "SF Pro Rounded", ui-sans-serif, system-ui, sans-serif; }
  h1 { text-align: center; font-size: 28px; margin: 0 0 6px; }
  .sub { text-align: center; color: #7a6a58; font-size: 15px; margin: 0 0 8px; }
  .index { text-align: center; color: #7a6a58; font-size: 13px; margin: 0 0 20px; }
  .index a { color: #2f5bd0; }
  .legend { display: flex; gap: 18px; justify-content: center; flex-wrap: wrap;
            font-size: 13px; color: #6b5b4a; margin-bottom: 18px; }
  .dot { display: inline-block; width: 14px; height: 14px; border-radius: 4px;
         vertical-align: -2px; margin-right: 6px; }
  .dot.solid { background: #e8f1ff; border: 2px solid #2f5bd0; }
  .dot.grey { background: #f1f1f1; border: 2px dashed #b9b9b9; }
  .grid { max-width: 980px; margin: 0 auto; display: grid; gap: 22px; }
  .card { background: #fff; border: 3px solid #e6dccb; border-radius: 20px;
          padding: 18px 20px 20px; box-shadow: 0 6px 0 #efe5d3; }
  .card h2 { display: flex; align-items: center; gap: 10px; font-size: 20px; margin: 0 0 14px; }
  .num { display: inline-flex; width: 34px; height: 34px; align-items: center; justify-content: center;
         border-radius: 50%; background: #26201a; color: #fff; font-size: 17px; flex: none; }
  .row { display: grid; grid-template-columns: 1fr; gap: 10px; }
  @media (min-width: 720px) { .row { grid-template-columns: 1fr 1fr; } }
  .box { border-radius: 16px; padding: 14px 16px; display: flex; flex-direction: column; gap: 8px; }
  .before { background: #f1f1f1; border: 2px dashed #b9b9b9; }
  .after  { background: #e8f1ff; border: 2px solid #2f5bd0; }
  .tag { font-size: 12px; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; }
  .before .tag { color: #777; }
  .after .tag { color: #1f3f9e; }
  .big { font-size: 30px; line-height: 1; }
  .story { font-size: 16px; line-height: 1.35; }
  .why { margin-top: 12px; font-size: 14px; color: #6b5b4a; background: #fff6e8;
         border-radius: 12px; padding: 10px 12px; }
  details.brief { margin-top: 12px; border: 2px solid #e6dccb; border-radius: 12px;
                  padding: 8px 12px; background: #fffdf9; }
  details.brief summary { cursor: pointer; font-size: 13px; font-weight: 700; color: #6b5b4a; }
  details.brief ul { margin: 8px 0 2px; padding-left: 18px; font-size: 14px; line-height: 1.45; }
  details.brief li { margin-bottom: 4px; }
</style>
</head>
<body>
  <h1>TOPIC 🛠️</h1>
  <p class="sub">Short stories. The solid box is the new rule.</p>
  <p class="index">Page 1 of 1</p>
  <div class="legend">
    <span><span class="dot grey"></span>Before</span>
    <span><span class="dot solid"></span>After (changed)</span>
  </div>
  <div class="grid">
    <div class="card">
      <h2><span class="num">1</span> SCENE TITLE</h2>
      <div class="row">
        <div class="box before">
          <span class="tag">Before</span>
          <span class="big" role="img" aria-label="BEFORE EMOJI NAME">EMOJI</span>
          <span class="story">BEFORE STORY</span>
        </div>
        <div class="box after">
          <span class="tag">After (changed)</span>
          <span class="big" role="img" aria-label="AFTER EMOJI NAME">EMOJI</span>
          <span class="story">AFTER STORY</span>
        </div>
      </div>
      <div class="why">Why: WHY IT MATTERS, IN ONE SENTENCE.</div>
      <details class="brief">
        <summary>Real brief</summary>
        <ul>
          <li><strong>Lead.</strong> ONE BOLD LEAD LINE.</li>
          <li><strong>Breaks.</strong> WHAT BREAKS, WITH THE EVIDENCE.</li>
          <li><strong>Effect.</strong> WHAT THE USER OR QUEUE SEES.</li>
          <li><strong>Fix.</strong> THE SMALLEST FIX.</li>
        </ul>
      </details>
    </div>
  </div>
</body>
</html>
```
