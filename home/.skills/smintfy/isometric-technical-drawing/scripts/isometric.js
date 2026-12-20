/**
 * Geometry for isometric line drawings, as SVG path data. No dependencies.
 *
 * World axes: x runs to the lower right on screen, y to the lower left, z straight up. The viewer
 * looks down from the corner with the largest x and y, so the faces it sees on a box are the top,
 * the "left" face (the one at the box's largest y, facing +y) and the "right" face (at the largest
 * x, facing +x).
 */

const COS30 = Math.cos(Math.PI / 6);

/**
 * @typedef {readonly [x: number, y: number]} Point A point on screen, in viewBox units.
 * @typedef {readonly [x: number, y: number]} Ground A point on the ground plane, before projection.
 * @typedef {readonly [x: number, y: number, z: number]} World A point in world units.
 * @typedef {{ x: number, y: number, z: number, w: number, d: number, h: number, r?: number }} Box
 *   A box standing at height z: w along x, d along y, h tall, its corners rounded by r.
 * @typedef {{ left: string, right: string, edges: string, top: string }} Faces
 *   The faces a viewer sees, in the order they paint. `edges` is stroke only; `top` is filled and
 *   stroked.
 */

/** The 8 corners of a box. */
const cornersOf = ({ x, y, z, w, d, h }) =>
  [0, w].flatMap((dx) => [0, d].flatMap((dy) => [0, h].map((dz) => [x + dx, y + dy, z + dz])));

/**
 * The outline of a rounded rectangle on the ground plane. It starts at the point furthest left on
 * screen and runs through the front corner, so `points[0..split]` is the half that faces the viewer
 * and `points[mid]` is the front corner itself.
 *
 * @returns {{ points: Ground[], mid: number, split: number }}
 */
export function rrect(x, y, w, d, r = 0, n = 6) {
  const arcs = [
    [x + r, y + d - r, 135, 90],
    [x + w - r, y + d - r, 90, 0],
    [x + w - r, y + r, 0, -45],
    [x + w - r, y + r, -45, -90],
    [x + r, y + r, -90, -180],
    [x + r, y + d - r, -180, -225],
  ];
  const points = [];
  let mid = 0;
  let split = 0;
  arcs.forEach(([cx, cy, from, to], arc) => {
    let steps = r ? Math.max(2, Math.round((n * Math.abs(to - from)) / 90)) : 1;
    // The front corner needs a point of its own, where the left and right faces meet.
    if (arc === 1 && steps % 2) steps += 1;
    // The third and fourth arcs share a centre, so the fourth skips the point they share.
    for (let step = arc === 3 ? 1 : 0; step <= steps; step++) {
      const angle = ((from + ((to - from) * step) / steps) * Math.PI) / 180;
      points.push([cx + r * Math.cos(angle), cy + r * Math.sin(angle)]);
      if (arc === 1 && step === steps / 2) mid = points.length - 1;
    }
    if (arc === 2) split = points.length - 1;
  });
  return { points, mid, split };
}

/**
 * The scale and origin that fit `boxes` into a drawing `width` px wide with `pad` px around it, so
 * strokes stay at their true width with no scaled group. Pass every box at every place it can
 * reach, so moving parts stay inside the frame.
 *
 * @param {Box[]} boxes
 * @returns {{ scale: number, origin: Point, width: number, height: number }}
 */
export function fit(boxes, { width, pad = 0 }) {
  const unit = createIso();
  const points = boxes.flatMap((box) => cornersOf(box).map(([x, y, z]) => unit.iso(x, y, z)));
  const xs = points.map(([px]) => px);
  const ys = points.map(([, py]) => py);
  const [minX, maxX, minY, maxY] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const scale = (width - 2 * pad) / (maxX - minX);
  return {
    scale,
    origin: [pad - minX * scale, pad - minY * scale],
    width,
    height: Math.ceil((maxY - minY) * scale + 2 * pad),
  };
}

/**
 * Orders items so each paints after everything behind it. An item is behind another when the two
 * are apart along some axis and it sits on the low side, away from the viewer. Items whose boxes
 * overlap fall back to the sum of their centres.
 *
 * @template T
 * @param {T[]} items
 * @param {(item: T) => Box} [boxOf]
 * @returns {T[]}
 */
export function depthSort(items, boxOf = (item) => item) {
  const boxes = items.map(boxOf);
  const behind = (a, b) => a.x + a.w <= b.x || a.y + a.d <= b.y || a.z + a.h <= b.z;
  const centre = ({ x, y, z, w, d, h }) => x + w / 2 + y + d / 2 + z + h / 2;
  const pending = items.map((_, i) => i);
  const order = [];
  while (pending.length) {
    const free = pending.filter((i) =>
      pending.every((j) => j === i || !(behind(boxes[j], boxes[i]) && !behind(boxes[i], boxes[j]))),
    );
    const pool = free.length ? free : pending;
    const next = pool.reduce((a, b) => (centre(boxes[b]) < centre(boxes[a]) ? b : a));
    order.push(items[next]);
    pending.splice(pending.indexOf(next), 1);
  }
  return order;
}

/**
 * A projection with its scale and origin baked in. Every helper returns SVG path data in the same
 * screen units, rounded to `precision` decimals.
 *
 * @param {{ scale?: number, origin?: Point, precision?: number }} [options]
 */
export function createIso({ scale = 1, origin = [0, 0], precision = 2 } = {}) {
  const [ox, oy] = origin;
  const factor = 10 ** precision;
  const round = (value) => Math.round(value * factor) / factor;

  /** @returns {Point} */
  const iso = (x, y, z = 0) => [ox + (x - y) * COS30 * scale, oy + ((x + y) / 2 - z) * scale];

  /** @param {readonly Point[]} points */
  const pathOf = (points, close = true) =>
    'M' + points.map(([px, py]) => `${round(px)} ${round(py)}`).join('L') + (close ? 'Z' : '');

  /** A line between two screen points. */
  const seg = (a, b) => `M${round(a[0])} ${round(a[1])}L${round(b[0])} ${round(b[1])}`;

  /** A polygon through world points. Give a face on a side its fixed x or y in every corner. */
  const face = (/** @type {readonly World[]} */ corners) =>
    pathOf(corners.map(([x, y, z]) => iso(x, y, z)));

  /** A flat rectangle at height z. */
  const quad = (x, y, w, d, z) =>
    face([
      [x, y, z],
      [x + w, y, z],
      [x + w, y + d, z],
      [x, y + d, z],
    ]);

  /** The outline of a rounded rectangle at height z. */
  const outline = (x, y, w, d, r, z) =>
    pathOf(rrect(x, y, w, d, r).points.map(([px, py]) => iso(px, py, z)));

  /**
   * A solid box, rounded or not. `frontEdge: false` leaves out the upright line at the front
   * corner, for shapes with no corner there.
   *
   * @param {Box} box
   * @returns {Faces}
   */
  function slab({ x, y, z, w, d, h, r = 0 }, { frontEdge = true } = {}) {
    const { points, mid, split } = rrect(x, y, w, d, r);
    const front = points.slice(0, split + 1);
    const low = front.map(([px, py]) => iso(px, py, z));
    const high = front.map(([px, py]) => iso(px, py, z + h));
    const uprights = frontEdge ? [0, mid, split] : [0, split];
    return {
      left: pathOf([...low.slice(0, mid + 1), ...high.slice(0, mid + 1).reverse()]),
      right: pathOf([...low.slice(mid), ...high.slice(mid).reverse()]),
      edges: pathOf(low, false) + uprights.map((i) => seg(low[i], high[i])).join(''),
      top: pathOf(points.map(([px, py]) => iso(px, py, z + h))),
    };
  }

  /**
   * An upright cylinder centred on (x, y): a disk, a platter, a database, a post.
   *
   * @returns {Faces}
   */
  const cylinder = ({ x, y, z, radius, h }) =>
    slab(
      { x: x - radius, y: y - radius, z, w: 2 * radius, d: 2 * radius, h, r: radius },
      { frontEdge: false },
    );

  /**
   * A box open at the top: an enclosure, a tray, a chassis with its lid off. Paint `outer`, then
   * the inside clipped to `rim` (innerRight, innerLeft, floor, innerEdges, then the contents), then
   * `rim` as a stroke over everything.
   */
  function openBox({ x, y, z, w, d, h, wall, floor }) {
    const [ix, iy, iw, id] = [x + wall, y + wall, w - 2 * wall, d - 2 * wall];
    const [low, high] = [z + floor, z + h];
    const corner = iso(ix, iy, low);
    return {
      outer: slab({ x, y, z, w, d, h }),
      rim: outline(ix, iy, iw, id, 0, high),
      /** The far wall that faces +x. Shade it like a right face. */
      innerRight: face([
        [ix, iy, high],
        [ix, iy + id, high],
        [ix, iy + id, low],
        [ix, iy, low],
      ]),
      /** The far wall that faces +y. Shade it like a left face. */
      innerLeft: face([
        [ix, iy, high],
        [ix + iw, iy, high],
        [ix + iw, iy, low],
        [ix, iy, low],
      ]),
      floor: quad(ix, iy, iw, id, low),
      innerEdges:
        seg(corner, iso(ix, iy + id, low)) + seg(corner, iso(ix + iw, iy, low)) + seg(corner, iso(ix, iy, high)),
      /** The inside, on the ground plane, for placing contents. */
      inside: { x: ix, y: iy, z: low, w: iw, d: id, h: high - low },
    };
  }

  /** How far the silhouette of a rising box reaches past it, so its own hairlines are not clipped. */
  const bleed = 0.8;

  /**
   * A box that rises out of the surface under it. Clip it to `silhouette` and translate it down by
   * `drop` px to sink it all the way. `base` is the front edge where it meets the surface, drawn
   * outside the clip.
   *
   * @param {Box} box
   * @returns {Faces & { base: string, silhouette: string, drop: number }}
   */
  function rising(box) {
    const { x, y, z, w, d, h, r = 0 } = box;
    const { points, split } = rrect(x, y, w, d, r);
    const [left, right, near, far] = [x - bleed, x + w + bleed, y + d + bleed, y - bleed];
    const [bottom, top] = [z - bleed, z + h + bleed];
    return {
      ...slab(box),
      base: pathOf(
        points.slice(0, split + 1).map(([px, py]) => iso(px, py, z)),
        false,
      ),
      silhouette: pathOf([
        iso(left, near, top),
        iso(left, far, top),
        iso(right, far, top),
        iso(right, far, bottom),
        iso(right, near, bottom),
        iso(left, near, bottom),
      ]),
      drop: h * scale,
    };
  }

  /**
   * Any outline on the ground plane, raised from z by h: a key, a bracket, an L-shaped part. Only
   * the walls that face the viewer are drawn. `left` holds those that face along y, `right` those
   * that face along x.
   *
   * @param {readonly Ground[]} points
   * @returns {Faces}
   */
  function extrude(points, z, h) {
    const area = points.reduce((sum, [ax, ay], i) => {
      const [bx, by] = points[(i + 1) % points.length];
      return sum + ax * by - bx * ay;
    }, 0);
    const sign = Math.sign(area);
    const walls = points.map((a, i) => {
      const b = points[(i + 1) % points.length];
      const nx = (b[1] - a[1]) * sign;
      const ny = (a[0] - b[0]) * sign;
      return { a, b, nx, ny, seen: nx + ny > 1e-6 };
    });
    let left = '';
    let right = '';
    let edges = '';
    walls.forEach((wall, i) => {
      const [ax, ay] = wall.a;
      if (wall.seen) {
        const [bx, by] = wall.b;
        const side = pathOf([iso(ax, ay, z), iso(bx, by, z), iso(bx, by, z + h), iso(ax, ay, z + h)]);
        if (Math.abs(wall.nx) > Math.abs(wall.ny)) right += side;
        else left += side;
        edges += seg(iso(ax, ay, z), iso(bx, by, z));
      }
      // A corner gets an upright edge where a wall comes into view, or where two walls in view
      // meet at more than a slight bend.
      const prev = walls[(i - 1 + walls.length) % walls.length];
      const turn = Math.abs(
        Math.atan2(prev.nx * wall.ny - prev.ny * wall.nx, prev.nx * wall.nx + prev.ny * wall.ny),
      );
      if (wall.seen !== prev.seen || (wall.seen && turn > 0.5)) {
        edges += seg(iso(ax, ay, z), iso(ax, ay, z + h));
      }
    });
    return { left, right, edges, top: pathOf(points.map(([px, py]) => iso(px, py, z + h))) };
  }

  /**
   * A circle of radius r around a world point, lying in a plane: 'x' for a face that looks along
   * x (a fan on a right face), 'y' for a face that looks along y, 'z' for a flat circle.
   */
  function ring(plane, [cx, cy, cz], r, n = 32) {
    const points = Array.from({ length: n }, (_, k) => {
      const angle = (k / n) * 2 * Math.PI;
      const [u, v] = [r * Math.cos(angle), r * Math.sin(angle)];
      if (plane === 'x') return iso(cx, cy + u, cz + v);
      if (plane === 'y') return iso(cx + u, cy, cz + v);
      return iso(cx + u, cy + v, cz);
    });
    return pathOf(points);
  }

  /**
   * The SVG transform that lays a 2D group, such as text, on a plane at a world point. Its units
   * become world units. 'top' reads along +x; 'left' (the face toward +y) reads along +x, upright;
   * 'right' (the face toward +x) reads along -y, upright.
   */
  function onPlane(plane, [x, y, z]) {
    const o = iso(x, y, z);
    const [along, down] = {
      top: [iso(x + 1, y, z), iso(x, y + 1, z)],
      left: [iso(x + 1, y, z), iso(x, y, z - 1)],
      right: [iso(x, y - 1, z), iso(x, y, z - 1)],
    }[plane];
    const linear = [along[0] - o[0], along[1] - o[1], down[0] - o[0], down[1] - o[1]].map(
      (value) => Math.round(value * 1e4) / 1e4,
    );
    return `matrix(${linear.join(' ')} ${round(o[0])} ${round(o[1])})`;
  }

  /** The screen translate, in px, for moving a part by (dx, dy, dz) world units. */
  const shift = (dx = 0, dy = 0, dz = 0) => {
    const [x0, y0] = iso(0, 0, 0);
    const [x1, y1] = iso(dx, dy, dz);
    return { x: round(x1 - x0), y: round(y1 - y0) };
  };

  return { iso, pathOf, seg, face, quad, outline, slab, cylinder, openBox, rising, extrude, ring, onPlane, shift };
}
