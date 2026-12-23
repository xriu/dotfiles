---
name: kid-explain
description: Turn a change, PR, or concept into a kid-friendly before/after HTML chart with simple daily-life stories and emoji. Use when the user asks to explain something for a kid, asks for a more visual chart, or says the current explanation is hard to understand.
disable-model-invocation: true
---

# Kid explain

Explain the current topic as one self-contained HTML page of short stories a child can follow. Each story shows the old behaviour in a grey dashed box and the new behaviour in a solid box. Open the page with `open` and keep the chat reply to a numbered list.

## Steps

1. **List the changes to explain.** Read the diff, PR, or files in the topic. Write one line per change: what it did before, what it does now, and why.
   Done when every change in the topic has a before, an after, and a why.

2. **Give each change one daily-life story.** Pick a familiar scene for each: a door and a guard, a clock and a queue, a diary and dates, a coupon and a month. Use the scene as the card title. Keep the story to one or two short sentences with plain words. Use emoji as the pictogram. Do not put code names, file paths, or error codes in the story; say "stop" or "try again" instead.
   Done when each card names one scene, shows one before and one after, and needs no code knowledge to read.

3. **Build one HTML file.** Copy the skeleton at the end of this skill. One card per change, 2 to 4 cards per page. For more changes, split into more pages. Use a warm background, rounded cards, numbered titles, a grey dashed `before` box, a solid `after` box, and a "Why" strip at the bottom of each card. Put a legend at the top that shows the dashed before box and the solid after box. Keep the file free of external scripts and links so it works offline. Make it mobile-first: one column on small screens, two columns from 720px.
   Done when the page opens with no network access and each card reads left to right on a phone.

4. **Match the requested language.** Write the page text in the language the user asked for. Keep the chat reply in English.
   Done when every visible string in the page is in the requested language.

5. **Open and report.** Write the file to a temp path such as `/tmp/show-me-<topic>-kid.html` and run `open <path>`. Reply with the page path and a numbered list of the card titles, one line each.
   Done when the page is open and the reply lists every card title.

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
  .sub { text-align: center; color: #7a6a58; font-size: 15px; margin: 0 0 24px; }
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
</style>
</head>
<body>
  <h1>TOPIC 🛠️</h1>
  <p class="sub">Short stories. The solid box is the new rule.</p>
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
          <span class="big">EMOJI</span>
          <span class="story">BEFORE STORY</span>
        </div>
        <div class="box after">
          <span class="tag">After (changed)</span>
          <span class="big">EMOJI</span>
          <span class="story">AFTER STORY</span>
        </div>
      </div>
      <div class="why">Why: WHY IT MATTERS</div>
    </div>
  </div>
</body>
</html>
```
