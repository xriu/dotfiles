# Motion

Read this file when the drawing changes between states or animates.

## Keep one drawing

Mount one SVG and change its parts between states. A crossfade between two drawings of the same object hides that it is one object. When a part leaves in one state and returns in the next, keep it mounted and move it.

## Move along world axes

Move parts with `shift(dx, dy, dz)`, so they travel along the object's own axes. A rise is `shift(0, 0, dz)`. A drawer that pulls out toward the viewer is `shift(0, pull, 0)`. Animate `transform` and `opacity`.

Recompute path data on each frame only when a shape itself changes, such as teeth cut into a blade. Compute that path data from a pure function of elapsed time.

## Give each height one meaning

Give each height a fixed meaning and keep it in every view. For example, hovering high means not added, resting just above the surface means added, and flush means installed. A part that goes back up after it was added reads as undone.

## Stagger parts that rise

Parts that rise out of a surface with `rising()` start about 30 ms apart, in reading order. A part with a light on it turns the light on when it seats, not when it starts to move.

## Arrive solid, leave at once

A part that arrives from above turns opaque early in its fall, so it reads as an object coming down and not as a fade. A part that would hang over what the viewer came back to see leaves at once, with no exit animation.

## Assemble from the ground up

The ground layer never moves. Every other layer travels only down, onto the layer below it, one layer per stage. Centre the frame on the assembled object, so the result lands in the middle. To get that frame, pass `fit()` each layer at both its apart and its landed position.

Parts that the next layer closes over must fit inside its footprint and below its walls. Parts that stick out show through once the layer lands.

## Time stages to the work

Use the project's motion tokens. With none, move parts with a spring that has no bounce and settles in 0.3 to 0.5 s, and change tones with a 0.3 s colour transition. When stages stand for real work, give each stage a length that follows its work, not an even split.

## Respect reduced motion

With `prefers-reduced-motion: reduce`, jump every part to its end position and keep the tone changes.
