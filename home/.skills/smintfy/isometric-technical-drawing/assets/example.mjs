// An open storage enclosure with drive bays driven by data, and a database beside it.
// Usage: node assets/example.mjs [inUse=5] [reserved=2] > example.svg
import { createIso, depthSort, fit } from '../scripts/isometric.js';

const [inUse = 5, reserved = 2] = process.argv.slice(2).map(Number);

const enclosure = { x: 0, y: 0, z: 0, w: 150, d: 100, h: 22 };
const disks = [0, 1, 2].map((k) => ({ x: 200, y: 20, z: k * 13, radius: 18, h: 10 }));
const footprint = ({ x, y, z, radius, h }) => ({
  x: x - radius,
  y: y - radius,
  z,
  w: 2 * radius,
  d: 2 * radius,
  h,
});

// The frame comes from the geometry, plus a row above it for labels.
const labelRow = 40;
const frame = fit([enclosure, ...disks.map(footprint)], { width: 560, pad: 16 });
const width = frame.width;
const height = frame.height + labelRow;
const k = createIso({ scale: frame.scale, origin: [frame.origin[0], frame.origin[1] + labelRow] });

const box = k.openBox({ ...enclosure, wall: 4, floor: 4 });

// One bay per drive. Each state is a position and a line style, not a new colour.
const drives = depthSort(
  Array.from({ length: 8 }, (_, i) => ({
    i,
    state: i < inUse ? 'on' : i < inUse + reserved ? 'partial' : 'off',
    x: 10 + (i % 4) * 33,
    y: 10 + Math.floor(i / 4) * 44,
    z: box.inside.z,
    w: 28,
    d: 38,
    h: 14,
  })),
);
const sunk = { on: 0, partial: 0.5, off: 1 };

const solid = ({ left, right, edges, top }, extra = '') => `
  <path class="left" d="${left}"/><path class="right" d="${right}"/>
  <path class="edges" d="${edges}"/><path class="top" d="${top}"/>${extra}`;

const drive = ({ i, state, ...bay }) => {
  const p = k.rising(bay);
  const sides = sunk[state] < 1 ? solid(p) : `<path class="top" d="${p.top}"/>`;
  return `
  <g class="${state}">
    <g clip-path="url(#bay-${i})">
      <g transform="translate(0 ${p.drop * sunk[state]})">${sides}
        <path class="etch" d="${k.quad(bay.x + 4, bay.y + 4, bay.w - 8, 6, bay.z + bay.h)}"/>
      </g>
    </g>
    <path class="edges" d="${p.base}"/>
  </g>`;
};

// Detail lives on faces: vents, a panel and a light on the front, two panels on the side.
const { d: D, w: W } = enclosure;
const onFront = (x0, x1, z0, z1) =>
  k.face([
    [x0, D, z1],
    [x1, D, z1],
    [x1, D, z0],
    [x0, D, z0],
  ]);
const onSide = (y0, y1, z0, z1) =>
  k.face([
    [W, y0, z1],
    [W, y1, z1],
    [W, y1, z0],
    [W, y0, z0],
  ]);
const vents = Array.from({ length: 14 }, (_, n) => 70 + n * 5)
  .map((x) => k.seg(k.iso(x, D, 7), k.iso(x, D, 16)))
  .join('');
const etch = vents + onFront(22, 48, 8, 15) + onSide(12, 42, 7, 16) + onSide(52, 82, 7, 16);

// Connectors run along world axes, on the ground, with square turns.
const cable = k.pathOf(
  [
    [150, 50],
    [200, 50],
    [200, 38],
  ].map(([x, y]) => k.iso(x, y, 0)),
  false,
);

const label = ([x, y], side, name, value) => {
  const tx = side === 'end' ? x - 8 : x + 8;
  return `
  <line class="leader" x1="${x}" y1="${y}" x2="${x}" y2="${labelRow - 6}"/>
  <circle class="anchor" cx="${x}" cy="${y}" r="2.5"/>
  <text class="name" x="${tx}" y="14" text-anchor="${side}">${name}</text>
  <text class="value" x="${tx}" y="29" text-anchor="${side}">${value}</text>`;
};
const frontDrive = drives.find((bay) => bay.i === 4);
const driveTop = frontDrive.z + frontDrive.h * (1 - sunk[frontDrive.state]);

process.stdout.write(`<svg xmlns="http://www.w3.org/2000/svg" class="iso" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}">
<style>
  .iso {
    --iso-surface: #fff;
    --iso-ink: #171717;
    --iso-accent: var(--iso-ink);
    --iso-top: var(--iso-surface);
    --iso-left: color-mix(in oklab, var(--iso-surface), var(--iso-ink) 3%);
    --iso-right: color-mix(in oklab, var(--iso-surface), var(--iso-ink) 7%);
    --iso-edge: color-mix(in oklab, var(--iso-surface), var(--iso-ink) 32%);
    --iso-etch: color-mix(in oklab, var(--iso-surface), var(--iso-ink) 16%);
    stroke-width: 1; stroke-linecap: round; stroke-linejoin: miter;
    font: 11px system-ui, sans-serif;
  }
  .on, .partial {
    --iso-top: color-mix(in oklab, var(--iso-surface), var(--iso-accent) 8%);
    --iso-left: color-mix(in oklab, var(--iso-surface), var(--iso-accent) 16%);
    --iso-right: color-mix(in oklab, var(--iso-surface), var(--iso-accent) 26%);
    --iso-edge: var(--iso-accent);
  }
  .partial .top { stroke-dasharray: 2.5 2.5; }
  .off { --iso-edge: var(--iso-etch); }
  .top { fill: var(--iso-top); stroke: var(--iso-edge); }
  .left { fill: var(--iso-left); }
  .right { fill: var(--iso-right); }
  .edges, .rim, .cable { fill: none; stroke: var(--iso-edge); }
  .etch { fill: none; stroke: var(--iso-etch); }
  .light { fill: ${inUse ? 'var(--iso-accent)' : 'var(--iso-etch)'}; }
  .leader { stroke: var(--iso-edge); }
  .anchor { fill: var(--iso-surface); stroke: var(--iso-edge); }
  .name { fill: color-mix(in oklab, var(--iso-surface), var(--iso-ink) 55%); }
  .value { fill: var(--iso-ink); font-variant-numeric: tabular-nums; }
</style>
<defs>
  <clipPath id="cavity"><path d="${box.rim}"/></clipPath>
  ${drives.map(({ i, state, ...bay }) => `<clipPath id="bay-${i}"><path d="${k.rising(bay).silhouette}"/></clipPath>`).join('\n  ')}
</defs>
<path class="cable" d="${cable}"/>
${solid(box.outer)}
<path class="etch" d="${etch}"/>
<path class="light" d="${onFront(10, 14, 10, 14)}"/>
<g clip-path="url(#cavity)">
  <path class="right" d="${box.innerRight}"/>
  <path class="left" d="${box.innerLeft}"/>
  <path class="left" d="${box.floor}"/>
  <path class="edges" d="${box.innerEdges}"/>
  ${drives.map(drive).join('')}
</g>
<path class="rim" d="${box.rim}"/>
${disks.map((disk) => solid(k.cylinder(disk))).join('')}
<path class="etch" d="${k.ring('z', [200, 20, 36], 11)}"/>
${label(k.iso(frontDrive.x + 14, frontDrive.y + 19, driveTop), 'start', 'Drives', `${inUse} in use, ${reserved} reserved`)}
${label(k.iso(200, 20, 36), 'start', 'Database', '3 volumes')}
</svg>
`);
