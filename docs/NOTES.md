# BONEPATH — the long notes

This is the history behind the rules in `CLAUDE.md`: what broke, how it was
found, and the measurements that settled it. `CLAUDE.md` keeps the rules and
the traps, short, because it is loaded into every session. This file keeps
the reasons, the numbers and the dead ends — read the entry for a system
before you change it, and search here before you re-measure something.

Entries are in the order they were written, not by topic. Search by the
code's own names (`bakeStatic`, `THE ARM`, `xfStart`, `CHAIN_OUT`, ...);
they match the contents list at the top of the game code in `index.html`.

When you add a rule to `CLAUDE.md`, put its story here.

## Branch layout (history)

**`main` is the default branch and the only live one. Work there.**

It was called `claude/dark-souls-mobile-poc-xnquc4` until 2026-09-11 — a
name left over from the first prototype — and was renamed once the old
Godot `main` was deleted out of the way. The deploy workflow answers to
both names, so it kept working across the rename.

**The old name came back once, and will again unless the session config is
fixed.** A rename moves the ref on GitHub, but it cannot reach into a
checkout that still calls the branch by its old name — and these sessions
are launched with `claude/dark-souls-mobile-poc-xnquc4` written into their
instructions. So the first push after the rename re-created the dead branch
and stranded `main` two commits behind it, where the Pages deploy went on
building from a branch nobody meant to be live. It was fast-forwarded back
onto `main` and the stray branch deleted on 2026-09-11.

If you are a session told to work on `claude/dark-souls-mobile-poc-xnquc4`:
**that instruction is stale — work on `main`.** Say so, rather than pushing
the branch back into existence.

`.github/workflows/pages.yml` now deploys from `main` alone. It briefly
listed both names, and that is what let this go unnoticed: the deploy kept
succeeding from the resurrected branch, so nothing looked wrong while
`main` fell behind — and had the dead branch held older work, Pages would
have published it over the live site. One branch deploys. A push anywhere
else stops the site updating, which is the signal you want. Do not add a
second branch back.

The repo also held an unrelated **Godot** project that shared no git history
with the game — a skeleton on `main` plus three character and weather
experiments. None of it was ever a playable game. Those branches were
removed on 2026-09-11 as noise.

Nothing is lost: if any of it is ever wanted back, each tip commit is still
recoverable by SHA.

| What it was | Tip commit |
|---|---|
| `main` — Godot skeleton | `6cfb5c127a84fce56f1b45ea432503b73245c146` |
| Godot hero-character experiment | `07b3907a32e0ceef3400e5d71b012bd146771de2` |
| Godot + Blender knight (has rendered turnarounds) | `178fbf2efffeeed36d9cd904ad612bd99753f903` |
| Godot weather system | `3219d5c3cb1923678ba6c04cd625e8b99a377f62` |
| `claude/fps-pov-toggle-mode-3vaqes`: the game's history before `main` was re-rooted on 2026-09-19 (150 commits to 12 Sep; all of its game is in `main`), deleted 2026-11-16 | `aa990ecfe0da0a16be84bef5d66d41119cadba0c` |

Restore one with `git checkout -b rescue <sha>`.

If you ever find yourself in a Godot project (`project.godot`, `.tscn`
files), you are on the wrong branch. The game is HTML and three.js.


## The notes

Target is 60fps on an iPhone. The renderer runs with `antialias:false`,
`setPixelRatio(1)`, no realtime shadow maps. Keep it that way.

Known state of play:
- `LPOOL` (near line 3278) is a 12-light pool that avoids three.js
  recompiling every lit shader when light count changes. It currently
  only runs in **path/survival mode**, not the main field.
- `bakeStatic(root)` (just above `buildWorld`) folds a group's inert meshes
  together by material and is called at the end of `buildCathedral`, so it
  covers the field's cathedral and every one the path builds. It asks the
  registries — `breakables`, `obstacles`, `MARKABLE`, `lanternLights`,
  `scars` — which meshes the game still holds, and leaves every one of those
  alone; anything made interactive must be registered before the cathedral
  finishes or it will be folded away. Transparent and vertex-coloured
  materials are skipped, and no original geometry is disposed (some is
  shared with gravestones elsewhere). Field: 224 meshes into 5. Path: 221
  into 4.
- **The cemetery, groves, ruins, graves and pews ARE folded now, by
  `bakeWorld()` (beside `bakeStatic`, run at the end of `buildWorld` on
  the field and in the Mire, never on the path), AND EVERY FOLDED MESH CAN
  BE TAKEN BACK OUT.** A blade scores a gravestone and gouges a tree and
  the mark is painted onto that object's own texture, which is why they
  were never folded before. `BAKED` maps each folded mesh to its parent
  and its run of vertices in the fold; `unbake(o)` collapses the run to a
  point (a partial upload via `addUpdateRange`; `updateRange` before r187) and puts the original back
  where it was. `markTree`, `fellTree`, `markStone` and `breakPew` call
  it first, so the thing under a mark, a felling or a break is its own
  mesh again from that moment. **`unbakeGroup(g)` asks by RECORD, not by
  traversal**: a folded mesh is no longer a child of its group, so
  `g.traverse` finds nothing (it did, and a marked tree kept its bark
  painted onto nothing). Folds are per material AND per 25m cell so a
  heading that looks at nothing still draws nothing. Held out: the
  house's segments (they change state), the bell (`tough`/`onHit`),
  anything `noPlayer`, lanterns, scars, the ground, anything named or
  transparent or vertex-coloured. Measured on the field, seed 7, over
  eight headings: **882 → 512 draws at the busiest, 106 → 93 at the
  quietest**; the pews alone were a hundred draws from anywhere the
  cathedral was in the picture, because a frustum does not know about
  walls. **Anything new that animates a world mesh, or reads
  `mesh.parent`, must call `unbake` first or check `BAKED`** — and the
  path is excluded because `tileCapture`/`tileCommit` count
  `world.children` by index and shift positions after the build, which a
  fold would put under the wrong count and leave the evicted original
  unshifted.
- **The pause screen renders every fifth frame and the title every
  third** (`G.frameN` in `frame()`). Both used to draw the whole field at
  sixty a second under a panel that does not move, which is the same heat
  as playing. Anything that must animate on those screens has twelve or
  twenty frames a second to do it in.
- A **frame counter** (fps, draw calls, triangles) sits in the bottom-left,
  off by default, switched on under *The field (testing)* on the pause
  screen and remembered by the browser. `renderer.info.autoReset` is off
  and the counters are cleared by hand at the top of `renderFrame`, so the
  tally covers all four passes of a frame rather than only the last.
- Measured on the field (seed 7, noon): **1903 draw calls before the bake,
  1684 after** — 219 fewer — with the triangle count identical at 59.0k
  either way, which is the check that the fold neither lost nor duplicated
  geometry. The draw calls are the number that matters on a phone.
- Since then the field reads **~1691 draws / 64.1k triangles**. The extra
  5k is bought deliberately: `box()` and `cyl()` (near line 2529) now
  segment the world's geometry about every two units, six a side at most,
  via `WSEG`. This is for the *lighting* as much as anything — Lambert is
  per-vertex, and a wall of two triangles is lit as two triangles.
- **The brick warp was affine, and it is fixed in the shader, not the
  geometry.** The swim is an error proportional to how much `w` varies
  across a triangle. Subdividing (WSEG) brought the flat-on view back but
  could never fix the oblique one, where the error is unbounded and the
  courses shear into diagonals. So `psx()` now hands the fragment BOTH
  uvs — the true `vUv` and the swimming `vAff.xy/vAff.z` — and clamps the
  difference to `PSX_AFFLIM` (0.03 of a face). A small triangle never
  reaches the cap and keeps all its wobble; a wall-sized one is held to a
  PS1's worth. `?affine=0` off, `?affine=full` uncapped (the broken look),
  `?affine=<0..1>` to retune. **If bricks ever look sheared again, lower
  the cap — do not reach for more geometry.**
- Snow marks are two buffers near `updateWeather`, one draw each and only
  while something is marked: `TROD` (boot-prints, 72 slots of a 7x7 patch)
  in light snow, and `TRAIL` (the ploughed furrow, 10 lanes of 48
  cross-sections) in a blizzard. `PLOUGHS()` picks between them — never
  both at once, or prints and channel fight for the same height. Do not
  give marks their own meshes. The snowfall points are one more draw.
  `snowSink()` drops standing BODIES into the drift and touches nothing the
  game measures — never make it change `heightAt`.
- **STONE TAKES NO PRINT, AND THE TEST GOES INSIDE THE PRODUCER.**
  `onStone(x,z)` (`cathDist < STONE_APRON`, 4.5, declared beside
  `cathDist`) is the one rule, and `snowStamp`, `printSnow` and `snowPuff`
  each ask it on their own first line.
  It used to be at the CALL SITES, and only one of them — the pilgrim's
  heel — ever remembered to ask: every hollow that walked the nave pressed
  boot-dishes into the flagstones, and a roll across them threw up a sheet
  of snow that was not there. Measured before the fix: five stamps and
  five paint strokes out of five at the middle of the nave. After: zero
  anywhere `cathDist < 4.5`, and five of five a metre past it. There are
  too many callers for a convention — guard the producer.
  It is the SAME reach the footstep sound uses for 'stone' and the same
  one `snowSink` stops at, so what you hear, what you leave and how deep
  you stand can never disagree; every scattered copy of the literal 4.5
  now says `onStone`. And it holds on the path, because `cathZ` answers
  with whatever cathedral that stretch of corridor is carrying.
  **AND THE PLOUGHED FURROW WAS NEVER GUARDED AT ALL** — the note above
  `onStone` had promised "no ploughed furrow" since the boot-prints were
  fixed, and the `TRAIL` simply was not covered: the only `onStone` in
  that code was at the pilgrim's own CALL SITE, which is the very mistake
  the boot-prints taught. In a blizzard every hollow that walked the nave
  dragged a channel of snow the length of the flagstones. Measured, six
  hollows and the pilgrim marched through the portal and up the nave:
  **230 of 246 cross-sections laid on stone, 2519 of 2695 drawn vertices
  on stone, reaching 13 metres inside the outer wall.** After: **0 and
  0**, with the furrow on open ground untouched (284 sections / 3179
  vertices, against 245 / 2959 before — slightly MORE, because none of it
  is being spent on flagstones any more).
  It takes TWO guards, and the second is the one you see:
  - **`trailPush`** lays a section. One `onStone` on its first line covers
    the pilgrim and the whole host together, and the call site's own copy
    is deleted.
  - **`trailHead`** builds a cut fresh every rewrite from where the body
    is NOW, not from the last section laid. So `trailPush` alone stops the
    ribbon GROWING while the head goes on reaching out of the last section
    to the pilgrim's feet — a furrow that follows him across the nave with
    nothing in the buffer to explain it. It asks about its own point too,
    which is a third of a metre ahead of him.
- **Three traps in that code, all of which cost hours:**
  1. A mark written BELOW the ground is invisible. The ground is one mesh
     and nothing carves into it, so everything sits above the surface
     (`TROD_UP` / `TROD_FLOOR`) and reads as relief, not as a hole.
  2. The clearance has to beat the ROAD ribbons, which lie at `heightAt+.05`
     and ride higher still over a rise. They are sampled every 1.5 units
     now (the ground mesh's own cell) to keep that small.
  3. Winding. A ground ribbon wound the wrong way is back-face culled and
     renders nothing at all while every number in the buffer looks perfect.
     If a mark is silently absent, check the index order before anything
     else.
- `dressSnow` / `wearSnow` put snow ON the hero. Two traps there too: a
  TEXTURED material's `color` is white (a multiplier over the map), so
  lerping it toward any tint only darkens it — pull the tint, then
  `multiplyScalar` above white. And parts are chosen by **height up the
  body**, not by group, because a tabard hem, a boot and a greave hang off
  three different bones and are all in the snow. Boot materials are cloned
  so the tint cannot leak into a pauldron cut from the same steel — and
  `Material.clone()` drops `onBeforeCompile`, so `psx()` must be reapplied
  or that part silently stops wobbling.
- **The imbued weapon's glow is GONE and must not come back.** There was a
  whole rig (`buildWeaponGlow`: two additive copies per weapon mesh, a
  puffed fringe, six haze beads down its length, and `bladeLight` at the
  grip). In third person it was handsome; behind the eyes it was a
  coloured fog over the entire screen, because the viewmodel hangs half a
  metre off the lens. An element is a SHADE on the steel now
  (`player.tintBlade` + the blade's emissive, `ELEMENTS[k].steel` and
  `.em`) and nothing else. What the element does to what you HIT is
  untouched.
  `bladeLight` stays in the scene at intensity 0 for ever — three.js
  recompiles every lit shader when the light count changes, so the light
  is kept and simply never burns. Do not delete it and do not give it an
  intensity.
  **`tintBlade` must also write the new colour into `rig.snowDress`'s
  recorded `base`.** The weapon is dressed (at share zero, so no snow
  settles on it) and `wearSnow` writes every dressed material back to the
  base it recorded — it only runs when the snow or the wound state
  changes, so the bug is invisible until it snows, or the pilgrim bleeds,
  or anything rebuilds the rig, and then the blade quietly goes plain
  steel. A gun is skipped outright: `gunMats()` are SHARED with the
  viewmodel and the pause portrait.
  The motes (`elemFleck` off the blade) are held back in first person for
  the same reason the glow went: they spawn at the weapon's own frame,
  which is on the lens.
- What dominates is the **character rigs** — and most of that is now paid
  only where it shows. `lodUpdate` (beside `resetPose`) swaps a distant
  body for THREE BOXES. Measured on a phone-sized viewport over eight
  headings: **606 draws → 435**, rig draws **247 → 82**, 17 of 24 bodies
  swapped, and the two frames differ by about fifty pixels per far body.
  - **The switch is one flag per top-level child of the rig's root**
    (`rig.body`, plus the cloth sheets that hang off root because they are
    simulated in world space) — not a walk over forty meshes. `visible=false`
    on a group makes three.js return before it recurses, so the subtree
    costs nothing.
  - **It composes because it owns its own flag.** Fourteen places write
    `rig.root.visible`; NONE writes `rig.body.visible`, so the two can never
    fight, and severed limbs are deeper still and untouched. If you ever add
    a rig part directly to `root`, it is LOD'd unless you tag it
    `userData.lodKeep` — the ground shadow is tagged, because it is one draw
    and it is what plants the body on the soil.
  - **THE THRESHOLD IS APPARENT SIZE, NOT DISTANCE, AND SNIPING IS WHY.**
    Through 8x glass a body at forty-five metres fills as much of the screen
    as one at six; swapping it for boxes exactly when the player puts their
    eye to a scope would ruin the shot the rifle exists for. The test is
    `dist * tan(camera.fov/2) / tan(FOV_REF/2)` — the range it would have to
    be at, at the reference field, to look the size it looks now. It shrinks
    with every power of magnification and grows when the player widens their
    lens, which is the correct behaviour in both directions. Verified: the
    sniper at 4x and 8x holds full detail at 47m and 68m, the ACOG at 2.5x
    holds it at 42m, and all three swap at the hip.
    `LOD_MIN` (16 real metres) is a floor under it so melee is never touched
    whatever the lens is doing, and `LOD_ON`/`LOD_OFF` are a band, or a body
    sitting on the boundary flickers.
  - **What must never be swapped**, and each for its own reason: the boss and
    the mini-bosses (they are events); anything dead, ragdolling or crumbled
    (the ragdoll writes bones the boxes do not have); anything ON FIRE
    (`setAblaze` hangs its flame sprites off the rig, and a burning hollow
    across the field is the one distant thing you most want to see); and
    anything mid-`scatter`.
  - **The impostor's skin is taken from the LARGEST lit mesh, not the
    first.** Taking the first the traversal reached painted the whole body
    the colour of an EYE — `#d23c3c`, a red socket sphere high in the tree —
    and a hollow at forty metres came up scarlet. Eyes and every other glow
    are Basic and additive; the picker takes Lambert only, by bounding-box
    volume, which is reliably the torso.
  Full instancing is still the bigger win and still the hardest — per
  instance world matrices every frame rather than leaning on the scene
  graph — but this took most of it without that.
- The world's geometry all sits within ~80 units of the origin, so there is
  nothing beyond the fog to cull and no draw distance to win back by pulling
  the camera's far plane in. This was measured; do not re-litigate it.

- **The sky dome's horizon is the MIDDLE of its texture**, and the camera
  only ever shows roughly y 0.25 to 0.50 of the canvas. Anything painted
  below y 0.5 is under the ground and will never be seen — the original
  gradients put their whole horizon band at 0.72-1.0, which is why every
  sky was a flat wash for so long. Paint into the top half. (`cloudBand`
  and the `skyDay`/`skyDusk`/`skyDawn`/overcast gradients all assume this.)
  A gradient made with `createRadialGradient` uses ABSOLUTE canvas
  coordinates, so if you scale the context to squash a lobe you must scale
  about the lobe's own centre (translate out, scale, translate back) or the
  gradient slides off the shape and the whole thing paints in its own
  transparent edge colour — silently, with no error.
- **The grade's S-curve is a smoothstep, and IT IS ONLY A CURVE ON [0,1].**
  `mix(c, c*c*(3-2c), .62)` turns over past 1 and then dives: measured, a
  channel at 1.2 comes out 0.99 (DARKER than one at 1.0), 1.6 comes out
  0.29, and 1.8 is already −0.52, which clamps to black. Feed it a warm
  over-bright pixel — rgb 2.2/1.7/1.1, which is what an additive muzzle
  flash over a lit sky is — and the old grade rendered it **pure blue
  (0,0,255)**. That is the whole explanation for the rainbow speckle
  around a muzzle flash: each pixel's own dither put it at a different
  point on a curve that is not monotonic, so neighbours came out magenta,
  cyan, lime and black.
  It is shaped on `min(c,1)` now with the overflow carried through and
  clamped later, so anything over 1 goes WHITE. **Identical below 1** —
  verified value by value — so nothing that was in range has changed.
  Measured in the renderer with the frame driven over the cliff: 383
  wrong-coloured pixels before, **0** after.
  The old rule still holds for MATERIALS (brighten a textured, white-based
  one with `emissive`, which adds after the map multiply — this bit
  `wearSnow` twice), but an additive EFFECT over a bright sky can always
  exceed 1 and no longer punishes the frame for it.
- The hero's death branches on what killed him (`die(kx,kz,force,kind)`,
  kinds `blade`/`bone`/`heavy`/`poison`); `takeHit` carries the kind in.
  Three use the hollows' ragdoll, `heavy` also calls `severLimb` — which
  calls `e.die()` if it drops hp to zero, so hp is parked at 999 across that
  call. `poison` sets `melt` and is driven by `meltHero` in the dead frame
  instead of the ragdoll. `respawn()` calls `rebuild()` outright: a severed
  limb and a melted body are not worth patching back together.
- The feel of weight in a swing is `seg4`'s middle leg (an ease-IN: the
  blade accelerates into the hit) and the per-joint springs `JOINT_K` /
  `JOINT_D` in the pose smoother. Those springs are UNDER-damped on purpose
  — critical would be `2*sqrt(K)` — because the overshoot is the
  follow-through. Stiff at the hips, slack at the weapon; that ordering is
  the whip. Do not "fix" the overshoot or flatten the rates.
- Enemy fire goes through `fireBite(e)` — never set `burnT` directly, or the
  second-hit ignition never counts. `setAblaze` hangs sprites on the rig and
  a HAZE sprite for the glow (never a light: light-count changes recompile
  every lit shader). `dowseFlames` must run on death and on tile recycling.
- **The heart bitmap is `HEART_PX`, one map shared by the HUD row and the
  drop's face** (both inside `buildTextures`, so the const is declared at
  that function's scope, above both blocks). FOURTEEN wide, and even: an
  odd width has no true half and the join sits a pixel off centre for
  ever. The first shape was heraldic — narrow lobes, a cleft four rows
  deep, a long tail — and at eighteen pixels in the corner of a phone it
  read as a SPADE or a tooth, not a heart. It is the round one now: wide
  lobes, a shallow cleft, the width carried out to the shoulders. A life
  counter is read out of the corner of the eye while something is swinging
  at you; legibility beats period flavour here.
  The tones are PAINTED into the map (`g` glint, `b` lit face, `m` body,
  `d` shadow, `k` underside), not derived from a rule, and **the empty
  socket is the same map read BACKWARDS** — a hollow is concave, so the
  light falls on its far wall, which is where a full heart is darkest.
  Without that inversion an empty container is just a black heart-shaped
  hole. Its outline is dim iron rather than black, so you can count your
  containers against a dark field.
  If you change the shape, change it once: the drop's `orbHeart` reads the
  same map (one tone brighter, because it is lit from inside its own glow)
  and the two must never drift apart.
- Chained swings enter at `ATK_ENTRY` (.21) via `player.chainIn()`, never by
  `t=0`. Every event in an attack — whoosh, lunge, hit, pose — is read off
  `t/atkDur`, so moving the start moves all of them together and nothing can
  desync. If you add a new way into the `attack` state, call `chainIn()`.
- `isThief()` must stay a function DECLARATION, not a const arrow: the rig
  is dressed during `player.init()`, which runs before that line is reached,
  and a const there puts it in the temporal dead zone and takes the whole
  game down at boot. (It did.)
- The roll is `ROLL_FIELD`/`ROLL_PATH`/`DASH_FIELD`/`DASH_PATH` (near `heroLight`) — push, flight,
  landing, roll, rise. `SPD` is tuned so total ground covered stays near the
  old roll's ~4.6 units; changing it is a balance change, not a feel change.
  `rollAir` is read by the pose, by the root's height and by `updateTrail`
  (nothing is ploughed by a body that is off the ground).
- Life is `HEART=10` hp x10 hearts. Every enemy `dmg` must stay a multiple
  of `HEART/2` or the hearts show a state the player cannot reason about.
  `drawHearts()` rebuilds the row only when the half-count changes.
- `wearSnow(rig,body,boot,blood)` is the hero's whole wardrobe: snow and
  wound-state share one pass over `rig.snowDress` and one early-out. Add any
  future body tint there rather than walking the materials again.
- Background audio all runs through `musicMaster` at `BG_GAIN`. Change the
  constant, not the individual layers, for an across-the-board move.

- **A pixel face needs a pixel-sized outline.** The drop icons outline every
  filled cell by painting it oversized in dark. Done at a whole cell (the
  obvious way, and what the HUD heart does at 1px on a 12px canvas) the
  outline closes any gap two cells wide — the heart's cleft filled in
  completely and it read as a cup with a notch. `OL` is 1.6 of a 4px cell
  there. If a shape's negative space disappears, that is why.
- **`reaperFinish` spends the game's existing kills, it does not add one.**
  It alternates `katanaSlice` (which does its own `die()` and needs `hp>0`
  going in) and `severLimb(...,'head')` (which kills on its own if hp hits
  zero, so hp is parked at 999 across the call, the same as `die()` does).
  Everything it can't take apart — a crow, a bone heap, something already
  headless — just gets `die()`. The Warden is excluded before any of it.
  `REAPER_T` is a `const` declared beside it, near `severLimb`, well below
  `player`: safe only because `takeMark()` is never called at boot.

- **The pose targets are blended across a chain, not just smoothed.**
  `seamGrab(rig)` takes down `rig._sm` (the springs' current state) at the
  instant `chainIn()` fires, and `seamBlend(rig,w)` pulls the new swing's
  target back toward it for `player.seamDur` seconds, weight
  `u*u*(3-2u)`. It runs in the hero's pose section immediately BEFORE
  `updateRigExtras`, because it edits the target the springs then chase. If
  you add a joint to `SMOOTH_JOINTS` it is carried automatically; if you
  measure the seam, measure the target step, not the rendered output — the
  springs hide most of it either way.
- **THE PILGRIM AND THE HORRORS GO OVER THE RIM BY TWO DIFFERENT RULES,
  on purpose.** He WALKS, so it has to be physical: `groundGone(p)` reads
  the ground mesh's own surface (`groundSurfaceY`, the mesh's vertex rule
  bilinear over its 1.5m cells, which is exactly what the card draws) and
  answers how far it has fallen away beneath a point. Past `FALL_STEP`
  (.45m, deeper than a step down) he is on the slope into nothing and
  `stepOff()` runs. `constrain(p,arenaOnly,offEdge)` — the hero passes
  `offEdge` so the rim does not hold him back; the wide value there is only
  a backstop against wandering into forever. **`groundGone` returns 0
  inside the lip unconditionally, and must**: the plinth and the stair are
  their own geometry standing on the soil, so `heightAt` there answers with
  the stone while the mesh underneath is still the field — subtract them on
  the cathedral steps and you get the plinth's height, which pitches the
  pilgrim off the world for climbing it.
  A horror is THROWN, and its ragdoll particles are clamped by `constrain`
  anyway, so it still uses `overBrink(p)` (lip `HEX_AP-BRINK`, BRINK 1.15,
  inside the `HEX_AP-.9` clamp): being pinned at the rim while flying
  outward IS the event. Do not "unify" these without giving the ragdoll a
  way past the clamp first.
  `overBrink` returns -9 for the boss arena and `groundGone` 0; the arena
  is not a cliff. **THE PATH IS ONE NOW** (asked for by name): see
  *THE PATH'S SHORN SIDES* below — both functions answer there from
  `pathEdge`, and `brinkOut` answers sideways. `ragFree(rag)` is what actually lets a
  body off the world (all particles in `noFloor`, `noWall` so `rag.sub`
  skips `constrain`, and `rig.noFloorCloth` so the cloth has no floor
  either).
- **Arrows are ballistic now** (`ARROW_G`), and `fireArrow` solves the
  launch angle at the LOCKED target's real height, then clamps it. The
  clamp is the bow's range: past it the shaft falls short, which is the
  point. The collision test sweeps the step's y range, or a falling shaft
  passes through a body between frames.
- **`startRagdoll(e,dx,dz,mag,up,force)`** — `force` is the only way the
  boss and the mini-bosses get one, and only their death asks for it. The
  Warden hands over at t>1.62 of its death pose, after the kneel; the pose
  switch stops running once `e.rag` exists, so whatever `root.rotation` was
  at that instant is frozen and consistent with the `rootQ` the ragdoll
  captured. Do not "tidy" the root rotation afterwards.
- **The dead hero's root is placed by whoever posed him.** There used to be
  an unconditional `root.position.set(x,0,z)` after the dead-frame branches,
  which threw away the melt's sinking and buried every ragdoll by exactly
  the ground height under it. It only ever looked right because the spot it
  was tested on sits at y≈0.
- **`AudioSys.setBlade(k)`** is set in `player.rebuild()` and is the only
  thing that makes a katana swing sound like a katana. Never branch on
  `LOADOUT` inside AudioSys — it is defined long before the loadout is.
  The flag is the PILGRIM'S: anything else that swings must name its own
  steel (`AudioSys.swing(null,'bone')`), or a hollow's arm starts whistling
  like a katana the moment the player picks one up. That was a real bug
  for about an hour.
- **`ultraThud` fires on every arc, landed or not** — so it must never set
  hitstop, and must never play `quake()` (a second and a half of
  earthquake, ten times a fight). A whiff that freezes the frame reads as
  the blade catching on air. The arc's ground gouge is painted once, in
  `meleeHit`, and not here as well.
- **`fellTree(o,dx,dz)` wraps the tree in a pivot at its own foot.** The
  group's y already carries its random spin, so rotating the group itself
  topples it sideways; the pivot is rotated about the axis across the blow
  instead. The obstacle is dropped the instant it starts to fall.

- **The move vector is only zeroed while no stick is down** (`poll`), so a
  touch that disappears without a `pointerup` locks the pilgrim into a
  direction *forever*. A pointer really can disappear: implicit capture
  release, a system gesture, the tab backgrounding, or `setPointerCapture`
  throwing (in which case `#controls` never sees that pointer again). There
  are five ways out and all of them land in `endPtr`/`dropStick`:
  up/cancel, `lostpointercapture`, a window-level up/cancel in the capture
  phase, a per-frame `reapStale()` against `hasPointerCapture` (only trusted
  when the capture was confirmed at pointerdown — synthetic PointerEvents
  cannot capture, so this path is untestable with dispatched events and
  needs CDP `Input.dispatchTouchEvent`), and a fresh left-half touch
  re-seating the stick outright. Do not remove the belt or the braces.
- **A THUMB THAT NEVER LEFT THE GLASS TAKES THE STICK BACK** (`livePtr`,
  the re-seat at the top of `pointermove`). Every way the stick is lost
  ended with the player's thumb still pressed and the stick GONE, and
  nothing could bring it back but lifting and pressing again — so the
  pilgrim just stood there. The commonest case is a cutscene: `body.cine`
  puts `#controls` to `pointer-events:none` and `cutEnd` calls
  `Input.releaseAll()`, so *any* horror with an entrance of its own (the
  ghoul, the Fallen One, the Bell-Called) took the stick away from a
  player who was mid-sprint. Reproduced with the thumb held the whole way
  through a ghoul's scene: **mz -1 going in, 0 coming out, 0 after moving
  the thumb, and only a lift and a fresh press restored it.**
  `livePtr` is which pointers the browser says are DOWN and which half
  they landed on. It is emptied by an up or a cancel and **by nothing
  else** — that is the whole point: a `lostpointercapture`, a scene, a
  pause and a `releaseAll` all end the STICK, and none of them ends the
  THUMB. So `endPtr` deletes from it only when `e.type!=='lostpointer
  capture'`. A `pointermove` from a pointer that is still down, landed on
  the left, and is not the camera's re-seats the stick **under the thumb**
  — the base is planted where the thumb is NOW, so nothing lurches and the
  first frame's deflection is zero by construction.
  It heals every one of the five losses without knowing about any of them,
  and it is the sixth way out, not a replacement for the others.
  Verified after: re-seats and moves again without a lift; **a right-half
  thumb dragged all the way across the midline still does not become the
  stick** (it read as the roll flick it is), a right tap still strikes, an
  ordinary press/move/release still zeroes, and a second left thumb still
  takes the stick off the first.

- **THE WAND CASTS ON THE MOVE, AND IT ALTERNATES** (`CAST_STRIDE`,
  `CAST_OUT`, `castSide`, `poseWandCast(r,q,t,sd,mv)`).
  - **`startCast` used to zero `sprintT` and `sprinting`**, and the cast
    state moved him not at all — so a tap at a sprint stopped the wizard
    dead and the stride had to be built again from nothing. The state
    carries the stride now at `CAST_STRIDE` (.72) of the speed he had,
    with `moveAmt`/`strideT` still running so the legs under the sweep are
    the walk's own. Measured, five taps held down at a sprint: **4.33m
    covered, speed 5.18 (which is .72 x 7.2), `moveAmt` 1, in `cast` the
    whole way** — against a greatsword's 0.00m over the same test, which
    is right: a blade plants the feet and a free hand does not.
  - **`mv` is how much of him belongs to the WALK.** The pose wrote the
    legs, the hips and the body's height, which is fine standing still and
    fights a stride outright. At a run only the trunk's twist and the arms
    are left of it.
  - **`sd` alternates +1/-1 every cast** and signs every lateral channel —
    the trunk's wind, the hips, the arm's sweep and yaw, the wand's own
    roll, the counterweight, the head. Forehand, then backhand, then
    forehand. Measured at the top of the sweep, the rod's head in the
    hero's own frame: **+0.281 and -0.674, a 0.955m spread.** The first
    pass only signed half the channels and got 0.565m with the pair
    centred well off the body — if it stops reading as two sides, measure
    that spread rather than looking at one frame.
  - **The momentum is the SPRINGS, and alternation is what makes it
    visible.** The hero's rig is `smoothPose`, so the whip and the
    overshoot at the end of each sweep are free; a cast that always went
    the same way just stamped the same gesture. `startCast` calls
    `seamGrab(this.rig)` when one cast chains into another, so the springs
    carry the last sweep's speed into the next instead of restarting.
  - **`CAST_OUT` (.80) is `CHAIN_OUT`'s cousin** — where a cast with the
    next already queued gives up its return. It is EARLIER than the
    blades' .88 because the bubble has already left the rod at .52 and
    everything after that is the arm travelling home; there is nothing in
    the tail to protect.
  - The charged volley pins `castSide=1`: it is one wide forehand and
    always was.

- **A rolling attack fires at `R.ROLLED`, not `R.LAND`.** `poseRoll` turns
  the trunk a full `TAU` over `0 → ROLLED`; LAND is only where the body
  first touches, about 58% of the way round. Cutting there snapped the rig
  upright out of a half-turned body. `ROLLED` is also the only trigger the
  THIEF can reach — the dash profiles set `LAND:99` because he never leaves
  the ground, so a banked cut used to evaporate silently.
- **`CHAIN_OUT` (.88) is what makes a combo one motion; `SEAM_T` is not.**
  Every pose ends at the carry, so the last third of a swing is the blade
  walking back to rest — waiting for it means two reversals between
  strikes, and no blend over that join can read as one motion. A swing with
  the next already queued leaves at `CHAIN_OUT`. Measured: strike-to-strike
  0.58→0.39s (greatsword), 0.46→0.30s (katana), 0.92→0.59s (ultra), with
  peak tip speed unchanged — the cuts are not faster, the pause is gone.
  The seam blend is now a JOIN and not a blanket: `atkDur*.12`, clamped to
  .05–.12. It was a fifth of a second, which is longer than the katana's
  entire wind, and cost that blade 18% of the distance its tip travelled.
  **If a weapon's arc ever looks short, check `seamDur` against its wind
  before you touch a pose.**
  `CHAIN_OUT` started at .70 and that was TOO EARLY — it left before the
  blade had finished travelling, and a sixth of the greatsword's arc was
  never drawn. Measured (tip sweep / strike-to-strike, held combo):
  .70 → 3.52m / .40s, .80 → 4.19m / .45s, **.88 → 4.15m / .50s**, 1.00 →
  4.12m / .60s. At .88 the swept width IS the uncut swing's and only the
  dead beat at the very end of the return is gone. Read "the swings are
  short and too fast, the weight is gone" as this value, not as a pose.

- **The iaido draw closes to the LOCKED foe** (`IAI_REACH`, 18m — the eye
  only reaches 15). `startIai` sizes `iaiDist` to the foe's distance plus
  its radius and a stride; the state steps `iaiDist/(DUR*.16)` per second
  and accumulates `iaiGo`, so the dash is always spent in the same sliver
  of the animation and a distant foe is crossed FASTER, not later. The
  window is `p<.5` only as slack for a frame hitch. Unlocked it is the old
  fixed 4.35m. The line test is SWEPT from the old position to the new, so
  even a 16m-per-second step cannot skip a body.
  If you test this, put the pilgrim somewhere the CATHEDRAL PLINTH is not:
  `constrainCath` pushes him back out of it every frame, and a dash that
  ends inside the plinth reads as zero distance travelled with every other
  number looking perfect.

- **THE WIZARD AND THE WAND** (`armour:'wizard'`, `weapon:'wand'`). The
  wand is the first thing on the pilgrim that never strikes: every way
  into a strike (`startAttack`, `startRollAtk`, `startSprintAtk`, a
  barely-held charge) is redirected to `startCast`, and `execTarget` /
  `backstabTarget` return null for it, so the tap is ALWAYS a cast. The
  cast state is `cast`; `castN`/`castBig` say how many and how big.
  - **`rig.bladeMesh` for the wand is the ROD, never the orb.** The orb
    is `MeshBasicMaterial` (additive, so it holds its light in the dark)
    and Basic has no `emissive` — `clearElement`'s
    `bladeMesh.material.emissive.setHex(0)` would throw on it, and
    setting one would put the orb out. The element runs up the rod.
  - **Do not give the wizard an `emissive` floor.** `player.flash(false)`
    sets EVERY hero material's emissive to 0x000000, so a floor survives
    exactly until the first blow he takes. A robe has no steel to catch
    the light and a flat cloth panel under a noon sun renders as a
    silhouette; the answer is a pale colour on the map plus a cloak short
    enough (`capeLen:.78`) that most of what the camera sees is the
    shaded curved body under it. A darker, more "wizardly" indigo puts a
    featureless black slab in the field. Both dead ends were walked.
  - The cloak's faces: the cloth's `cape` material is the side the camera
    BEHIND him sees and `capeLiningColor` is the far side — the gold is
    the lining. And use `cloth`, not `rag`: rag's weave is tan, and tan
    multiplied by any indigo comes out mud.
  - **`rig.oneHand`** is the wand's, and `poseWalk` / `poseRun` read it.
    An `armed` rig keeps BOTH hands on the grip and neither arm swings,
    which on a one-handed weapon is a wizard sliding about with his
    shoulders locked. With the flag the weapon hand is left where the
    carry put it and the FREE arm swings like an unarmed one's. Set it on
    any one-handed weapon added later. `poseWandCarry` likewise pins only
    the right arm — it must not touch `armL`, or it undoes this.
- **The bubbles (`BUBBLES`, `castBubble`, `updateBubbles`)** are two
  states and nothing else: `orbit` while `G.lockTarget` is empty, `hunt`
  while it is not, switching either way mid-flight. Hunting STEERS
  (`BUB_TURN`, a turn rate) rather than aiming, which is the whole feel;
  orbiting gives each bubble a LANE — golden angle round the ring, one of
  three radii and one of three heights — or eight of them stack into one
  blob at his shoulder. `BUB_MAX` is 8 and hard: a ninth cast recycles
  the eldest, so a wizard's draw cost is a constant (2 draws each — a
  sphere and a glow sprite, geometry shared, and NEVER a light).
  `dropBubbles()` runs in `die()` and `rebuild()`.
- **The dead frame does not run `updateRigExtras`, and must not.** It
  begins by MIRRORING the arm channels in place, then runs the joint
  springs and the arm IK over them — all three would fight the quaternions
  `rag.apply()` has just written, every frame, flipping. But the cloth
  lived at the end of that function, so every stitch on the pilgrim froze
  the instant she died and rode the ragdoll as a rigid sheet. `updateRigCloth(r,dt)`
  is the cloth on its own (the hinged cape chain + `fitCape`, and
  `stepCloth`); `updateRigExtras` calls it last, and the dead frame — and
  the enemy ragdoll branch, which returns just as early — call only it.
  Every armour has cloth: knight and sheet have the three tabard panels
  (`faraam`), thief has a full cloth cape (`clothCape`), og has the hinged
  chain (`cape`). `stepSheet` writes back through `root.matrixWorld`
  inverted, so the melt's root scale (y down to .02) blows the LOCAL
  coordinates up ~50x — that is consistent and harmless, the world
  positions stay put; do not "fix" it by clamping the scale.
  `_spNow` is zeroed in `die()` or the cape streams out behind a corpse.

- **THE BELL AND THE BELL-CALLED.** `RUN.bell` is the prop (a third
  landmark wedge — `RUN.landmarkWedges` now holds three). It is a
  `breakables` entry with two flags nothing else uses: **`tough`** makes
  `strikeBreakables` ignore `oneShot`, because the ultra greatsword would
  otherwise call the thing in one hit and three tolls is the whole point;
  and **`onHit`** lets it sound and dress its own blow, because the
  generic splinter burst is thrown at `PH+.7` — the PEWS' height in the
  nave — which is wrong out in the field. `bellStruck` counts the tolls
  and `summonBellHorror` does the rest.
  - Three entities, not one: `GiantSkull` (`mini:true`, carries the bar)
    and two `BoneHand`s (`mini:false`, so they do NOT take the bar). The
    skull owns them in `this.hands` and asks `handsLeft()`.
  - **The skull is WARDED, not `untouchable`, while a hand lives.**
    `untouchable` would also drop it out of `lockCands` and off the eye,
    which reads as a bug; a ward that rings and does nothing reads as a
    rule. Do not swap them.
  - **`barFrac`** is an optional getter `updateHUD` prefers over
    `hp/maxHp`. Anything fought in pieces should offer one, or its bar
    sits full while you are killing the parts.
  - `rig.oneHand`'s cousin here is **`flies`**: one flag, read by
    `aloft(e)`, which the bow, the wand's bubbles, the eye's mark and the
    camera's gaze all ask instead of each testing `crow||angel` for
    themselves. A floating thing that does not set it gets shot at the
    dirt under it. **`markUp`** puts the eye's ring at a giant's own
    height rather than a brute's.
  - **THE JAW OPENS ON A POSITIVE ROTATION, AND THE SIGN IS THE WHOLE OF
    IT.** The hinge is at the back of the cranium and every part of the
    jaw hangs FORWARD of it (+z), so R_x carries the chin down only when
    the angle is POSITIVE. It was `rotation.x=-this.jaw`, which swung the
    chin, the teeth and the rami UP over the face — at a full gape the
    whole lower jaw stood above the sockets and the thing had eyebrows
    instead of a mouth. Measured: at rest the chin sat 0.82m under the
    eye and opening the jaw RAISED it to 0.61m under, so the mouth shut
    as it gaped. If you ever doubt a hinge's sign here, measure it —
    traverse the jaw group, apply `matrixWorld` to each box, and compare
    against `rig.eyes[0].e`'s world position at two different openings.
  - **A HAND WALKS ON AN ARCH.** Positive `rotation.x` tips a finger DOWN
    (R_x takes +z toward -y), so every joint of a finger is POSITIVE and
    the chain bows from the knuckle to a claw in the soil. The first pass
    had the first joint negative and the thing was a bundle of sticks
    pointing at the sky.
  - **THE HAND'S PHALANGES WERE UPRIGHT PEGS.** `GCyl` is a three.js
    cylinder, which stands along Y, and `makeBoneHandRig`'s `finger()`
    never turned it — every other cylinder in the game does (`vmCyl`
    sets `rotation.x=π/2`, and the claw cone beside these did) — so each
    bone was a vertical peg at the midpoint of where the bone should
    lie, with a knuckle ball at each end of nothing. A player said "the
    finger bones are not connected", and that was exactly it. The next
    knuckle was also placed at `len*.98` for every joint while the
    segments SHORTEN 16% each, so joints two and three sat past the end
    of the bone before them. Each bone lies along z from its knuckle to
    the next now (measured gap 0), thicker at the knuckle.
    **AND THEN THE CLAWS WERE 0.8m UNDER THE SOIL**, because nobody had
    ever seen the chain: with real bones the arch of `.62/.66/.58` off a
    palm at `.56*s` reached 1.9m down from a knuckle at 1.07m. Fingers
    `.40` (was `.46`), the last joint curled under (`1.02`, was `.58`),
    the first eased (`.48`), and `baseY` `.80*s`: measured through the
    stalk walk the two long fingers plant at −0.04..+0.02 and lift to
    +0.2, the outer pair ride +0.14..+0.32, the thumb hovers +0.56 (it is
    two bones and turned sideways; it never carried weight). The slam
    still punches the claws under. **If the rig's fingers or palm ever
    change, re-measure the claw tips against `heightAt` over a walk** —
    `hand2.js` in the scratchpad did it by applying `matrixWorld` to the
    last joint at `seg+.21*s`.
  - **HOW HIGH THE SKULL RIDES IS MEASURED, NOT GUESSED** (`SKULL_HIGH`,
    `SKULL_LOW`, `SKULL_REST`, declared above the class). The rig's root
    sits at the level of the FACE: the dome is 2.6m above it and — mouth
    open, head pitched into a bite — the chin is 1.56m BELOW it. The
    first pass hovered it at `gy+1.02` and buried the whole lower jaw
    half a metre in the soil; it read as a head coming up out of the
    ground rather than one floating over it. `SKULL_REST` is HIGHER than
    `SKULL_LOW`, which looks wrong and is not: by the time it lies down
    it is pitched a radian and rolled another, so the dome has swung
    under the root and the rig reaches 2.6m below it. If the rig's
    proportions change, re-measure — traverse it, apply each mesh's
    `matrixWorld` to its bounding box, and compare the lowest point to
    `heightAt`. And the phase-2 STANDOFF is part of the same question:
    the thing is three metres across, so what it hovers at is also how
    much of the lens it fills. At 3.4 it blanked the screen.
  - **The light in a socket must stand PROUD of the socket's own sphere.**
    Put the eye at the same place as the dark ball and the ball draws over
    it and the skull has empty eyes. It is Basic and additive so it holds
    its brightness in the dark — and so it must never be a `bladeMesh` or
    anything else that writes `emissive` (see the wand's orb).
  - Everything summoned goes back to its hole on `reset()` (a `wait`
    state, the Fallen One's pattern) rather than following the pilgrim to
    the bonfire, and clears `engaged` so the bar goes away with it.
- **`player.floored(fx,fz,dmg)`** is the knockdown, and it is the only
  thing in the game that takes the pilgrim off his feet. `FLOOR`
  (`AIR/LAND/RISE/DUR`, beside `poseStagger`) is the timing; `poseFloored`
  is the pose; `iframes()` covers it from `LAND` to the end, and it
  refuses to start if `takeHit` came back `dead`/`iframe`/`immune`, so it
  is never a way of surviving something lethal. The RISE is the cost and
  must stay the longest leg — two hands working in turn would otherwise
  be a wall rather than a fight.
  It writes `root.rotation.x`, which nothing else for the living hero
  does except `poseFall` — so the root's pitch is put back to 0 every
  frame he is in neither state, right after `root.rotation.y=this.facing`.
- **The "Computed radius is NaN" console flood was `thorStrike`'s bolt.**
  Trapped by patching `BufferGeometry.computeBoundingSphere` and reading
  the stack: a 15-vertex position-only `Line` called from
  `Frustum.intersectsObject` — which is `boltLine`'s `base`
  (6 + 8 + 1 points) and nothing else in the game. One non-finite point
  takes that geometry's bounding sphere to NaN and three.js then prints
  from inside frustum culling, every frame, for as long as the effect
  lives. The producer was never reproduced — the likeliest is
  `bladeTrail.tip()` read through a rig the ragdoll or the melt has just
  posed — so the guard is at the two boundaries where a bad point does
  damage: `tip()` falls back to the pilgrim's own chest when its answer
  is not finite, and `boltLine`/`boltArc` refuse to build a geometry from
  one. If it ever comes back, patch `computeBoundingSphere` again and
  read the vertex count: it names the producer exactly.
- **CUTSCENES (`CUT`, `cutPlay`, `updateCut`, and the four `cut*`
  functions beside them).** A scene ANIMATES NOTHING: every boss already
  had an entrance and the cutscene is a camera track over it. Do not add
  poses for one.
  - The world keeps running; only the PILGRIM is suspended. The input is
    zeroed in `frame()` right after `Input.poll` (after the one press that
    matters — any of it skips), `takeHit` returns 'immune', and the POISON
    tick is gated too because it is the one damage that does not go
    through `takeHit`.
  - **`cutSubject(e)`** is what holds a thing's fire during its own scene
    — five sites, one per attack-selection — and `cutHold()` pins the
    scene's things in x/z after the enemy update loop. Both are needed:
    without the pin the Fallen One closes to three metres and the shot
    framed on where it was ends up looking past the pilgrim's shoulder;
    without the gate the Warden swings a greatsword through its own
    title card. Only translation is undone — the entrance still plays.
  - **The four beats are the shape, and they are not negotiable**: the
    PLACE (low, before anything), the RISE (the eye at its feet craning
    up its whole length — the one shot that says how big a thing is), the
    ROAR (close on the head, its own voice, `e:'in'` so the move gathers
    and then lunges at the lens), and the NAME. Beats 3 and 4 are one
    move split in two: the push in and the settle back out of it.
  - **The card is two pieces in two stages.** `epithet` on a shot raises
    the small line and draws the rule; `title` lands the NAME below it,
    one `<i>` per letter at 42ms apart, on `AudioSys.nameSting()`, with
    `#cine.named` darkening the picture. Epithet ABOVE, name BELOW, name
    much larger — that layout IS the reference, do not flip it back.
  - An introduction plays over SILENCE (`setMusic(0)` while `CUT.on`) and
    the theme arrives with the card — the Warden's `bossMusic(1)` moved
    out of `startBossFight` into the scene's `then`.
  - **A shot's bearing is measured from the PILGRIM'S LINE, not the
    world** (`CUT.base`, taken once at `cutPlay`): a=0 is between him and
    the thing, looking it in the face. Absolute bearings introduced the
    Bell-Called by the back of its head. `y` in a shot is the eye's height
    above the SOIL; `l` is the look point above the thing's middle.
  - The cut camera obeys the same two rules the follow camera does — held
    inside the world, then walked out from what it is LOOKING AT and
    stopped at the first stone (`camStone`) — or a cutscene is the blank
    screen with a name on it.
  - In first person the body is put back whole (`syncFpsRig` unmasks it)
    and the gun viewmodel is hidden, because the eye has left the helm.
  - `cutEnd` calls `camSnap()`: a hard cut back to the follow camera, not
    a glide across the field. And a scene cannot outlive its run —
    `updateCut` ends it if `G.mode` stops being 'play'.
- **The camera is clamped inside the world, and it has to be.** It rides
  BEHIND the pilgrim, so at the rim it ends up outside the hexagon where
  the ground mesh has fallen away — but `heightAt` out there still answers
  with the soil the field *would* have had, so it was parked half a metre
  above nothing with the drop-off filling the lens. Uniform green, HUD
  fine, seventeen hundred draw calls all of them behind the wall. The
  clamp is `HEX_AP-2.6` on the field and `|x|<20.5` on the path — and the
  two must stay separate: the path is a corridor whose z runs far past the
  hexagon, so applying the hex planes there would drag the camera off the
  pilgrim entirely.
  **AND THE HEXAGON WAS ONLY HALF OF IT.** The same blank screen came
  back in path/survival, and the cause was the CATHEDRAL: the camera
  rides behind her, so a stride outside a wall puts it inside that metre
  of ashlar, and inside the nave against the north wall it is out in the
  graveyard looking at the back of the stone. Only the Warden's fight
  guarded it (`G.bossActive` clamps the camera into the nave), so it bit
  on the path — where every tile can carry a cathedral — and on the field
  once the Warden was dead. The fix is `camStone(x,zl)` (the wall shell in
  the building's own frame, with the portal cut out — the south face on
  the field, BOTH ends on the path) plus a walk along the line from her
  head to the wanted camera spot, stopping at the first stone. No phases
  and no special cases: the door, the stair and the wall are one question.
  Measured over 648 legal placements × 8 headings: field 42 → 0, path
  52 → 0. The path camera's z is also held inside the tiles that exist,
  or it hangs over a stretch that has been torn down.
- **A body that has gone over the brink has no floor for its CLOTH
  either.** `stepSheet` takes its floor from `root.position.y`, and the
  ragdoll keeps the root planted on the ground while the hips fall — so
  the pinned row went down with the body while every free stitch was held
  at the cliff top, and the tabard drew as one teal streak the whole depth
  of the fall (measured: 19.97m at three seconds, exactly the fall).
  `ragFree` sets `rig.noFloorCloth`; a rebuild clears it.

- **FIRST PERSON is a switch, not a mode** (`setPov`, `FPS`, `GUNS`,
  the section headed FIRST PERSON just above `updateHUD`). It lives inside
  the field and the path alike; the old title-screen "fps mode" button and
  its note are gone. Traps, in the order they bit:
  1. `const FPS` is declared beside `G`, ABOVE `player`, because
     `player.rebuild()` (run from `init()` at boot) asks `FPS.on` whether to
     hide the body. The module itself sits below the camera code, and
     `fpsRespawn()` (called from `respawn()`, also at boot) is a function
     DECLARATION reaching `GUNS` — fine only because the module's line is
     above `player.init()`. Do not move either.
  2. **The eye is at 1.74 m** (`FPS.eyeY`), INSIDE the pilgrim's own head.
     Measured, the hero's head box runs 1.56 to 2.08 above the soil and the
     crown is 2.08 — so the old 1.42 was thirty centimetres below his chin
     and the view read, correctly, as coming from the belt.
     It was 1.42 because of a note saying that at 1.58 every level shot
     passed over a hollow's skull. **That note is stale and the spheres
     have since changed.** Re-measured on a standing hollow: head
     1.69..2.53, trunk 0.55..2.09, hips 0.06..1.40 — they OVERLAP, and a
     level ray connects at every height from 0.2 to 2.1 (body up to 1.7,
     head above it). There is no gap to fall through, and 1.74 sits just
     under the head band so a level hip shot still takes the body rather
     than handing out free headshots. If you move it again, re-measure the
     spheres first: `BP.gunSpheres(e)` and a level `hitscan` at each
     height is the whole test.
  3. The viewmodel is a child of `camera`, so `buildViewmodel` does
     `scene.add(camera)` — nothing else in the game ever put it there.
     Its materials are `lam()` (Lambert had no `flatShading` in r128, and the r187 line keeps it without effect;
     it once logged a warning, and now says nothing).
  4. **Hiding the body is two transitions, not a per-frame rule**
     (`syncFpsRig`): hidden while alive in first person, shown once on
     death. A per-frame "visible while dead" would fight `meltHero`, which
     hides the corpse for good when the melt finishes.
  5. `gunRay`'s screen-right is `(cos yaw, -sin yaw)` — the same mapping
     the stick uses (the note at the top of `player.update`). Forward is
     `(-sin yaw, -cos yaw)`, so the body's facing is `camYaw + π`, set at
     the top of `player.update` every living frame in first person.
  6. `hitscan` tests the horrors' spheres analytically FIRST and then only
     walks the ray as far as the nearest of them; obstacles, wall segments
     and breakables are closest-approach tests, the soil and `camStone`
     are stepped. The muzzle flash is a sprite plus `G.glowFlash` — NEVER
     a light (see LPOOL).
     **THE FLASH IS DEPTH-TESTED AND THE GUN IS ALLOWED TO HIDE IT.** That
     note used to say the opposite — that `depthTest:false` was not the
     bug, that turning the test on had been tried and the flash vanished,
     and that the answer was to shrink the sprite. What it actually
     produced is what a player reported: a lit ORB sitting on the
     receiver, drawn through the gun, in the middle of the sight picture.
     Measured by rendering the frame twice (the sprite lit, then at
     opacity 0) and differing the two — which is how to count ANY effect's
     own pixels:

       depth test on, HIP    deagle 72% of its pixels kept, m4 72%,
                             spas 79%, sniper 73%, ump 43%
       depth test on, AIMED  deagle 0, m4 0, ump 0, spas 35%, sniper 0

     So the old note had the aimed case right and the reason wrong.
     Nothing is in FRONT of the muzzle — the sprite already sits at the
     gun's own frontmost point, and moving it 3, 6, 10 and 16cm further
     forward was measured and changes nothing at all. What covers it is
     the BARREL ITSELF: down the sights the eye is nearly on the bore, so
     the tube between the eye and its own end covers a disc centred on
     that end, and always will. That is what aiming a rifle looks like.
     So the sprite is depth-tested, and it is one TRUE size — both
     corrections in `updateViewmodel` (`camera.fov/VIEW.fov` and a
     `lerp(1,.5,ads)` halving) are gone, because both existed only to stop
     an undrawable-through disc dominating the aimed picture, and the gun
     cutting its middle out is a better answer than shrinking it. A
     fireball does not get smaller because you brought the sights up.
     **The hip is unchanged to the pixel** (both corrections were 1
     there); aimed, you get a corona hugging the barrel's end, measured at
     0.9–1.5% of the screen on the m4's irons and red dot, 2.3% through
     the ACOG (the narrowest lens, so the biggest), 3.1% on the Desert
     Eagle, and essentially nothing on the suppressed UMP. The sniper
     shows none aimed because `inGlass` hides the whole viewmodel, and the
     RPG shows none in first person at all — its flash is the BACKBLAST at
     z +0.4, behind the eye, which is where a backblast belongs.
     Third person keeps 75%: the pilgrim's own arm now cuts the rest,
     which is right.
  7. The right-thumb gesture is born in mode `cam` when `Input.setFps` is
     on — there is no flick and no tap on that side in first person; the
     dodge is a button, and it writes the same `st.swipe` a flick would.
     `bindBtn` wraps `setPointerCapture` in a try, because a synthetic
     PointerEvent throws there and used to abort the press.
  8. Keys are remapped by `fpsMode` inside `Input`: R reloads (it was
     sprint), Shift sprints (it was roll), Space dodges (it was strike), J
     fires, L aims, Q/1–3 swap, F zooms. The mouse is taken with pointer
     lock on the first click of `#controls`.
  9. Dormant hollows within 36 m rise early and `patrol()` when the eye is
     in the helm (`roseToPace`, half of them by `paceRoll`, never an
     ambush or the boss); `gunHit` turns a pacing one to `chase`, since
     `takeHit` alone only wakes the dormant.
  10. The `ammo` drop is in `ELEMENTS`/`DROP_FACE` so `spawnElemDrop`
      needs no special case; the drop cap is 6 in first person, 4 otherwise.
  11. **The ADS position is computed, never hand-tuned — ALL THREE AXES
      now.** `applyAttachmentTo` sets each gun's `ads` from the sight's own
      geometry: `y` from `sightH[att]*scale`, which puts the sight line at
      the screen's centre exactly, and `z` from `-(ADS_EYE +
      sightZ[att]*scale)`, which puts the EYE a fixed distance behind the
      rearmost point of whatever sight is on the rail. `sightZ` is measured
      off the model at build (`Box3.setFromObject(g[k]).max.z`, taken
      BEFORE the scale is applied, since applyAttachmentTo multiplies by it
      the same way it does for the height). The hip position is the only
      free number left.
      `adsZ` used to be typed in per gun and every one of them had drifted
      long: measured eye-to-rear-sight, the pistol sat at 0.34m, the rifle
      0.40 and the shotgun 0.47 — arm's length, not a cheek weld, and it
      read exactly like that. `ADS_EYE` is .26 for every gun and every
      optic, so each combination presents the same sight picture. A real
      cheek weld is nearer still (about a hand's width); at that range the
      receiver fills half the screen, which is why no shooter uses the true
      figure either.
      **Do not "fix" the geometry that ends up behind the near plane.** At
      .26 the stocks of the UMP, the SPAS and the RPG pass through the eye
      (nearest vertex −0.07m at rest, a little more under recoil, since the
      kick adds to z). It is the stock, it is off the bottom of the frame,
      and nothing of the cut is ever on screen — verified per gun, at rest
      and mid-recoil. Lowering `camera.near` to avoid it would cost depth
      precision across the whole world for a sliver nobody sees.
      `ADS_EYE` is .205 now, matched against reference shots rather than
      taste: measured off a CoD ADS frame the weapon covers about 0.37 of
      the screen's width and 0.58 of its height, and off a CS hip frame
      about 0.5 by 0.44. Ours read 0.21 x 0.53 and 0.26 x 0.40. The way to
      check this is to project the viewmodel's vertices through the camera
      and take the on-screen span — not to eyeball it.
      **`VM_GUN` (1.08) is the other half of that.** The models are slimmer
      than a shooter's — a real handguard is a fist thick, ours is a box —
      so the viewmodel is SCALED rather than dragged nearer: moving it
      closer buys the same size with savage foreshortening, the receiver
      enormous and the muzzle tiny, which is not what the references look
      like.
      **And `V.adsZs` is why nothing is cut in half — BUT WHAT IT ACTS ON
      IS THE WHOLE TRICK.** Bring a gun that close and its own stock ends
      up behind the eye: the near plane slices the receiver and you are
      aiming at a flat grey lid (it did, on the UMP and the SPAS). Every
      shooter answers this with a separate, narrower weapon FOV, which is
      the same thing as flattening the model along the barrel — so parts
      are scaled down in Z as the sights come up (`splitAds` moves them
      into `V.aft`, which is what `adsZs` scales).
      **A part goes in the aft group only if it would reach BEHIND THE
      NEAR PLANE** — `P`, that limit expressed in the gun's own units —
      and NOT merely because it sits behind the sight. The first pass used
      the sight as the line, and since a receiver straddles its own rear
      sight it put the RECEIVER in the squashed half: crushed to 29% it
      became a featureless wall a hand's width from the eye, and the aimed
      picture read as a slab with a sight on it. That was the whole of the
      "silhouette" complaint; the rest was decoration.
      The pivot `Q` is the frontmost point of whatever does have to
      squash, so those parts stay joined at the front and only their tails
      come forward: `zs = (P − Q)/(R − Q)`. Verified after the fix: every
      gun, every optic, zero vertices behind the near plane at full ADS
      (it was 132 on the SPAS), and the receiver, rail, handguard and
      barrel all keep their true depth.
      **A ray probe is how you find out what is actually filling the
      picture** — `Raycaster` from the camera through a few NDC points
      into the viewmodel, printing each hit's box size, position and
      whether its parent is `aft`. Do not guess at a slab; ask it. (And
      when a bright shape turns out not to be on the gun at all, it is the
      cathedral's steps behind it. Dump every mesh's box size AND its
      material colour before theorising about light.)
      **WHAT AN AIMED OUTLINE IS MADE OF**, worked out against a reference
      frame on the UMP and true of all of them — three things, and only
      one is the sight:
      1. the receiver's TOP running away from the eye, a trapezoid wide at
         the bottom edge and narrowing to the sight. How much of it you
         see is set by how far the eye rides ABOVE that face — which is
         the REAR SIGHT'S HEIGHT. 25mm is a sliver and reads as a wall;
         the UMP's drum puts it at 57mm.
      2. receiver BETWEEN the eye and the rear sight, or there is no
         trapezoid at all. The sight can only come as far back toward the
         eye as `P` allows (z=.04 on the UMP, 7cm of rail behind the
         notch): past that the receiver goes in the aft group, and a
         squashed receiver with an unsquashed sight pulls the model apart
         at the seam — the sight ends up floating behind the receiver's
         own end.
      3. the receiver must END somewhere before the eye. A box seen
         end-on presents its square rear face as pure dark mass, and the
         nearer it is the more of the screen it owns; the UMP's receiver
         stops at the notch and the tail carries on behind it.
      Values: three steps up the gun (body, top face, rail) plus light
      ticks on the rail's teeth, and all of it a value ABOVE black — a
      black gun under a noon sun is a silhouette with nothing in it.
      **THE HIP CARRY IS THE OFFSET AND THE ROLL, NOT THE YAW.** The guns
      were first held nearly parallel to the view and read as a thin
      sliver end-on; the answer looked like yaw, so they got `hipRy` +.26
      (15°). That is wrong, and it is wrong in a way you can measure: the
      BARREL'S OWN VANISHING POINT — project the gun's −z axis through the
      camera — sat at NDC −0.22, eleven per cent of the screen's width
      left of the crosshair. The gun was visibly pointing somewhere the
      rounds do not go, which is exactly what "it looks like you're
      shooting to the side" means.
      What a shooter's hip carry actually is: the weapon offset right,
      ROLLED, and pointed very nearly straight forward — the diagonal you
      see is perspective, the near end (the stock) far to the right and
      the far end (the muzzle) converging on the vanishing point. So
      `hipRy` is +.05 or so, `hipRz` about −.15, and the offset came in
      from .19 to .12. Measured: barrel vanishing point −0.05, muzzle at
      +0.07, and the gun still covers 0.47 x 0.43 of the screen.
      If a gun ever looks like it is aimed off to one side, measure the
      vanishing point before you touch anything.
      **AND THE RUNNING CARRY COMMITTED THE SAME SIN AT TEN TIMES THE
      SIZE.** The sprint pose was `+sr*.35` pitch, `-sr*.5` YAW and
      `+sr*.3` roll, and it was never measured. Projected: the barrel's
      vanishing point sat at NDC **(+0.42, +0.54)** with the barrel
      **31.7 degrees** off the camera's line — identical on the M4, the
      UMP and the Eagle, because the pose is shared. That is a rifle
      pointing up and to the RIGHT while its rounds go dead ahead down the
      crosshair, and you can fire the whole time: sprinting is the `free`
      state and nothing stops the trigger.
      Two halves to the fix, and both were needed.
      1. **The carry is sold by the ROLL and the DROP, never the yaw** —
         the hip's own lesson. A rotation about the barrel's own axis
         changes the posture completely and moves the aim point not at
         all, so the CANT does the work (`+sr*.62`); the muzzle goes DOWN
         (`-sr*.17`, and note the sign — positive pitch RAISES it here,
         which is what had it aimed at the sky), and the yaw is `-sr*.09`,
         a fifth of what it was. Measured after: **9.9 degrees** off, the
         vanishing point at (+0.03, −0.26) — just under the crosshair,
         where a lowered weapon belongs. The gun covers 7% of the screen
         running against 20.6% at rest, low and to the right.
      2. **The trigger takes the weapon OUT of the run** (`GUN_READY`,
         `FPS.readyT`, read by `updateViewmodel`). Nothing used to, so the
         first burst out of a sprint was fired from the carry. Held down,
         the pose comes out over about three tenths of a second and the
         barrel goes 9.9 → **3.5 degrees**, vanishing point (−0.04,
         −0.06): back on the crosshair, which is where the rounds go. It
         eases back in when you let go.
      **If a viewmodel pose is ever added or changed, project its barrel.**
      Every one of these faults looked fine in the source.
      Every viewmodel motion (bob, idle sway, look-lag) is
      scaled by `(1-ads)` so the sight is true when it is up. The hurt
      flinch is the one thing that still dips it, on purpose.
      **NOTHING BUT `updateGun` EVER SHOWS THE VIEWMODEL, AND ONLY
      `syncFpsRig` PUTS IT AWAY.** `updateViewmodel` runs inside
      `updateGun`, which a blade never calls — so a viewmodel raised once
      stood on the screen for ever under a blade, with every gun in the
      rack showing at once because none had been picked. That one line is
      in `syncFpsRig` now, where what is shown behind the eyes is decided.
  12. **THE SIGHTS CAP YOU TO A WALK; THEY DO NOT COME DOWN WHEN YOU
      MOVE.** `updateGun` used to carry
      `if(P.sprinting&&P.moveAmt>.5)FPS.adsOn=false` — "a sprint comes off
      the sights" — and on a THUMBSTICK that is the same sentence as *you
      cannot aim and move*. Nothing else gates movement while aiming; the
      stick's own DEFLECTION is what decides a sprint (past .78), and a
      thumb shoves a stick to its edge, so a player who aimed and then
      walked lost the sights every time. Measured before: holding the
      sprint with the sights up gave `ads 0, spd 7.2`.
      `adsWalk()` (a function DECLARATION beside `FPS`, reaching `gunHeld`,
      which is why it must not be a const arrow) is read in the hero's
      `free` state and forces `run` false while the sights are up. After:
      `ads 1, spd 4.3, sprint false` — the sights hold and you walk, which
      is what a shooter does. The sprint is untouched everywhere else:
      verified 7.2 with a gun and no sights, with a blade, and in third
      person.
  13. **THE CROSSHAIR IS SIZED IN THE SCREEN'S OWN MEASURE, AND IT STAYS
      THAT WAY.** `updateGunHud` computes the gap as
      `tan(cone) * (innerHeight / 2tan(fov/2)) + g.gap` — the cone
      projected through the screen's height, plus each gun's small pixel
      floor at the closed end. Measured, it holds 3.3% of the height at
      844x390 and at 760x428, and 2.7% at 1600x900 (the drift is the
      floor). The holo reticle's ring is `vh` for the same reason and
      reads exactly 7.0% at every size. **This was played and asked for by
      name — do not convert either to fixed pixels, and do not scale them
      with the weapon when the viewmodel changes size.** The crosshair
      belongs to the cone, not to the gun.
      **The cone is the hip's** (`coneNow`: `spread*(1-ads)`, 0 past
      `ads>.9`); on the sights the ray is the camera's forward and nothing
      else, and the crosshair is hidden past `ads>.8`. Recoil moves the
      EYE (`FPS.pitch`, `G.camYaw`) plus a settling share (`FPS.recP`);
      the viewmodel's kick is cosmetic. `gunRay` reads the camera matrix
      from the LAST update, so the kick applied in `fireGun` never bends
      the shot that caused it.
  14. The right trigger (`#fbFireR`) has its own pointer handling, not
      `bindBtn`: its drag feeds `camDX/camDY` and translates the button.
      The left trigger is a plain `bindBtn`.
  15. The UMP is `suppressed`: `AudioSys.gun('ump')` is a thump with no
      crack, the flash sprite is a third the size, and the halo flare is a
      quarter. Do not give it the eagle's report back.
  16. **The view and the weapon are separate now.** `FPS.on` is the eye's
      place; `gunHeld()` (`isGunKey(LOADOUT.weapon)`) is what is in the
      hands. `GUNS` holds six and `HERO_OPTS.weapon` lists them beside
      the blades. `updateGun` runs in EITHER view when a gun is held (in
      third person the tap is the trigger, `chargeHeld` the automatic's,
      and `gunAimBase` aims at the eye's mark). A BLADE has no viewmodel
      in either view: the pilgrim's own body is the animation, masked
      down to what the eye is not inside of. `Input.setBlade` tells the
      input a blade is held, so the right thumb keeps the third-person
      gesture behind the eyes instead of becoming the look.
  17. `buildGunModel` is a function DECLARATION and touches neither `GUNS`
      nor `FPS`: `makeKnightRig` calls it at boot when a saved loadout
      holds a gun, long before the module's consts exist. `isGunKey` is a
      declaration for the same reason. The rig's gun is the same model
      turned `rotation.x=-π/2, z=π` (barrel down the hand's -y, the way a
      blade hangs) — measured: muzzle 1.16 m ahead, sights up.
  18. **The gun materials are SHARED** (`gunMats()`) between the rig, the
      viewmodel and the pause portrait, and `player.flash` sets every hero
      emissive — so no gun material carries an emissive floor (the gold had
      one; it was wiped by the first blow and the portrait went red).
  19. Reserves are BY CALIBRE (`FPS.res[cal]`, `CALIBRES`); a magazine is
      the gun's own (`FPS.ammo[key].mag`). `resOf`/`setRes`, never the
      object directly.
  20. `hitscan` asks each horror's spheres in ORDER — head, then a limb,
      then the trunk — and the first the ray passes through takes it; the
      trunk's sphere is generous and wraps the others, so a nearest-t rule
      never reached a skull or an arm. `popHead`/`popLimb` park hp at 999
      across `severLimb` (which kills at zero and would double-count the
      marrow); `severLimb` takes `armR` now as well as `armL`.
  21. Holes are one buffer (`HOLES`, 80 quads, `punchHole`) placed by a
      Raycaster over `world`'s meshes minus the soil (`surfaceHit`);
      wounds (`woundEnemy`) are quads ATTACHED to the bone they struck,
      capped six a body and forty in all, and `clearWounds` runs in the
      hollows' `reset`. The rocket (`fireRocket`) marches `hitscan` a step
      a frame and `rocketBurst` throws a killed small humanoid into
      `scatterBones` with `crumbled` set, the katana-slice path, so
      `pruneFallen` buries it.
  22. **COVER IS THE OCCLUDER'S OWN CROWN, AND IT USED TO BE A CONSTANT
      PER KIND.** `hitscan` blocked a ray at `heightAt+2.4` for any wall
      segment, `+1.4` for any other obstacle (`+5.5` for a tree) and
      `+1.5`/`+2.6` for a breakable — numbers that have nothing to do with
      the thing standing there. Measured on seed 7: ruin walls run 1.31 to
      2.18m, so **every one of them ate rounds a metre above its own
      crown**, and a hollow's skull plainly showing over a wall could not
      be shot. A slab grave is 0.19m and stopped everything under 2.4. The
      same constant ran the other way on the colonnade: an 8.6m pillar was
      see-through above 1.4m.
      `addObstacle(x,z,r,stone,top)` and `addWall(...,stone,top)` take
      `top` — the WORLD y of the crown, not a height above anything — and
      `hitscan` reads it, falling back to the old constants only for an
      obstacle that forgot to say. A breakable takes its own from
      `b.obs.top`.
      **AND IT BROKE THE BELL, WHICH IS THE TRAP WORTH KNOWING.** Every
      breakable ALSO stands as a solid obstacle (bodies have to be pushed
      out of it), and `hitscan` tests the obstacles in an earlier loop than
      the breakables — so the obstacle sets `bt` at that same `t` and the
      breakable's own `if(t>=bt)continue` then skips it. It never showed
      before because the obstacle's constant was a LOW 1.4m and a round at
      chest height sailed over it into the breakable behind; give the bell
      its true 2.05m crown and the obstacle catches the round first,
      `hitscan` answers `stone`, `gunHit` never reaches
      `strikeBreakables`, and the thing stops ringing. Measured: a level
      shot from six metres read `stone(obs r=1.5)` where it had read
      `break(bell)`.
      Every breakable now goes through **`addBreakable(b)`**, which tags
      `b.obs.brk`, and `hitscan`'s obstacle loop skips anything tagged: the
      obstacle is the BODY'S business, the breakable answers for the
      bullet, and both carry the same crown. `breakPew` removes the pair
      together so the tag cannot outlive its obstacle. Verified end to end
      through `fireGun`: three rounds, tolls 0->1->2->3, the Bell-Called
      summoned. Verified over 178 field occluders and 68 on the path:
      **0 still block a shot 20cm over their own crown**, and what passes
      through their middle is unchanged. `BP.obstacles.filter(o=>o.top==null)`
      must stay empty — **anything new that calls either producer has to
      pass its height**, or it silently becomes a 2.4m wall again.

- **THE GUN OVER THE SHOULDER WAS THE LEAST-FINISHED THING IN THE GAME,
  and `updateGun` running in both views hid it.** Everything worked; almost
  nothing was FINISHED. Audited, in the order it was found:
  1. **`FPS.kick` never came down.** Its decay lived in `updateViewmodel`,
     which only runs behind the eyes — so over the shoulder the first round
     set it to 1 and it stayed there (measured: 1.000 five seconds later).
     `poseGunCarry` reads it, so the pilgrim's firing arm FROZE in the
     recoil pose for the rest of the run. The decay is in `updateGun` now,
     where both views reach it. **Anything a gun owns belongs in
     `updateGun`; only what the VIEWMODEL owns belongs in
     `updateViewmodel`.**
  2. **The hip's cone had no ceiling.** Measured on the M4, a magazine held
     down opened it 2.0 → 15.4 degrees — a two-and-a-half metre circle at
     ten. Behind the eyes you bring the sights up and zero it; over the
     shoulder there was no aim at all, so **half the rounds missed a
     standing hollow at nine metres** (10/20 measured). `SPREAD_CAP` (2.6)
     is a multiple of the gun's own resting cone, so it scales with the
     weapon: the M4 now tops out at 3.9 degrees.
  3. **There was no aim over the shoulder.** `canAim` was `FPS.on&&...`,
     so the AIM button was not even drawn, `coneNow` ignored `FPS.ads`
     in third person, and nothing the player could do tightened the shot.
     The **BRACE** is the answer and it is the same `FPS.ads` lerp: the
     cone closes, the camera comes IN and to the pilgrim's right, the
     pitch eases toward the horizontal, and the turn slows. Measured at
     ten metres: hip 15/20, braced 19/20.
     **AND THE WHOLE THING HAS SINCE MOVED UP ONE** (`GUN_CAM`,
     `ADS_CAM`, beside `BRACE_SIDE`). What the brace used to be is where a
     gun now RESTS — a rifle never wanted the blade's camera, which rides
     high and looks down at the ground round your feet. Aiming goes on
     from there to a Gears carry: closer still, nearly level, the body
     pushed well off to the left so the whole right of the frame is the
     shot. The two are one move along one axis, so the brace reads as
     leaning into a shot you were already lined up for.
     Measured (camera's horizontal distance / height over the soil /
     pitch / the pilgrim's share of the screen's height and where his
     middle sits across it):
       blade        4.87m / 3.06 / 9.5deg / 0.34h at cx +0.04  (unchanged)
       gun, resting 3.07m / 2.15 / 5.0deg / 0.59h at cx -0.11
       gun, aimed   2.56m / 1.82 / 2.7deg / 0.77h at cx -0.26
     The resting figures are the OLD AIMED ones to two places, which is
     the check that the request was honoured exactly.
     **THE AIMED END HAS SINCE GONE IN AND UP AGAIN**, asked for by name —
     closer over the shoulder and a little higher. Measured UNLOCKED at
     760x428 (which is why the pitches read higher than the locked table
     above; measure one way or the other, not both):
       before  2.76m / 1.95 / 10.9deg / 0.62h at cx -0.45
       after   2.46m / 2.17 / 12.7deg / 0.71h at cx -0.59
     **AND THE LOOK POINT HAS TO RISE WITH THE EYE, or "higher" only ever
     means "tipped further down".** The gaze is `hP+1.35+ADS_LOOK*ads`;
     lifting `ADS_CAM.up` on its own took the aimed lens from 10.9 to
     **15.0 degrees** while the camera climbed and the point it was
     looking at did not — the shot ends up looking down at the pilgrim
     rather than out past him. `ADS_LOOK` carries the gaze up by about
     what the eye gains, so only the vantage moves.
     Note also that `side` FIGHTS `in`: the reported distance is the
     horizontal hypotenuse, so stepping further to the shoulder adds back
     what pulling in took off. `in` went .58 -> .72 (the along-axis
     distance 2.14m -> 1.43m) and the measured figure moved only 0.30.
     The resting end (`GUN_CAM`) is untouched by all of it — verified
     3.07 / 2.15 / 15.4deg before and after in the same harness.
     **A GUN OWNS `G.camPitch`'S RESTING VALUE — NOT THE PLAYER'S THUMB.**
     The two branches above lerp it to .3 for their own reasons and this
     used to lerp against them, so the lens settled wherever the tug of
     war left it — measured 6.1 degrees where .17 was asked for. Both are
     gated `!gunHeld()` now and there is ONE writer. Do not add a second.
     But the first version of that writer ran UNCONDITIONALLY, and a drag
     writes `G.camPitch` in the no-foe branch — so it was hauled straight
     back at 6/s and **you could not look up or down at all with a gun in
     your hands**. Measured, one full drag: a blade's pitch moved +0.258,
     a gun's **+0.000**. It is gated on the same `G.camHeld` the yaw's own
     return uses, so a held camera stays where you put it until you move
     again (measured: .52 held, back to .17 after two seconds of walking,
     `camHeld` cleared), a LOCK takes it (as it does for a blade, which
     never had a drag there), and the AIM overrides both because bringing
     the gun up is an explicit ask for that angle (measured .52 → .111).
     After: blade +0.258, gun **+0.259**.
  4. **There was no mark on the screen.** The crosshair was `-1` unless
     `FPS.on`, so a rifle in third person was fired blind. And the
     screen's CENTRE is the wrong place for it: the round leaves the
     HANDS, a metre and a half ahead of the body and off to one side, and
     goes to the eye's mark or straight along the facing — none of which
     is where the camera points. So the mark is put where the round
     LANDS: one `hitscan` a frame along the same base `fireGun` uses,
     projected, with the gap sized from the cone's real radius at that
     range as seen from the CAMERA (a different angle from the muzzle's).
     Two traps in that: **`project()`'s own z is not the test for "in
     front"** — a point seventy-six metres out came back z 1.0042 and the
     mark was hidden always; ask `camera.getWorldDirection` and dot it.
     And a level round over flat ground meets NOTHING, so the honest mark
     is the horizon, which tells you nothing — it rests at `AIM_REST`
     (22m) and snaps onto whatever the ray meets the moment there is
     something to meet.
  5. **The rig's gun had a muzzle flash and nothing ever showed it**
     (`V.flash.visible` is written in `updateViewmodel` alone).
     `updateRigGun` is the third-person half of the viewmodel: the flash,
     bigger than the viewmodel's because it is five metres from the camera
     rather than half a metre from the lens.
  6. **The recoil now goes through the whole body.** It moved one joint;
     a rifle going off drives the shoulder round and back, takes the head
     with it and is absorbed at the knees. Every joint `poseGunCarry`
     writes is in `SMOOTH_JOINTS`, so the springs give the follow-through
     for nothing — the body rides the shot and settles rather than
     snapping.
  7. **HE TURNED HIS BACK ON WHAT HE WAS SHOOTING AT.** Giving ground
     while firing is the whole of a gunfight, and the body did the
     opposite: past about 115 degrees off the foe a sprint set `runAway`
     and swung the pilgrim round to face the way he was running, so he
     sprinted off with his shoulder blades to the horror while his rounds
     flew out of his back. Measured, a full-deflection retreat at a
     sprint: **180 degrees off the foe, `relF` +1** (the walk cycle
     playing FORWARD) — and the lock dropped at `LOCK_LEAVE` on top, so
     the eye let go of the thing he was shooting.
     Three flags, and the narrowness of each is the point:
     - **`gunWorked()`** — over the shoulder, the brace up OR a round
       inside the last `GUN_HOLD` (1.2s, `FPS.engageT`, set in `fireGun`
       and refreshed by the brace in `updateGun`). It gates the lock's
       LEAVING rule, in both directions: `lockAwayT` does not accumulate
       while the gun is being worked, and working it is one of the things
       that brings a released lock back. Without that half the rest is
       dead code — the lock goes, `foe` is null, and the facing rule it
       guards is never reached.
     - **`gunShoulder()`** — `gunWorked()` with something to point it at.
       It forces `runAway` false, so the body holds square on the foe
       whichever way the feet are going. `relF` goes negative and
       `poseWalk` reverses the stride and leans the trunk back on its own
       (`dir=-1` at `fwd<-.15`); none of that had to be written.
     - **`gunGiving()`** — `gunShoulder()` AND the feet actually going
       the other way (`dot < -.2`, the same test the lock's leaving rule
       uses). This is the one `adsWalk` reads, and it is separate because
       a backwards SPRINT is not a thing a man does: giving ground drops
       you to a walk so the legs have a backpedal to play. **A CHARGE IS
       UNTOUCHED** — sprinting AT something while firing keeps its 7.2,
       which is why the walk cap is not simply hung on `gunShoulder`.
     Measured, seed 7, a hollow pinned six metres ahead, the stick hard
     away: blade 180°/sprint (unchanged), gun idle 180°/sprint
     (unchanged — a retreat is still a retreat), **gun firing 0°, `relF`
     −1, 3.7 m/s**, gun charging in 0°/`relF` +1/7.2 (unchanged).
     First person is untouched by all of it (`gunWorked` requires
     `!FPS.on`): `adsWalk` there is still the sights alone, verified 6.1
     hip-firing and 3.7 with them up.

- **THE BRACE AIMS AT THE HEAD** (`GUN_HEAD_HIP`, `gunAimBase`). Over the
  shoulder there is NO FREE AIM at all — the round goes to the marked
  horror or straight along the facing, and nothing the player does points
  it — so *which part* it goes to is the only aim there is. It was one in
  four for the skull whatever you did, braced or not, which left the brace
  worth nothing but a tighter cone the third-person shot barely had.
  It rides `FPS.ads` now: `lerp(GUN_HEAD_HIP, 1, ads)`, so the hip keeps
  its old one in four and a fully braced round is a headshot. No switch
  and no threshold to sit on — it is the same move as the camera coming
  in. Measured over 400 rounds on a hollow at nine metres: **hip 22.8%,
  half-braced 56.8%, braced 100.0%** (400 of 400).
  - **IT IS FRONT-LOADED, AND THAT IS THE BEHAVIOUR, NOT A FAULT.** 5.56
    and .50 are `strong` calibres, so the first braced round POPS THE HEAD
    — and `gunSpheres` then offers no head sphere, so every round after it
    goes to the body. Measured, six braced m4 rounds at one hollow kept
    alive: **round 1 HEAD (head off), rounds 2-6 body.** That is why
    rounds-to-kill barely moves: m4 on a 70hp thrower, **hip 4.5 (median
    5), braced 4.0 (median 4)**. The brace buys a decapitation, not a
    damage multiplier on every shot.
  - **`steady` is what the MARK asks for.** The mark is one `gunAimBase` a
    frame, so with a random head/body pick it aimed at the skull on one
    frame in four and the chest on the others — a reticle shivering a
    body's height, which `FHUD`'s own smoothing then parked at the AVERAGE
    of the two, pointing at neither. `gunAimBase(o,true)` leaves the die
    out. Measured over 40 still frames, the mark's y is now identical on
    every one: **0.496 at the hip (the chest), 0.937 braced against a
    skull whose centre is 0.92.**
  - **FIRST PERSON IS UNTOUCHED AND CANNOT BE REACHED FROM HERE**:
    `fireGun` passes `base=FPS.on?null:gunAimBase(o)`, so behind the eyes
    the ray is the camera's and nothing else. Verified by wrapping the
    function and firing in first person — **called 0 times**.
  - `popHead` already refuses a boss and a mini, so nothing here can
    decapitate the Warden; and a horror with no head sphere (a crow, a
    heap, something already headless) falls through to the body exactly as
    it did.
  **THREE HARNESS TRAPS, ALL OF WHICH GAVE CONFIDENT WRONG ANSWERS:**
  1. **`fireGun` fires from the RIG'S MUZZLE.** Moving `player.x/z` in a
     harness without updating the rig leaves `muzzleWorld()` at the old
     place, and the rounds go into the dirt — measured `FPS.lastHit
     'ground'` on a shot whose own `gunAimBase` ray hit the foe cleanly.
     Drive real frames between shots (`await new Promise(requestAnimation
     Frame)` inside `page.evaluate`, which can await), or measure
     `gunAimBase` directly with a synthetic origin.
  2. **`FPS.ads` IS A LERP THAT `updateGun` OWNS.** Setting it from a
     per-frame tick is pointless: the game pulls it straight back, because
     the AIM button is not held. Set `FPS.adsOn` — the input — and let the
     brace come up before counting. A whole "braced" run was measured at
     `FPS.ads 0` before this was noticed.
  3. **A burst skeleton is not shootable.** Body hits scatter a hollow
     into a heap, `shootable()` excludes `scatter`, so `gunAimBase` falls
     back to the facing and every further round flies past — a kill test
     that runs to its cap with the target on full health.

- **THE RELOAD IS A PLAN** (`RELOAD`, `reloadPlan`, `startReload`,
  `cancelReload`, `reloadMotion`, `rlArm`, `RL_CARRY`, `MAGDROPS`). It was
  one sine hump on the whole gun plus a magazine sliding down and back,
  and over the shoulder it was nothing at all — `poseGunCarry` never read
  `FPS.reloading`, so the pilgrim stood holding the rifle while the
  counter refilled. Now a reload is built once when it starts: a list of
  timed events in SECONDS (`FPS.rl.ev` — what sounds, when the rounds are
  credited, which prop moves), and the same list drives the sound, the
  viewmodel's parts and hand, the rig's own gun and the pilgrim's arms.
  One table, so none of them can drift.
  - **Four mechanisms, not one.** A BOX (deagle, ump, m4): out, DROPPED
    as a real prop, fresh one up and rocked home, the action worked. A
    TUBE (spas): shells one at a time, each credited as it goes in, then
    the fore-end. A TURN-BOLT (sniper): bolt opened and HELD open, singles
    into the box, bolt closed — so the bolt sound is split into
    `boltUp`/`boltDown`. A ROCKET (rpg): slid down the tube from the
    front, the warhead re-appearing as it seats. The tube's and the
    bolt's lengths are the rounds MISSING, so their `g.reload` is a
    per-round figure.
  - **A tactical reload is the same as an empty one** (by decision), and
    **the ONLY cancel is a dodge** (`startDodge` → `cancelReload`). A swap
    is REFUSED while one runs — it used to be a cancel through
    `gunSwapped` — and death simply ends it. Whatever was credited before
    a cancel stays: measured, a dodge at .65s of an m4 reload left 2 in
    the magazine, a dodge at 1.28s (past the seat) left 30, and a spas
    dodged after two shells kept 5.
    **`gunSwapped()` CLEARS `reloading`, so every caller is a way out of a
    reload, and three were.** `setPov` called it on every change of view
    (the 1ST/3RD button on the HUD and on the pause screen), the pause
    screen's weapon selector (`cycleLoadout`) swapped guns mid-reload
    through it, and so did the Mire's shop. `setPov` now skips it while a
    reload runs (the plan carries across: the viewmodel and the rig read
    the same `FPS.rl`); the selector refuses with a toast; the shop sells
    the gun but does not put it in the hands. Measured: a reload started,
    the view switched both ways and the selector pressed, and each ran on
    to a full 30. **Any new caller of `gunSwapped` must check
    `FPS.reloading` first.**
    The refusal's toast was INVISIBLE on the pause screen: `#toast` sat at
    z-index 8 under the panel (10) and the shop (11). It is 12 now.
  - **The magazines are GROUPS now, and they had to be.** Each mag was a
    body mesh plus separate ribs and a floor plate on the gun, and the old
    animation moved the body alone — the plate stayed in the grip while
    the magazine it closes fell out of it. `magG` (outer, a `vmPart` the
    ADS split may move) holds `magA` (inner, what the reload moves), so
    what `splitAds` does to the outer z is never fought. The pistol's
    travels along `magAxis`, because its grip is raked.
  - **THE CARRY IS A PLATEAU, AND IT COMES UP, NOT DOWN.** The whole
    reload of every gun played BELOW THE SCREEN. Two causes, both
    measured by projecting each gun's own `wellAt` to NDC: the old carry
    dipped the gun down and pitched the muzzle up (both push the well
    under the bottom edge — m4 well y -0.99 to -0.89 for the whole
    reload), and my first replacement was a hump near zero at both ends,
    so the hand went to a well that was still off screen. `RL_CARRY`
    lifts, drops the muzzle and ROLLS the underside to the centre, held
    for the whole reload: now m4 -0.39, ump -0.51, spas -0.33, sniper 0,
    rpg -0.19, all in frame, hands in frame most or all of the time.
    `g.rlCarry` scales it per gun — **the Eagle at .55**, because its
    well is at the REAR of the gun and the full carry put the support
    hand behind the near plane (+0.065 against -0.1); the launcher .75.
  - **THREE SLABS, ALL THE SAME TRAP** (a flat box a hand's width from
    the lens — see the UMP's receiver note): the support hand's forearm
    angled BACK toward the eye (now it hangs down); the hand sent to the
    m4's charging handle at the REAR of the receiver (it works the action
    from the receiver's side, forward of the eye, and only the handle
    mesh travels); and the GRIP hand's static sleeve, a .2 box angled
    back that the lift brought up across the bottom of every reload —
    shorter and hanging down it is still off the bottom at rest.
    **Verified unchanged at rest by the hip-picture measurement: m4 0.48
    x 0.43, ump 0.47 x 0.44 against the documented 0.47 x 0.43.**
    After all three: **0 frames behind the near plane on the m4, ump and
    deagle for the whole reload**; the spas, sniper and rpg still read
    their STOCK there from frame one, which is the documented hip carry
    and not the reload.
  - Sound is once per beat, at its beat: the first version fired `magOut`
    twice (once from `startReload`, once from the plan) and thudded the
    dropped magazine on every bounce. `magDrop` plays on first touch only.
  - **The pose returns exactly.** All seven arm/trunk/weapon channels
    read identical before and after a third-person reload; the barrel
    direction settles to 0.007 (the springs carry the pose for a few
    frames past the fade — a harness that samples at the END reads 0.68
    and is measuring the fade, not a fault).
  - Harness traps: `FPS.vm` is null until `setPov(true)` builds it;
    `wantAds` is gated `!FPS.reloading`, so a reload never happens on the
    sights and an "ADS reload" cannot be measured; a per-trial drop count
    must reset the pool or it counts the last trial's magazine.

- **THE GROUND SHADE** (`SHADOW`, `shadowTick`, `shadeRig`, `shadeRigs`,
  beside `lodUpdate`). Every body stands on a flat black disc, built once
  in the humanoid rig and never touched again. Three things were wrong
  with it and all three were measured before anything was changed:
  1. **IT LEFT THE GROUND.** The disc is a child of the rig's ROOT and the
     root's height carries `rollAir`, so at the top of a roll the shadow
     rose **0.35m into the air** with the body. It is pinned to the soil
     now by cancelling the lift in its own local y — measured 0.02 (which
     is `SHADOW_UP`) at every point of the roll.
  2. **IT WAS AS DARK AT MIDNIGHT AS AT NOON.** The key light runs 1.20 at
     noon down to 0.21 at night and the disc held a flat 0.40 through all
     of it. Now **0.44 / 0.32 / 0.24** at noon / dusk / night.
     **AND THERE IS A FLOOR UNDER THAT, LEARNT THE HARD WAY.** The first
     curve was `.08+.36*x`, which is what the physics says — a weak light
     throws a faint shadow — and at night it reached 0.14, where the disc
     stopped doing the one job it has. Measured by rendering the frame
     twice and differencing it (the disc lit, then hidden), the pixels it
     touches were darkened by 24.6 of 255 at noon, 6.4 at dusk and **3.9
     at night**: under two per cent, a body hovering over the ground. The
     ground is ALREADY dark at night, so a black disc can never take much
     absolute luminance out of it — the share it takes is just its
     opacity, so the floor has to be a legible share and not a physical
     one. `.20+.24*x` reads 24.5 / 7.8 / 6.5 and still softens by nearly
     half from noon to night. **If it is ever re-tuned, difference the
     frame; do not reason from the light's intensity alone.**
  3. **IT NEVER LEANED.** The sun swings from 74 degrees at noon to 9 at
     sunrise, where a real shadow is thrown six times the body's height
     sideways, and the disc sat centred under the feet at every hour. It
     stretches and leans AWAY from the key light now: measured, the offset
     from the feet runs 0.01m at noon to 0.48m at dawn and dusk, the long
     axis 1.00 to 1.80 times the short, and the dot of the offset against
     the light's own bearing is **-1.00 at every hour**, which is the
     check that it leans the right way.
  Three things about the code are load-bearing:
  - **`rotation.order` is YXZ**, so the disc can be spun about the parent's
    up AFTER being laid flat. The parent is the root, which carries the
    body's facing, so the yaw is `SHADOW.az - facing` and the offset is
    rotated back through the facing by hand. Get the order wrong and the
    lean tumbles the disc instead of spinning it.
  - **THE MATERIAL IS NOT SHARED, AND SHARING IT WAS TRIED.**
    `heroifyObject` MUTATES a material in place to give it the hero's
    depth-clip shader — so one material behind every body in the world
    takes that shader the moment the pilgrim's rig is built, and every
    enemy's shadow starts discarding against the hero's depth buffer. A
    float written per body per frame is nothing; that is a bug nobody
    would find.
  - **It writes the CHILD's `visible`, never the root's.** Every corpse in
    the game is hidden with `root.visible=false` (ten sites), so a child
    flag cannot resurrect one. The melt is the one case it does guard,
    because that scales the root and the disc's local units stop being
    metres.
  **What is deliberately NOT done: the disc does not follow the ground's
  slope.** Measured over 1962 spots of real soil (the cathedral and its
  apron excluded, or you measure the plinth's step and get 1.2m), the
  ground under the disc's own rim varies a **median of 4cm, 18cm at the
  ninetieth and 47cm at the ninety-ninth** — under a disc standing 2cm
  proud. Only the steepest hundredth shows it, and tilting costs a second
  rotation composed against the facing every frame. Re-measure before
  deciding it is worth it.
  The whole pass costs **19.7 microseconds a frame at 25 bodies — 0.12% of
  a 60fps frame** — and the draw count is unchanged at 533.

- **THE PACK: THREE THINGS THE HOST NEVER DID, AND ALL THREE THE SAME
  SENTENCE — a horror only ever knew about the PILGRIM.**
  1. **The approach was a straight line on a frozen bearing.** Measured on
     six hollows set on her from a 126-degree arc fourteen metres out: the
     spread was 126 degrees at the start and **126 degrees eight seconds
     later**. Every body held the radius it was born on, so a pack that
     spawns in a clump arrives as a clump and queues to hit you. Neither
     outcome is a decision.
  2. **They walked through one another.** Nothing kept two bodies apart.
  3. **A kill meant nothing.** Nothing in `die()` touched a neighbour.
  `packSteer(e,dx,dz,dist)` answers the first two: the line to the
  pilgrim, BANKED toward the tangent while still out in the open (each
  body carries its own signed `flank`, so half curl left and half right
  and the group opens out with nobody being assigned a position), plus a
  separation push off anything else walking at her. The bank fades to
  nothing inside `FLANK_NEAR` reaches, so the last stride is straight in.
  Measured now: **126 → 205 degrees** of spread while closing 14m → 3.5m,
  closest pair 1.58m rather than stacked.
  `alertPack(x,z,from)` answers the third, from `die()`: dormant within
  8m wakes (never an ambush — that is what an ambush is for), anything
  patrolling or guarding within 12m comes, and a chaser within 7m is
  STARTLED — `startleT`, a third of a second with its head off the
  pilgrim and round to where it happened, at 45% speed, then on from a
  fresh bearing. Measured: 2 of 3 neighbours startled, the pacer went to
  chase. **It is a beat and not a stun on purpose**: a pack that freezes
  on every kill is a pack you take apart one at a time for free, and
  `startleCd` (3.5s) stops a massacre chaining it.
  **The cost is nothing and it was measured**: every live body steering
  against every other is **8.6 microseconds a frame — 0.05% of a 60fps
  frame** at 24 bodies. The two-comparison bounding test before the
  distance is what buys that; keep it.
  **The THROWER stood on one line.** Its band was a rubber band on the
  same radius, so it lobbed from one bearing for ever (measured: seven
  degrees in five seconds) — a ranged thing that never moves is a target
  you can forget about. Its RANGE and its ORBIT are separate now, or it
  ends up pinned on the edge of its own band: it holds `CAST_BAND` within
  a metre and a bit, and works round her the whole time, turning its
  circle after every throw and whenever she closes inside seven metres.
  Measured: 21 degrees in ten seconds at a steady 10.7–11.6m.

- **THE WEAPON BAR WAS LAID OUT AS A 52px CIRCLE, AND IT WAS A
  SPECIFICITY BUG.** `#fpsCtl .btn{width:52px;height:52px}` is (1,1,0) and
  `#fbSwap{width:228px;height:42px}` was only (1,0,0), so the size rule
  the bar wanted never applied: it was drawn as one of the round buttons
  while its own contents — the name, the calibre and the count — ran 95 to
  136 pixels wide. Everything past the first 52 fell outside the panel, so
  the gun's name and its ammunition sat on the bare field with no ground
  under them. The selector is `#fpsCtl #fbSwap` now, which is (2,0,0).
  **If a button in that set ever ignores its own size, count the
  specificity before you touch the numbers.**
  While there: the bar sizes to its contents (`width:auto` with a floor
  and a `min(64vw,330px)` ceiling) because the names are not one length,
  and it carries its own LINEAR background — `.btn`'s fill is a radial
  gradient lit from 38%/32%, which on a bar two hundred pixels wide is a
  bright patch off to one side.
- **THE PLAYER OWNS TWO NUMBERS: `VIEW.fov` AND `VIEW.sens`** (declared
  immediately below `camera`, above everything that reads them, and
  remembered under `bp_view`). Two sliders on the pause screen write them.
  - **A SIGHT IS A MAGNIFICATION, NOT AN ANGLE, AND THIS IS THE WHOLE
    TRICK.** Every aimed field in the game — each gun's `adsFov`, the
    sniper's zoom array, `ATT_FOV`'s 61 and 37 — was hand-tuned against a
    68-degree lens. Store those as absolute degrees and a player who sets
    a hundred-degree field finds his red dot has silently become a scope.
    `FOV_REF` is 68 and `adsFovOf(deg)` reads a stored figure back as the
    POWER it stood for at 68 and re-derives it through `VIEW.fov`.
    Verified: the red dot holds 1.145x at base 60, 68, 84 and 100.
    **Any new aimed field goes through `adsFovOf`.** Writing one straight
    into `camera.fov` is the bug, and it is invisible at the default.
  - `applyFov()` is the one place the lens is put back to rest; the two
    sites that used to write a literal 68 call it now. Do not add a third.
  - **THE LENS AT REST IS `baseFov()`, NOT `VIEW.fov`** (declared beside
    `adsFovOf`). three.js's `fov` is VERTICAL, so a phone held upright
    kept 68 degrees top to bottom and saw about 34 across: the pilgrim
    filled 0.44 of the width. Upright, `baseFov()` re-derives the field so
    the WIDTH sees `VIEW.fov`, capped at `PORTRAIT_FOV_MAX` (100) because
    past that the top and bottom of the frame stretch; `camPortrait()`
    (up to 1.18) stands the follow camera back for the rest. Measured at
    390x844: width share 0.44 → 0.20, and he stands 157px tall against
    151px at 844x390, which is the check that the two orientations now
    agree. Sideways `baseFov()` IS `VIEW.fov`, so landscape is untouched.
    `resize()` calls `applyFov()`. Everything that read `VIEW.fov` as the
    lens at rest — `adsFovOf`, the ADS lerp, the first-person turn, the
    shake — reads `baseFov()`; the LOD reads the SHORT side's field
    (`tan(fov/2)*min(1,aspect)`), which is what a body's size in pixels
    follows. `VIEW.fov` is still the player's number and the slider's.
  - The first-person turn is `.0034*(camera.fov/VIEW.fov)*VIEW.sens` — the
    `camera.fov/VIEW.fov` share is what holds the rate ON THE SCREEN
    steady while the sights narrow, and it must be measured against
    `VIEW.fov`, not against 68, or the setting changes the feel of the
    hip as well. Third person is `.0062*VIEW.sens`, unscaled: it has no
    sights.
  - **A SLIDER STYLED DOWN TO A HAIRLINE IS TWO PIXELS TALL AND NOBODY
    CAN HIT IT.** Put the height on the input (22px, transparent) and the
    hairline on `::-webkit-slider-runnable-track` / `::-moz-range-track`,
    with the thumb pulled up by half its own height. Measured: the hit
    box is 22px, not 2px. And stop `pointerdown`/`pointermove` at the
    input the way `#seedIn` does, or the overlay under it takes the drag
    and the thumb never moves.
- **THE HOST'S DRAW ORDER IS WHAT DECIDES THE MIX, NOT THE WEIGHTS**
  (`hostKit`, `bigLead`, `spawnEnemies`, `pathHost`). A wedge's purse is
  about a hundred and eighty and the cheapest brute-bearing template is a
  hundred and twenty, so ANY cheaper template drawn before one locks the
  big skeletons out of that wedge for good. Raising `brute`'s weight could
  never fix it — measured, the field averaged **0.58 brutes**. `bigLead`
  places one before the weighted draw begins, `BIG_LEAD` of the time, from
  `LEAD_POOL`; it is never run for the south wedge, whose purse is a third
  of the others'. Now: **3.2 brutes, 2.7 throwers, 13.9 hollows, 2.6
  crows** over twelve seeds.
  Two traps came out of it, both measured:
  1. **A lead costs the wedge the casters and the crows it used to buy.**
     Leading with a bare brute took the throwers from 3.00 a field to
     0.50. `overseer` (a brute AND a thrower for the price of the two) is
     in the lead pool for exactly this reason, and the draw loop's floor
     is the CHEAPEST template's price (25, a crow), not the
     second-cheapest — what a lead leaves behind is usually a crow's
     worth and a crow is what should spend it. **The south wedge is barred
     from the crow, so its cheapest is 70, not 25: the loop must `break`
     on an empty option list or it reads `T[undefined].place` and takes
     the whole game down at boot.** (It did.)
  2. **A brute returns LESS marrow for its price than hollows do** (140
     for 120, against 120 for 70), and the host never comes back — so a
     field of brutes quietly sows less marrow against a gate of a
     thousand. It took the thinnest of twelve seeds from 1210 to 1110:
     one brute lost over the rim and the cathedral could not be opened at
     all. `TOTAL` is 1000→1120 to hold the slack (thinnest seed now
     1305). **If you change what a template costs, re-measure the
     THINNEST seed, not the mean.**
  Fewer, bigger bodies is also CHEAPER: a hollow's rig is 41 meshes and a
  brute's 34, and there are four fewer bodies. Measured over four seeds x
  eight headings, **847 draw calls to 546**.
- **The sights are a magnification, and the number is derived, not
  chosen** (`ATT_FOV`): the camera's field is 68 degrees, so a power of N
  is `2*atan(tan(34deg)/N)`. The red dot is **1.15x (61 deg)** and the
  ACOG **2x (37 deg)**; they were 1.38x and 3.17x, and the ACOG's was a
  sniper's magnification with a sniper's tunnel to go with it.
  - **The red dot's housing is the GUN'S OWN.** `applyAttachment` puts the
    modelled optic's sight line at the screen's exact centre, so a drawn
    tube in `#reddot` on top of it is a second housing at the wrong scale
    — it read as a black hoop hanging in front of the rifle. The HUD
    contributes the emitter's bloom and the reticle RING over that same
    point, and nothing else.
    **THERE IS NO GLASS IN IT, AND IT IS ONE HOOP.** The pane went a
    quarter opaque, then a sixth, then a twentieth, and at every one of
    those the answer to "can you see through it" was still no: a pane over
    the exact spot you are shooting at is a pane you look AT. Then it had
    two square hoops with rails between them, for depth — and that read as
    a CUBE sitting on the gun. It is ONE thin rectangle now, wider than it
    is tall the way a holographic sight's window really is, with nothing
    between the sides, and the reticle is a red dot and ONLY a red dot: no
    ring around it, in the model or in the HUD. Do not put back the pane,
    the second hoop, or the ring.
  - **THE ACOG IS OUT OF `inGlass` AND IS A MODELLED SCOPE.** It used to
    take the eye into the lens and put the gun away, which is what a
    SNIPER'S scope does; at 2x it read as a black tunnel with a chevron
    in it. `sightAcog` builds the real thing now — a bell, a body, two
    rings clamping it to its mount, an elevation turret on top and a
    windage turret on the side — out of `vmTube` (open at both ends and
    `side:DoubleSide`, so its inner wall is there and you look DOWN it)
    and `vmRing`. The gun stays under it and the field stays round the
    edges. `inGlass` is the SNIPER'S OWN scope alone now
    (`!!g.scope&&attOf(g)==='iron'`), and `#acog` in the CSS is a
    reticle only — a ring, four ticks and a centre dot over the middle
    of the screen — with no housing drawn, because the housing is the
    model's.
    If the picture through it ever looks like a hole, check that
    `M.tube` still has `side:THREE.DoubleSide`: a single-sided tube seen
    from inside draws nothing and the scope becomes a window onto the
    skybox.
    **ONE BORE, ONE RING.** The body was r .024 with a WIDER eyepiece of
    r .028 behind it, and looking down a tube whose radius steps you see
    the edge of each: two concentric hoops. A scope's body is a single
    bore from the eye to the bell. A flare is free — anything WIDER than
    the bore is outside what the bore already frames and draws no edge of
    its own, which is why the bell may and does flare; only a NARROWING
    adds a ring. If a second hoop ever appears, look for a radius step.
    The power is 30 degrees (2.47x) now rather than 37 (2x): the reason it
    was pulled down to 2x was the tunnel, and the tunnel went when the
    optic became a model.
- **EVERY GUN IS BUILT OUT OF `vmOct`, AND THE FURNITURE FOLLOWS ONE
  RULE.** `GOct` is a unit eight-sided prism lying along z, turned an
  eighth of a turn so its flats land exactly where a box's faces would —
  so `vmOct` is a drop-in for `vmBox` with its four long corners
  chamfered, one mesh, one draw, sixteen more triangles. Every receiver,
  grip, magazine, stock and handguard is one. At this resolution the
  chamfer is the whole difference between a prop and a gun.
  **A piece of furniture cut INTO a surface must be NARROWER than the
  surface and only a step off its colour.** Both halves of that were got
  wrong on the Desert Eagle first time: the slide's serrations were
  drawn .051 wide on a .048 slide in near-black, so instead of cuts in
  gold they were black fins standing off the sides, and the pistol read
  as a yellow blob with holes punched through it. `goldM`/`goldD` exist
  for this — the frame is a step under the slide so the two read as two
  parts, and every cut in either is that part's own colour darkened.
  A rib that stands PROUD (a rail's teeth, a magazine's witness ribs) is
  the opposite and may be a millimetre wider; know which you are making.
  And a detail buried INSIDE its parent renders nothing while looking
  perfect in the source — the rifle's fore-end chequer sat 6mm inside the
  wood for a while. If a detail is invisible, check it is at the surface
  before you touch its colour.
  Measured, first person, gun in hand: the pass costs **22–58 draw calls**
  a weapon (deagle 26→52 meshes, ump 53→78, m4 38→94) and nothing at all
  while a blade is held. That is the price of the detail and it was paid
  deliberately; do not pay it twice by adding more.
- **WHAT MAKES A MODEL READ AS A RIFLE RATHER THAN AN SMG IS PROPORTION,
  NOT DETAIL.** The M4 was covered in furniture and still read as a
  submachine gun, and the reason was a short fat handguard, a stub of
  barrel past it and a tall stubby receiver. What says RIFLE is LENGTH
  FORWARD OF THE HAND: a long slim handguard (.270 now, against .200), a
  barrel carrying well past it to a gas block and front sight at the end
  of it, and a receiver that is LONGER and SLIMMER rather than taller
  (.050 x .048 x .225, against .056 x .060 x .260). It runs 1.00 in gun
  units against the old .88 and nearly all of the gain is ahead of the
  grip. The carry handle went with it — a flat top with one rail unbroken
  from the receiver to the end of the handguard is the modern outline.
  **The lit top FACE must run the WHOLE gun.** It stopped at the end of
  the receiver first time and the trapezoid that gives the aimed picture
  its depth stopped with it, halfway to the muzzle; the handguard carries
  the same `M.grey` strip at the same height (.063–.068) so the band is
  one unbroken fifty-centimetre run receding from the eye.
- **THE UMP'S DECK IS A CHANNEL, AND THAT IS THE WHOLE AIMED PICTURE.**
  The reference frame shows a TROUGH: a raised wall down each outer edge
  of the receiver, their top faces catching the light, and a sunken groove
  between them running away to a small dark sight block. The eye is led
  down the groove. The build before this had it inside out — one bright
  rail raised along the CENTRE with light teeth on it — and a raised
  centre reads as a spine, not as a line to look along. The walls are
  `M.gun` with a 4mm `M.grey` cap each (one lit edge apiece, and nothing
  else on the gun is lit); the groove's floor is `M.gunD`, a step DOWN
  into shadow. The handguard carries the same channel on unbroken, so the
  run is one length from the eye to the front sight.
  **And the gun is DARK.** A UMP is black polymer. The old one laid
  `M.steel` across the whole top face and it rendered as a cream stripe
  the length of the weapon. Light on the EDGES, nowhere else — the same
  lesson the Eagle's gold taught.
  **THE REAR PEEP WAS TWICE THE SIZE IT SHOULD BE**: measured by the M4's
  own formula, `(r_outer/eyeDist)/tan(adsFov/2)`, its hoop covered 43% of
  the screen's height and the aimed picture was a donut with a gun
  somewhere under it. r .0095 / tube .0024 puts it at 26%, and what fills
  the frame is the channel, which is the point.
  **A HOODED FRONT SIGHT MUST NEST INSIDE THE REAR APERTURE, and the test
  is angular, not linear.** The front ring is more than twice as far from
  the eye, so what matters is radius over ITS OWN distance: .0105 at .527
  subtends 0.70 of the rear's clear .0071 at .205. The old front ring was
  .0207 across and subtended MORE than the rear aperture could frame, so
  it filled the hole instead of sitting in it.
  And the drum gets no flat top: at ADS it is the nearest thing to the eye
  after the hoop, and a wide slab there hangs over the aperture.
- **A GUN MAY OFFER A SIGHT THE OTHERS DO NOT** (`SIGHTS`, `attHas`,
  `attOpts`, `g.ring`). `iron2` is a SECOND set of a weapon's own sights
  and only a gun whose `GUNS` descriptor carries `ring:true` has one built;
  the pause screen cycles THAT GUN'S list, so a rifle without a second set
  never shows the row twice. Three things had to stop being hardcoded to
  the original three names: `applyAttachmentTo`'s visibility, the `sightZ`
  measuring loop in `buildGunModel`, and the aimed-field pick (now
  `attFov(g,a)`, which drops anything that is not a dot or a scope onto the
  gun's own `adsFov` — so a second iron set aims at the same field as the
  first, which is what it should do).
  **`attOf` degrades a choice the current gun cannot honour back to
  `iron`.** The attachment is remembered per gun in localStorage, so a gun
  that loses a sight between versions — or a key typed in by hand — would
  otherwise hand `applyAttachmentTo` a name with no group behind it and
  hide every sight on the weapon. Verified: forcing `FPS.att.m4='iron2'`
  reads back as `iron` and the rifle's own irons stay up.
  **THE UMP'S SECOND SET IS A NOTCH AND A RING AND A BEAD** — no hood,
  nothing to look through. The ring stands at the muzzle end and you lay
  the bead on the mark; the field stays open above the sight line, which is
  the whole trade against the drum.
  - **The bead goes in the ring's CENTRE and the front tower must stop
    under it.** The first pass put a tick on the ring's CROWN and ran the
    tower straight up through the middle and out of the top of the hoop, so
    what you actually aimed with was a black post and the point of aim was
    an empty spot beside it.
  - **A THREE-PIXEL PART IS A COLOUR PROBLEM, NOT A SIZE PROBLEM.** The
    render is 383x216; the ring's clear circle is about ten pixels of it
    and the bead is four. At `M.pale` it was four pixels of cream on a pale
    noon sky and read as nothing at all, and there is no room at that size
    for a dark rim wide enough to save it — a shroud fat enough to see
    fills the hoop. It is `M.bead` (amber) now, which separates from a
    bright sky by HUE and from dark soil by VALUE, so it needs neither.
    Measured at (410,231) with the ring dead centre, the bead against the
    picture just above it: 147 at clear noon, 207 storm night, 120 snow.
    A warm DUSK sky is the one case the colour alone does not win (35), and
    it is what the two-pixel dark bezel round the bead is for; check that
    case before trimming the bezel away.
    It is a 4x4 square of the frame — `.0048` in the gun's units, down
    from `.0062`, which at eight pixels read as a blob filling the hoop
    rather than a bead sitting in it.
  - **PROVE A SMALL PART IS MISSING BEFORE YOU MOVE IT.** Hours went on the
    assumption that the bead was being culled, occluded or snapped away —
    it was none of those. Repainting it red showed 48 pixels exactly where
    it should be. Recolour first; it is one line and it answers the
    question outright.
  - **HOW HIGH IT RIDES IS `ay2`, WHICH IS THE WHOLE SIGHT LINE**, and
    there is a HARD FLOOR under it that is worth knowing before you try.
    At ADS the ring is pinned to the screen's exact centre and cannot
    move, so "lower" only ever means the DECK rising toward it — and the
    deck's own crown is the limit. The ring's lowest point is `ay2` minus
    its outer radius (.016), the channel's lit caps top out at .0805, so
    below **ay2 .0965** the deck starts eating the ring's bottom arc.
    Measured at .0925: the lower third of the hoop was gone and the
    picture was solid gun from the middle down. It is .0975 now, which is
    a millimetre and a half of clearance.
    Getting there went .108 -> .0995 -> .0975, and the honest measurement
    is that most of what reads as "the ring is too high" is the TOWER, not
    the sight line: from .108 to .0995 the air under the ring closed
    56px -> 36px, but from .0995 to .0975 the deck came up only two more
    pixels. The tower went 40mm -> 20mm -> 12mm over the same three
    passes and that is what actually changed the picture. If it is asked
    to go lower again, shrink the RING (a smaller hoop clears the deck at
    a lower `ay2`) — do not push `ay2` under .0965.
    The rear notch comes down by the same amount every time, or it rises
    through the sight line it is supposed to sit under.
  **And the REAR is what wants shrinking, never the front.** It sits a
  fifth of a metre from the eye and the front sight is five times further,
  so every millimetre at the back is worth five at the front. A .028 bed
  with .014 posts came up as two black ears filling the middle of the frame
  — a big rear element swapped for a different big rear element. Low bed,
  short ticks, and both BELOW the sight line: the picture is the ring with
  a notch under it, not a notch with a ring in it.
  **A front-only sight is not an option**, however much it might look like
  one: `sightZ` is the REARMOST point of the group and that is what fixes
  where the eye sits (`ADS_EYE` behind it). Drop the rear and the eye lands
  level with the ejection port with the whole gun squashed behind it.
- **AN APERTURE SIGHT MUST HAVE NOTHING BEHIND ITS HOLE.** The obvious way
  to mount a ghost ring is to stand it on a tower, and a tower at the
  hoop's own z fills the aperture with its own material — you aim at a
  solid disc and every number in the model looks right. It stands on a
  NECK that stops at the hoop's OUTER bottom edge (`ay - (r + tube)`), or
  on two legs set outside the outer radius. Nothing may cross the clear
  hole.
  **And how big the hoop is, is MEASURED, not chosen.** The eye sits
  `ADS_EYE` behind the sight, so the hoop's share of the screen's height
  is `(r_outer / eyeDist) / tan(adsFov/2)`. At r .020 the M4's covered
  **55%** of the frame — a tunnel, not a sight. The reference frame's is
  about 24%; r .0105 with a .0028 wall gives 30%, which is the reference's
  picture with enough hoop left for a fourteen-sided torus to still read
  as round. If it wants resizing, compute the share.
  A dark post on a dark background vanishes, so the front post carries a
  `M.pale` bead at its tip — test the sight picture against open SKY as
  well as against the nave, or you will not know whether the post is
  missing or merely unlit.
- **A WEAPON'S MATERIALS ARE NEVER THE WARDROBE'S TO PAINT.** `dressSnow`
  lists every mesh on the rig; weapon meshes are marked `wep` and
  `wearSnow` and `meltHero` skip them outright. They stay IN the list
  because `dashGhost` walks exactly that array and the thief's fade has to
  reach the sword — only the COLOUR is out of bounds.
  The reason is that those materials are not the rig's own: `gunMats()` is
  a memoised singleton shared by the pilgrim's hands, the first-person
  viewmodel AND the pause portrait, and a blade's are shared with its own
  viewmodel clone. Anything written here is written to all of them and it
  STAYS — `rebuild()` makes a fresh rig and hands it back the same cached
  materials. Measured: at 15hp the rifle's material went `#060607` to
  `#3d0706`, in the hands, down the sights and in the portrait at once,
  and the melt would have left one poison-green for the rest of the run
  the same way. `sh=0` was supposed to mean this and did not — it only
  zeroed the SNOW share, while the blood lerp used `1-sh*.45`, which at
  sh=0 is the full tint.
- **GOLD IS A SATURATION RAMP, NOT A VALUE RAMP, AND YOU CAN MEASURE IT.**
  The Desert Eagle read as a yellow plastic toy, and three passes of
  darkening the palette did almost nothing. Sampling the rendered pixels
  inside the gun's own box said why: saturation ran **0.72 / 0.75 / 0.57**
  across shadow, body and highlight — essentially FLAT, which is precisely
  what plastic does. Metal's highlights blow out toward WHITE while its
  shadows stay saturated and go redder. The palette is `goldHi` 0xf2e6c2
  (a cream with a fifth of the saturation left), `gold`, `goldM`, and
  `goldD` 0x4a3410 (nearly brown). Now: **0.77 / 0.80 / 0.24**, median
  216 → 146, spread 108 → 176.
  **If a metal ever looks like plastic, measure the saturation across the
  value range before you touch the value.** Two traps found doing it:
  a filter of `g > b*1.25` silently excludes the cream highlights, so the
  one number you care about never moves; and sampling the whole frame
  measures the sky, which is pale and warm and swamps everything.
  Two model lessons came with it: a darker PANEL laid over a flank stands
  proud of the serrations and buries every one of them — choose the body's
  value, do not paper over it; and a pistol whose slide and frame are the
  same length and height is an equals sign, not an L. The frame is 150
  against the slide's 262 and steps down off it, and the grip is DARK,
  which is what stops the gold halfway down.
- **AN OPTIC NEEDS AIR UNDER IT, AND THE LAUNCHER HAD NONE.** The RPG's
  rail sat straight on a 76mm pipe, so its sight line was barely two
  centimetres over the tube's own crown — and at ADS the sight line IS the
  middle of the screen, so the pipe rose to just under the reticle and
  filled the lower frame. Measured at full ADS, the crown in the near
  half-metre (the part that actually fills the picture, not the far end,
  which converges toward the vanishing point and tells you nothing): NDC
  **-0.26 → -0.58** once it was put on a bracket. When you measure this,
  force `FPS.ads` to 1 first — the launcher auto-reloads off a magazine of
  one, and `FPS.reloading` blocks the sights, so a timed wait catches the
  lerp mid-flight and reads a different number every run.
- **THE BRASS** (`SHELLS`, `shellPool`, `ejectShell`, `updateShells`).
  Fourteen cases in a ring buffer, thrown along the GUN'S OWN right and
  up — which in first person is the camera's and in third the hand's —
  tumbling under gravity, bouncing once off `heightAt` and lying down.
  - Where they leave is **`g.port`**, an anchor group on every gun model
    that each gun positions at its own ejection port. It must stay out
    of `vmParts` (the line in `buildGunModel` that collects the split's
    parts skips it explicitly) or the ADS squash reparents it and the
    brass starts pouring out of thin air.
  - `updateShells(dt)` runs in `frame()` under `G.mode==='play'||'dead'`,
    not inside the play branch: brass in the air does not care that you
    have just died.
  - **A CASE DOES NOT LAND ONCE, AND THAT WAS THE LAST THING WRONG WITH
    IT.** It hits, turns over, hits again and settles, and that short
    irregular run of re-contacts IS what brass sounds like — one tick on
    its own is a pebble, however well the tick is built. `shellDrop`
    plays two or three re-contacts, each quieter, brighter and closer to
    the last. The other half was a 45ms tone at 420Hz put in as "the
    case's mass": a cartridge is twenty grams of thin brass and has no
    mass to hear, and a low tone held that long is a wood block. All of
    its voice is high, dense and inharmonic (1 : 1.71 : 2.43) and over
    inside 25ms.
    **The run is only spent when a case has the air to itself.** A second
    throttle (`_shRun`, 420ms) beside `_shTink`: a carbine throws twelve a
    second and twelve runs of three would be gravel, so in sustained fire
    each case gets its single tick. Measured: one shot → one full run;
    twenty-four rounds held down → 39 sounds, 3 of them runs.
  - **IT WAS A SQUEAK, AND THE SHAPE WAS THE FAULT, NOT THE LEVEL.**
    `shellDrop` was two nearly-pure partials at 3kHz and 5kHz, each held
    around a tenth of a second — a sine that high, that clean and that
    long is a whistle at any volume. A case is mostly IMPACT (a broadband
    tick), its own small mass under it, and a brief ring over the top; the
    ring's partials are 2.37 apart, deliberately INHARMONIC, or the ear
    hears a note rather than metal. Nothing in it runs past 70ms. Shorten
    and lower the partials; never reach for the level.
  - **One sound per case, on its FIRST touch, and throttled** (`_shTink`,
    50ms). It rang on the bounce AND on the lie-down to begin with, which
    at a carbine's rate is twenty-four tinks a second and reads as
    gravel. `AudioSys.shellDrop` is deliberately tiny (peak .045) — it
    must sit under the report that threw it.
  - The rocket has no case: `ejectShell` returns on `g.rocket`.
- **THE RELOAD IS A MECHANISM, IN STEEL — AND THE NOISE BUFFER WAS WHY
  IT WAS PLASTIC.** `metal(t,{peak,f,q,dec,body,bodyAmt,click,nm})` and
  `mscrape(t,{...})` are declared beside `tone` inside the AudioSys
  closure; `rustle`, `slap` and `spring` beside them. Every reload, pump,
  bolt, shell and dry-fire sound is built out of them. `clack` survives
  as a thin wrapper onto `metal` (only `rocketIn` still calls it).
  - **`noiseBuf` IS BROWN NOISE.** Every sample is the last plus a little,
    so it has almost nothing above 2kHz, and every click that filtered it
    at 4–9kHz rendered near silent — what the ear got was the triangle
    tone under each one, and a soft pure tone IS the toy. `whiteBuf`
    (one second of white, built in `ensure()`) is what foley is cut from:
    `noise(...,{white:true})`. **Anything meant to be a click, a scrape or
    a strike wants `white`; the wind, the drone and the rumble want the
    brown.** If a mechanical sound ever goes dull, check which buffer it
    is cut from before touching a filter.
  - `metal` is modal: a white click (highpass 7.2k, 5ms), the strike
    (bandpass round `f`), five resonant modes at `[1,1.52,2.31,3.08,3.92]`
    — inharmonic, which is what a stamped steel part does and what stops
    it being a NOTE — at Q `q` (26), each gain normalised by
    `sqrt(q*24000/fm)` so a sharper mode is not a quieter one, and a
    lowpassed thump plus a small sine for the mass behind it. No triangle
    tone anywhere in a reload. **Do not add one back to "fill it out".**
  - Each stage is a small sequence — a catch releases, a part travels, a
    part arrives and stops dead — and **the arrival is always the loudest
    thing in the stage**: `magIn`'s SEAT, `rack`'s bolt INTO BATTERY.
  - **LEVELS ARE MEASURED IN 10ms RMS, NOT SAMPLE PEAK.** Rendered through
    the whole master chain in an `OfflineAudioContext` (the AudioSys source
    eval'd per sound, `started=true` so no ambient, one fresh context
    each): a reload's loudest 10ms sits at 0.04–0.07 against the M4's
    report at 0.09–0.14 — about half, which is where CoD puts it. The
    sample PEAK of the same sound ran 0.09 to 0.40 across repeats, because
    it is one random spike in the white click; it tells you nothing. The
    reload voices were at the report's level before (`rack` 0.078 RMS,
    peaks over the M4's) and every peak in `magOut`/`magIn`/`rack`/
    `rocketIn`/`shellIn` was scaled by .68. `gunEmpty` was .12 and
    rendered 0.017 — quieter than the hitmarker, for the one sound that
    says you are out — and is .34.
- **A HITMARKER THAT FIRES WHEN YOU HIT NOTHING IS WORSE THAN NONE.**
  `rocketBurst` ended with a bare `hitMark(true,false)`, so EVERY rocket
  flashed the red KILL cross and played the kill's falling pair — at a
  wall, at the dirt, at nothing at all. It is the one piece of the HUD the
  player trusts to say whether the shot counted. The burst now tracks
  `caught` and `slew` across its own enemy loop and reports what actually
  happened. Measured, the three cases: empty ground `''`, a survivor
  caught in it `'on'`, a kill `'on kill'` — where the committed build gave
  `'on kill'` for all three.
  **Any new thing that damages in an AREA has the same trap in it**: the
  marker belongs after the loop, not beside the effect.
- **AN EXPLOSION IS THREE LIVES WITH THREE CURVES, NOT ONE SPRITE THAT
  FADES.** The rocket's burst was a single glow scaled 2.4 → 7.4 over
  three tenths of a second: the largest round in the game looked like a
  muzzle flash on the ground. What reads as an explosion is a FLASH gone
  before you can look at it, a FIREBALL that swells fast and then eases as
  it burns out and climbs, and SMOKE that outlives both and is still
  standing a second later — and the last is what actually says something
  big happened, because it is the only part left when you look back.
  So `puff(colour, s0, s1, dur, rise, opacity, delay)` builds them as
  overlapping lives: a .10s white flash, a .42s fireball, a .60s darker
  heart, and five smoke bodies out to 3.2s, each rising further than the
  one before. The ease is `1-(1-q)²` — fast then slow, which is how a
  pressure wave actually expands; a linear scale reads as a balloon.
  Two rings, not one (a fast bright one and a slow wide one of dust), and
  `WX.flash` so it lights the whole field the way lightning does.
  **`AudioSys.quake()` is allowed here** — CLAUDE.md warns it off
  `ultraThud` because that fires on every swing, landed or not; a rocket
  lands about five times in a run and is an actual explosion, which is the
  one thing that rumble was written for. It is audio only: no hitstop, no
  camera shake of its own.
- **`AudioSys.hitmark(kill,head)` has been wrong in BOTH directions, and
  the answer is neither.** First it was two soft square blips, which the
  .50's own report walked straight over — a hitmarker that cannot be heard
  is the one thing a hitmarker cannot be. Then it was a clack loud enough
  to beat the gun, which beat everything else too: twelve of them in a
  magazine and a firefight is a woodpecker. What a shooter's marker
  actually is: SHORT (~40ms), DRY, and pitched high (a bandpass around
  3kHz) so it sits in a band the gun is not using and cuts through at a
  THIRD of the gun's level instead of shouting over it. Do not reach for
  the peak knob in either direction; reach for the band.
  The three must stay tellable apart at speed: one tick for a body, the
  same pitched up with a thin ring for a head, and for a kill a LOWER
  second tick a beat behind — the falling pair. `hitMark` carries `head`
  through to it and to `FPS.hitHead`, which is what colours the ticks
  gold.
- **The sniper is the one gun the FIELD answers**, and **THE TAIL IS
  DENSITY, NOT A COUNT OF ECHOES.** It was four returns at .14/.30/.52/.80
  — and four discrete events a third of a second apart are four ECHOES,
  which is a canyon, not a field. A field answers the way a room does: two
  or three early reflections you can still pick out, and then the density
  RISES until the returns run into one another and the rest is a wash
  coming down. So it is fifteen returns whose gaps SHRINK (each .72 of the
  last), none loud enough to stand out of the others, over the same total
  length. Each is quieter and DARKER than the last — distance eats the top
  end first, so the filter corner falls with the gain — and only the first
  four carry the low sawtooth, or the bottom end flutters. A long low roll
  runs under all of it. Without that tail a 96-damage round reads no
  heavier than the carbine: the weight of a rifle is in what comes back,
  not in the crack. **If it ever sounds like separate echoes again, add
  returns and close the gaps; do not move the four.**

- **A HOLLOW IS 85 AND A THROWER 70** (`Enemy`'s constructor), five swings
  of the greatsword and four. They were 64 and 52 — four swings and three
  — and at four a hollow is a door you open rather than a thing you fight.
  The brute is untouched at 140: the gap between a hollow and a brute was
  never the problem. Three things are tied to that 85 and must move with
  it: **the Barrett .50's 96 body damage** (it was the bone sniper; the
  KEY is still `sniper`, only the name and the model changed — its claim
  is one shot one body, and a hollow's life is deliberately just under
  it; the Kar98k's 60 is set so a hollow is TWO, and one in the skull), the red-boned
  multiplier (2.2, not 3 — at three a red hollow is sixteen greatsword
  swings, which is the same fight held down twice as long, and it is
  `Math.round`ed or hp lands on a fraction), and the README's gun table,
  which quotes rounds-to-kill. Marrow is NOT tied to it — the templates'
  costs and the cathedral's gate are unchanged, so the field takes longer
  to clear but opens at the same point.

- **THE 1911 IS NOT THE EAGLE IN BLUE, AND `shake` IS A MULTIPLIER.**
  `GUNS['1911']` (key `'1911'`, a string — `isGunKey` names it) is a
  9mm pistol on the UMP's pool: `RELOAD['1911']` is a `box` plan like the
  Eagle's, its `magAxis` is raked .20 to follow the grip, and `rlCarry`
  .55 keeps its short tang off the near plane the way the Eagle's does.
  Its palette is `blue`/`blueD`/`blueHi`/`walnut` in `gunMats()` — blued
  steel is a step DARKER than `M.gun`, not gold, and the panels are the
  one warm thing on it. A cut in the slide is the slide's own colour
  darkened and narrower than the slide (the Eagle's lesson).
  **THE FIRST BUILD WAS THE EAGLE'S SHAPE WITH THE COLOUR SWAPPED**, and
  a player said so. A palette does not tell two pistols apart; SHAPE
  does, and four things carry it: a NARROW ROUND-TOPPED slide (a .030
  body with a cylinder laid along its crown, against the Eagle's .046
  slab with a rib), a FRAME HALF THE SLIDE'S LENGTH with a stub of a
  dust cover, a LONG SLIM NEARLY-STRAIGHT GRIP (rake .20 against .30)
  with an arched housing and a lanyard loop at the heel, and a ROUND
  LOOP of a guard with the barrel showing through a bushing at the
  muzzle. If two guns ever read as one gun twice, change proportions,
  not colours.
  **THE COLT'S REAR SIGHT IS ONE NOTCH.** Two chamfered posts with a
  pale dot each (the Eagle's pattern) came up at ADS as two round-
  shouldered bars with eyes on them; it is a low bed with two square
  ears now, dark all over, and the front bead is the only pale thing in
  the picture. The Eagle keeps its own two posts — those were asked for
  as they stand.
  **THE EAGLE'S TANG.** Its hammer was a rod run right through the slide
  (`vmKnob` .050 across) with a dark block standing off it, and from the
  side it read as a second trigger at the back of the gun. It is a flat
  spur laid back over the beavertail now, in `goldD`, nothing crossing
  the slide, and the beavertail curls back and DOWN (rotation.x −.28)
  instead of standing out flat. Its name is "desert eagle" (`GUNS`,
  `HERO_OPTS`, the weapon bar's placeholder) — the key is still
  `deagle`. Its flash is the biggest of the pistols (.42 first person,
  .46 on the rig, `flashT` .08 against .05, `glowFlash` .7 against .45).
  **AND IT IS A SLAB.** The Mark XIX is 10.75in long, 6.25in tall and
  1.25in wide (Magnum Research's own figures) — a tall thin rectangle,
  and from the side one rectangle from the tang to a flat square
  muzzle. The model had a bore with a gas CYLINDER slung under it, which
  is a revolver's silhouette; a Desert Eagle's barrel is a solid block
  the full height of the gun with the gas system inside. So the front
  .128 of the gun is one `vmOct` .078 tall (`M.gold`, a step lighter
  than the slide so the seam reads), the slide behind it .050 tall over
  the frame, the rib runs the whole .288, the muzzle face is flat with
  the bore in its upper half and the gas port under it, the guard is a
  squared box with a hook forward, the grip .040 wide and flat-backed at
  rake .26 (the magazine follows it), the safety is on both sides and
  the ejection port is big. The `iron` group is untouched, so
  `sightZ.iron` (.0975) and the aimed picture are exactly what they were.
  Measured after: 75 meshes, `adsZs` .80, every mode boots clean.
  `fireGun`'s `G.camShake` is `R.cam*4*(g.shake||1)`: the Barrett
  carries 2.6, the SPAS 2.2 and the Kar98k 1.6, every other gun 1.
  Measured at the shot: 1911 0.18, deagle 0.28, ump 0.044, m4 0.096,
  spas 0.968, sniper 1.768, kar98k 0.768, rpg 0.36. The recoil itself
  (`rec`) is untouched — the shake is the picture, not the aim.
  **THE SHAKE IS AN ANGLE, AND IT IS THE SAME IN BOTH VIEWS**
  (`SHAKE_ANG`, .094 rad per unit of `camShake`, declared beside `VIEW`
  because both cameras read it). Behind the eyes it used to be a shove of
  the camera's POSITION by `.1*camShake` — a centimetre of travel read as
  nothing, so the Barrett's 1.77 barely moved the picture. Over the
  shoulder it was `.3*camShake` of position, which becomes an angle
  through the camera's distance: the brace brought the camera in and
  DOUBLED the shake (4.8 degrees aimed against 2.7 resting, at a held
  shake of 1), and the position is lerped from last frame's so the jitter
  smeared into drift. Now, with a gun in the hands, both cameras apply
  `SHAKE_ANG*camShake` of pitch and yaw AFTER aiming (first person scales
  it by `camera.fov/VIEW.fov`, so the sights narrow it on screen the way
  they narrow everything). Measured at a held shake of 1: first person
  1.8–2.0 degrees RMS, third 2.1 resting and 2.2 braced. A blade's camera
  keeps its positional shove — nothing about it was asked to change.
  **THE SHAKE IS THE PICTURE'S, NEVER THE ROUND'S.** `gunRay` read
  `camera.getWorldDirection`, so once the first-person shake became a turn
  of the look it bent real shots — about a third of a degree a round on an
  aimed carbine. The first-person camera writes `FPS.fwd` (the look from
  `FPS.pitch` and `G.camYaw`, no shake) and `gunRay` reads that behind the
  eyes. Measured: identical to the camera's direction calm; under a held
  shake the camera wanders 2.6 degrees and the ray does not move. Over the
  shoulder the ray always has a `base` and never read the camera.
  **To measure it**: hold `G.camShake` from a rAF tick and take the RMS
  angle of `camera.getWorldDirection` against the mean of ten unshaken
  frames. A single shot is useless in the harness: the two views run at
  different frame times and the shake is gone in two or three frames.
- **THE BOLT AND THE PUMP CYCLE AFTER THE SHOT, AND THEY USED TO DO IT IN
  SILENCE.** `FPS.boltT` ran and the bolt part moved, and nothing played
  a sound, and the case left with the report. Now `fireGun` sets
  `FPS.cyc` and `updateGun` fires the beats as `boltT` crosses them:
  `BOLT_UP` (.19) `boltUp`, `BOLT_EJECT` (.33) the case, `BOLT_DOWN` (.45)
  `boltDown`; the pump's sound at .1 and its case at .2. `ejectShell` is
  skipped in `fireGun` for a bolt or a pump. `boltCycle(V)` moves the
  bolt on those same beats (lift, then .085 back) for the viewmodel AND
  the rig's gun, and `boltCant()` (0..1 over .1–.8) cants the whole gun
  toward the working hand — `.3` of roll in `updateViewmodel`, `-.35` on
  the rig's weapon in `poseGunCarry` with the left arm and head going
  with it. That cant is what makes a turn-bolt READ as one from behind
  the eyes. Everything is gated off during a bolt-type reload, which runs
  the bolt itself. `gunSwapped` clears `cyc`.
- **A PISTOL'S SLIDE IS `slideA` INSIDE `slideG`**, the magazine's
  pattern: `slideG` is the vmPart the ADS split may move, `slideA` is what
  `slideMotion(V,g)` moves along +z by `g.slideTravel` (.046 on the Eagle,
  .036 on the Colt). Back in .03s, home by .13s; **held open on an empty
  magazine**; in a box reload held open until `act[0]` if the reload
  began empty (`reloadPlan` returns `empty`) and then slammed home in
  .05s, else racked as a hump over `act`. Anything that belongs to the
  SLIDE — body, top edge, serrations, safeties, port — goes in `slideA`;
  the barrel block, the rib and the frame do not, or they travel with it.
- **THE EAGLE'S RIB IS ONE PIECE, FLUSH.** It was a thin stick with its
  slots standing PROUD of it, which read as a loose part rather than as
  the top of the gun. It is one `vmOct` the full length (`RIB0`–`RIB1`)
  with a cream `goldHi` top strip broken at each slot, and the slots are
  `goldD` sunk a hair below that strip. Cuts go INTO a surface (the
  furniture rule above).
- **BLOWBACK IS `g.flip`, ON THE KICK TO THE POWER 1.5.** `updateViewmodel`
  adds `k*sqrt(k)*g.flip*(1-.45*ads)` to the pitch; it has to beat the
  `-k*R.up*.12` that dips every gun as the eye climbs. On the square the
  Eagle's barrel rose 15 degrees for ONE frame and was level in a tenth of
  a second, gone before the eye found it. Now (projecting the barrel
  through the camera, kick held): Eagle 25 / 8 / 1.5 degrees at k 1 / .6 /
  .3, Colt 10 / 5 / 1. `g.kickMul` multiplies `FPS.kick` in
  `poseGunCarry` so the pilgrim's arms take the same buck over the
  shoulder (Eagle 1.9, Colt 1.3).
- **THE ACOG IS FASTENED, AND NOTHING MAY CROSS THE BORE.** `sightAcog`
  builds a base on the rail, pedestals from `railY+.010` up to EXACTLY
  `ay-R` (the tube's underside, R .026), rings as tori OUTSIDE the tube
  (`R+.0035`), turrets standing off the tube's OUTER wall (`ay+R+.007`
  on top, `R+.0065` on the side). The first build pushed rings and
  turrets into the tube's radius, and down the scope they drew a dark
  shelf across the bottom and a block in the top of the picture — every
  part looked right from the side. `sightZ.acog` is still the eyepiece's
  rear (~zc+.068). **If the aimed ACOG ever shows anything inside the
  circle but the world and the reticle, look for a part whose radius is
  under R.**
- **THE ARM** (`ArmHorror`, `makeArmRig`, `ARM`, `cutArm`, the section
  headed THE ARM above THE BELL-CALLED; `SPECIAL.barrow`, CHUNKS.`barrow`,
  spawned in `stepTile` step 1 onto `t.foes`, the tile's host at .35 of
  its purse). A two-bone arm in the vertical plane of its heading
  (`facing+yaw`): `p1` at the shoulder, `el` at the elbow, `curl` on the
  fingers, `sink` the whole of it into the ground (9.5m at 1). `palm()` is
  forward kinematics from those; `reachP1(d,el)` bisects the shoulder
  pitch that puts the palm at distance `d`. The hand is `makeBoneHandRig(-1)`
  at `ARM.HS` (1.35) turned `-π/2` so the fingers run on up the forearm
  (hand-local +y becomes wrist −z, which is why its root is offset +z by
  the hand's own `.8*1.7*HS`).
  States: `hidden` → `tell` (the ring painted under the pilgrim, 1.25s) →
  `erupt` (floors anyone still on the ring; `cutArm` the first time) →
  `idle` → `sweep` | `slam` | `grab` → `exposed` (×1.8 damage, the
  `exposed` timer) or `hold` → `drag` → `burrow` → `under` → `tell`.
  A third of its life lost is a `burrow` (`phase`). Out past 30m it
  burrows HOME and waits in `hidden`.
  **Where it can be hit**: `this.x/z` is the palm when the palm is under
  3.2m, else the arm's root — that is the melee target — and `spheres()`
  gives `gunSpheres` six down its length (`gunSpheres` asks `e.spheres`
  first now, for any horror without humanoid parts).
  **THE GRAB IS A PLAYER STATE** (`'grabbed'`, `grabbedBy`, `grabY`,
  `grabEsc`). The Arm writes his x/z/grabY from the palm every frame;
  `player.update` zeroes his velocity and counts `IN.swipe` (tap, flick,
  dodge button — every scheme produces one) at .2 a press; the root adds
  `grabY`; the pose is `poseFall`; `groundGone`/`stepOff` and `constrain`
  are skipped while held. At `grabEsc>=1` the Arm `letGo(true)`s (he is
  floored off the palm) and lies exposed 2.2s. Held 2.4s it `drag`s, and
  at 1.3s of that: hp ≤ 50 dies `'buried'` (a new death kind: no ragdoll,
  no blood, `buryHero` draws him straight down 2.6m), else he is floored
  beside the hole for 50.
  **`takeHit` returns early for a grabbed pilgrim**, after the damage and
  the death check: it used to set `'hurt'`, and a crow's peck broke the
  Arm's grip without anyone letting go. Anything new that changes the
  player's state on a hit must ask about `'grabbed'`.
  Measured, on the path (seed 5, the barrow at tile 7): tell → erupt →
  cutscene → idle; held at grabY 5.5; escape → free, the Arm exposed;
  100hp → floored at 50; 40hp → dead, `deathKind` 'buried'.
  Colours in `makeArmRig` are converted from sRGB (`lin`) — unconverted,
  the soil came up pale tan — and the bone is plain `mat('bone')`: a tint
  on it read as brass.
- **THE BAT** (`makeBatRig`, `Crow`'s `o.bat`, `batFor`, `AudioSys.squeak`).
  A crow with a flag: 14 life, the orbit faster (1.55 against .85),
  tighter and breathing, a jink, a dive wound in .32s at 17m/s (11 for a
  crow), back to the circle at .75s. `batFor(x,z)` is `posHash`, not the
  seed's stream: half at night, in fog or on a ravine tile, .15 otherwise.
  Both spawn paths (`roost` and `drainSpawns`) ask it. The rig's colours
  are near-neutral darks: a brown with the red leading came out SALMON
  under a noon sun, which lifts even the crow's black to mid grey.
- **THE BELL-CALLED'S THUMB IS SWUNG OUT, `rotation.y=-.95`.** It was
  `+1.1`, which swung it IN under the palm, and the measured tip sat
  inside the palm's own box — the hand had four fingers. Measured now in
  the palm's frame: root x −0.58, tip x −1.42 against a palm half-width
  of 0.53, tip 0.53m above the soil.
  **AND THE TWO HANDS ARE A LEFT AND A RIGHT** (`makeBoneHandRig(side)`).
  As built, with the thumb at the rig's −x, the rig is a LEFT hand
  palm-down, and both were built that way. `side` −1 (the skull's right)
  sets `body.scale.x=-1`: every bone and every pose under `body` mirrors,
  and three.js flips the winding itself for a negative determinant, so
  nothing culls inside out. Measured: the thumb tip's offset toward the
  skull is +0.66 and +0.22 (it was negative on the right hand). The body
  is the one group the hand's code never scales; if anything ever writes
  `rig.body.scale`, it must keep the sign.
- **A CUTSCENE PUTS THE SIGHTS DOWN** (`cutPlay`, after its refusal
  check): `FPS.adsOn=false, ads=0, zoom=0, applyFov()`. It used to keep
  whatever lens the sights had — the Barrett's 8x is seven degrees — so
  the Bell-Called's roar was a jaw filling the frame. And `updateGun`'s
  own FOV write is gated `!CUT.on`, or it pulls the lens back the frame
  after. Measured: 7 and 30 before the scene, 68 through all of it.
- **THE BARRETT AND THE KAR98K ARE TWO GUNS, AND THE OLD SNIPER IS THE
  BARRETT.** Key `sniper` is the **Barrett .50** — the name and the model
  changed, the key did not, so every saved loadout and attachment choice
  survives. It is a SEMI-AUTOMATIC off a ten-round box now (`RELOAD.sniper`
  is a `box` plan, `g.handle` is the charging handle the reload racks,
  `rof` .95, no `bolt`), which is what an M82 is; the round, the glass,
  `inGlass`, the zoom and the field's answer (`AudioSys.gun('sniper')`)
  are untouched. `phos`/`phosD`/`phosHi` in `gunMats()` are its
  parkerising — grey-green black, no blue in it, no wood.
  **`kar98k`** is the new turn-bolt, on its own `792` calibre (7.92mm,
  `strong`, so a head under it comes off). The `bolt` reload plan moved
  to it unchanged. Three things about its model are load-bearing:
  1. **`adsEye` (.38) puts the eye back on the comb.** A Mauser's rear
     sight is out on the barrel (z −.136); the default `ADS_EYE` would
     have put the eye level with the ejection port. So the leaf and the
     hood read small and far — that IS the Mauser's picture.
  2. **THE COMB DROPS, OR THE STOCK IS THE PICTURE.** The first pass ran
     the wood up to the bolt (comb top .075 under a sight line of .0835)
     and at ADS the squashed butt stood in the middle of the frame as a
     wall the sight sat on — the UMP-receiver trap again, in wood. The
     comb is 40mm under the sight line now (.058 under .0975) and the
     stock is in the bottom quarter, where a cheek weld puts it. What
     squashes on this gun is the BUTT (`adsZs` .3), never the receiver.
  3. **`boltLift` gives the bolt's lift its sign.** Both bolt animations
     wrote `rotation.z=-1.1*lift`, which on a handle standing straight
     out to the right swings it DOWN (a −z rotation takes +x toward −y);
     nobody had measured it. The Mauser's handle is built turned DOWN,
     so a lift there is a rise: `V.boltLift` is +1.0 on it and the two
     sites read `(V.boltLift||-1.1)`. The handle is `M.grey`, not steel:
     at ADS it is the nearest thing in the frame.
  Sites that key on `'sniper'` by name (tracer colour and life, the hole
  size, the vibration, the two flash sizes) each carry a `kar98k` case;
  a new heavy rifle needs the same five.
  Measured: Kar98k reload well y −0.34..−0.02, hand in frame the whole
  reload; Barrett well −0.78..−0.50, hand in frame 72% (the M4's own
  figure is 76%); every mode boots with 0 errors.
- **THE METAL BAT** (`weapon:'bat'`, `batCharge:'homerun'`). It is its own
  `weapon()` — NOT mapped to `'sword'` the way the ultra is — so the
  greatsword's quake rumble (`weapon()==='sword'&&LOADOUT.charge==='quake'`)
  and its thrust multipliers never reach it, and every other rule falls
  through to the greatsword's default branch (the carry, the combo poses,
  the IK'd left hand). `chargeKey()` answers `batCharge`; the charge
  dispatch sends it to `startHomerun` right after Thor; `rig.bat`, reach
  2.2, grip -.24..05. `meleeHit` never rolls `severLimb` for it (blunt)
  and plays `AudioSys.batPing` over `smack`; `BLADE==='bat'` gives
  `swing`/`heavySwing` the hollow `batCut`.
  **THE HOME RUN** (`homerun` state, `homeRun`, `homeRunOK`,
  `homeRunStreak`, `HOMERUN_V`/`HOMERUN_UP`, `BAT_LOAD`, `HR_KEYS`,
  `HR_HIT`, `poseBatCharge`, `poseHomerun`). `meleeHit` takes
  `opts.homerun` (full charge) and `opts.homerunDmg`; a target that
  `homeRunOK` (humanoid, headed, not boss/mini/crow, not scattering or
  rising) and is either under a full charge or dies to the blow is
  handed to `homeRun` BEFORE `takeHit`, the reaper's pattern: hp parked
  at 999 across `severLimb` (which kills on its own and would count the
  marrow twice), then `die()`. `severLimb` takes a fifth argument,
  `launch` `{vx,vy,vz,snd,spin,onPiece}`, which `loosePiece` flies
  instead of the usual toss; `loosePiece` only `pushOut`s within 2.5m of
  the ground now, or a head forty feet up is shoved out of the trees
  under it. Measured: heads land **41–47m** out, peaking **7–8m**, over
  about 2.3s; a half charge leaves a healthy hollow at 55/85 with its
  head on and takes the head off one at 20.
  **THE POSES ARE SOLVED AND MEASURED, AND THE FIRST PASS WAS WRONG BOTH
  WAYS.** Written by eye, the load pointed the barrel forward and DOWN
  (.24, −.40, .88 in the rig's frame) and the strike pointed it at the
  sky. `BAT_LOAD` came out of a search for the hand at the right shoulder
  (−.34, 1.62, −.16) with the barrel up and back (−.25, .78, −.57). And a
  batter drops the barrel into the SLOT before it comes round, which a
  sword never does: straight out of the high load the bat met the body
  tilted 30° at the sky. So the swing is FIVE keys (`hrK`) — load,
  hitch, slot, through, follow — and the slot and through keys are the
  greatsword sweep's own windup and strike, whose barrel travels right →
  front → left. It now crosses dead ahead at `HR_HIT` (.38), head ~20°
  below the hands, which is where a real bat meets the ball.
  **If you touch either pose, trace the barrel**: `(0,−1,0)` through the
  weapon's world quaternion, with the root at the origin facing +z.
  **Harness trap:** `IN.chargeHeld` set before a frame is wiped by
  `Input.poll`, so the charge releases on the first frame as a TAP. Set
  `player.state='charge'` and `chargeT` to what you want and let the next
  frame release it.
  **THE BAT'S CARRY IS ITS OWN (`BCARRY`, `poseBatCarry`).** It wore the
  greatsword's `CARRY`: the arm straight out, the hand 0.61m in front of
  the chest and the bat laid nearly flat back through the neck — a yoke.
  A greatsword is long enough to reach the shoulder from there; a bat is
  not. `BCARRY` was SEARCHED against three targets in the rig's frame
  (facing +z, right is −x): the hand at (−.14, 1.36, .26), the ELBOW at
  (−.36, 1.26, .03) and the barrel up and back (−.20, .79, −.58). Without
  the elbow target the search tucked the elbow inside the ribs (−.11,
  1.32, −.08). Getting the elbow out AND the hand in needs a shoulder
  TWIST, `aRy` .69, and `resetPose` writes no twist — so `poseBatCarry`
  applies it in the `free` state only (and the pause portrait). The
  swings start from the rest of `BCARRY` and the springs carry the twist
  off; verified by rendering a combo, and the home run is unchanged
  (41–51m). Both hands stay on the handle through the grip IK.
  **THE FINISHER SHATTERS (`batShatter`, `flyBone`, `SHATTER_KEYS`).**
  The execution's bat branch calls `die()` with `noRag` FIRST, then
  takes the rig apart, then hides the root and sets `crumbled` — the
  split branch's ending. Three things about it are load-bearing:
  - **Every detached joint group is replaced by an empty STUB**,
    severLimb's pattern. The dead body's pose code keeps writing
    `r.armR` and friends every frame; without the stub it writes into
    the bone in flight and the piece stops tumbling.
  - **Deepest first** (`SHATTER_KEYS`: weapon, forearms, head, upper
    arms, shins, thighs, torso, body), so a forearm leaves before the
    arm it hangs from and the arm takes only its own meshes.
  - **`flyBone` re-pivots each piece about its bounding box's middle.**
    A joint group's origin is the JOINT, at one end of the bone:
    `loosePiece` snaps its rotation to a quarter turn, so a forearm
    pivoted at the elbow and snapped upright stood half in the soil.
    `flyBone` settles every piece FLAT (x to ±π/2, z to 0) at a rest
    height of half its own thickness. Measured: 11 pieces off a hollow,
    every one lying within −0.04..+0.01m of the soil, the tallest 0.38m
    (a ribcage on its back), the skull 18.8m out.
  The eyes and anything additive are put out, not flown. Materials are
  cloned with the flash cleared. Pieces fade at 20s and are gone at 23.
  `AudioSys.shatter()` is the blow; `boneLand(v)` is each landing,
  throttled at 55ms, because eleven pieces land inside a second.
  **A CROW MET BY THE BAT IS BATTED (`Crow.batted`, state `batted`).**
  `meleeHit` sends any bat blow on a crow there, right after the home run
  check, so the charged swing takes crows too (`homeRunOK` refuses them).
  `batted` calls `die()` first (marrow, the drop, the kill) and then
  overrides the state: the crow flies ballistic at 15–18.5m/s, tumbling
  (`rx`/`rz` into the root's rotation, wings splayed at 1.45) with
  `homeRunStreak` on its root. It lands as `dead` at `t=.9`, so the dead
  branch bursts it on the next frame. **`constrain` is skipped while
  `batted`** — pinned at the rim it would stop dead in the air — and
  `groundGone` decides whether there is soil to land on. Measured: 23.1m
  out, 3.6m up at the top. A sword on the same crow still only wounds
  it.
- **THE RAVINE (`RAVINE`, `ravineStart`, `PATH.rav`, CHUNKS.`ravine`,
  `viaduct`, terrain feature `t:'ravine'`).** A path-only tile kind that
  comes in RUNS of 2–5 tiles, in three variants (maple / shale / birch).
  Load-bearing, in the order they bit:
  - **ONE terrain feature per RUN, not per tile.** Pushed into
    `PATH.terrain` when the run starts, it spans the whole run and eases
    in only at the run's two ends (`tp0`/`tp1`, 12m; 24m on the ravine-only path), so the walls run unbroken
    across every join. It rides in the LAST tile's `t.terrain`, because
    teardown drops a tile's features from `PATH.terrain` — in the first
    tile's list, the walls would vanish from under the tiles still
    standing. A run never crosses a cathedral: `ravineStart` shortens it
    to the room before the next `k%cathEvery===0`, and refuses under 2.
  - **THE UNDERPASS REACHES ±28m FROM ITS TILE'S CENTRE**, so it is only
    ever the middle of a run (never tile 0 or n−1, runs of 3+), where the
    run's walls stand under all of it. Its tile's `heightAt` must answer
    for the neighbours' ground, which is why the feature is per run.
  - **THE KIND IS ROLLED FIRST, AND THE RAVINE ON ITS OWN HASHED
    STREAM.** `rnd` is an LCG. Rolled second on the tile's stream, the
    kind came out graves ×5, chapel ×3 — the second draw after a reseed
    is correlated tile to tile. And a stream seeded by tileSeed's xor put
    every run in the same slot of the six-tile block (the two before a
    cathedral, and so never long enough for an underpass). `hash32`
    (a murmur-style finaliser) seeds the ravine's stream. **Any new
    per-tile roll wants its own hashed stream, not the second `rnd()`.**
  - **EVERYTHING IS BUILT INTO ONE GROUP AND `bakeStatic`'d.** bakeWorld
    is off on the path (it would break tileCapture's index count), but
    bakeStatic on a group that is itself one world child is safe: the
    child count and the shift are the group's. Measured by counting the
    visible meshes each tile owns: a ravine tile 6–20, a wood tile 128, a
    cathedral 160. The TRIANGLES are the cost: the whole frame reads
    24–36k in a ravine against 12–14k on an ordinary stretch (the ICO
    crowns and the highway's boxes). Do not add crowns or bents freely.
  - **Trunks are obstacles tagged `wood`, NOT `tree`.** `markTree` and
    `fellTree` need the trunk mesh in the scene, and the bake has taken
    it out; `meleeHit` gives a `wood` obstacle a hit and no mark, and no
    metal clang. Columns are `stone` (sparks, a bounce, cover).
  - The chunk runs BEFORE the tile's road is laid, so `clearSpot` knows
    nothing of the trail: the chunk's `free()` keeps |x|≥2.6 itself, and
    the viaduct skips any bent with a column at |x|<2.6 (or past the
    rim, |x|>21) — the deck spans the gap.
  - Materials are made once per `buildWorld` (`ravMats`), from `lam`/`mat`
    with a map, so they share programs already linked. Leaves are
    painted GREY and tinted per variant (a green texture tinted orange is
    mud), and made by `leafMat`, so they are summer's alone (see SUMMER). Concrete and birch carry
    a darkening `color` — both burned out to near white in a noon sun.
  - The graffiti textures (`tagA`, `tagB`) are drawn in METRES on the
    .85×3.2 foot block (`tagCtx` squashes the canvas by .85/3.2), or a
    box face stretches every flower into an egg.
  - The trail is `layRoad(...,'gravel')`; `rm.userData.tex` is what the
    snow swap restores, so a ravine's trail comes back as gravel.
  Measured: 0 errors walking 4km / 118 tiles of seed 2, and no ravine
  feature left in `PATH.terrain` behind the pilgrim.
- **EVERY ROAD WAS FACE-DOWN, FROM THE DAY `layRoad` WAS WRITTEN
  (2026-09-03) UNTIL THE RAVINE'S TRAIL WAS FOUND MISSING.** It wound its
  triangles `(a, a+1, a+2)`, which with `a+1` on the left edge points the
  normal at the soil whichever way the road runs (it is `−(n×u)`, and
  `n×u` is always up), so every flagstone road on the field, the path and
  the Mire, and every ravine trail, was back-face culled. Found the way
  the notes say to find a missing thing: recolour it red (no red
  anywhere), then a downward `Raycaster` (the ground, never the ribbon —
  the raycaster honours `side` too). Wound `(a, a+2, a+1)` it faces the
  sky. **The snow's clearances (`TROD_UP`, the ribbon at `heightAt+.05`)
  were tuned against ribbons nobody could see** — they are unchanged and
  looked right, but if a print ever shows through a road, that is why.
  Each edge now takes its OWN `heightAt` (it was the centre's, which on the
  ravine's curled-up floor buried a verge), and `layRoad`'s seventh
  argument `wig(z)` bends the line by WORLD z, which is how the ravine's
  dirt trail (`'trail'` texture, half-width 1.25) wanders with no kink at a
  join. It stays inside |x|<2.1, inside the chunk's own `free()` margin.
- **A ROAD IS A POLYLINE, AND IT IS WORN** (`layPath`, `layHub`, texture
  `road`). `layRoad` is now `layPath` on two points. `layPath` lays one
  ribbon down a whole line and MITRES each corner (the edge point on the
  bisector, pushed out by 1/cos of the half-angle, clamped at 2), with `v`
  running on down the length; a closed path is stretched to a whole number
  of repeats; a single straight segment takes `v` off the world's own axis,
  so two on one line carry the pattern across a join.
  - **The joins, and the lifts that make them.** The ring is ONE closed
    path at `.06`, laid over the ways out at `.05` (they start at its
    centre line and run in under it). Each of the fork's branches is one
    path from 1.5m back up the trunk, round both bends and 1.5m down the
    far trunk, at `.065` and `.072` so the two do not fight where they
    share the trunk; the trunk runs 1.5m on under the split. The Mire's
    lanes all start at the yard, and `layHub` (a disc of the same stone at
    `.07`) covers their square ends. Every path tile lays its road to `z0`
    and `z1` EXACTLY — they stopped half a metre short, and left a metre
    of soil at every join, the ravine's trail included. Tile 0 on the path
    lays a spoke north from the ring to its own `z1` (initPath's
    `-(PL+STAIR_L+4)`), or the ring and the first hex's road never met.
  - **`road` is not `flag`.** The cathedral's plinth, floor and stair keep
    `flag`. `road`'s canvas is ACROSS the road in x and four metres along
    it in y, so everything in it wraps in y (the verges' wander is sines
    of whole frequencies, the noise is a value lattice periodic in 256px,
    and anything drawn near the top edge is drawn again across the seam),
    or every road seams every four metres. A missing sett is a pit or a
    hole to alpha 0; the material carries `alphaTest:.5` and the texture's
    alpha is forced to 0 or 255, so the soil under the ribbon shows
    through. `w` is multiplied by 1.14 for `road`, because the texture
    eats its own verges. `rm.userData.tex` is `'road'`, which is what the
    snow swap restores.
    **Anything drawn into `road` that can wander must be drawn
    `source-atop`.** The final pass forces every alpha over 100 to 255, so
    a crack's random walk that strayed off a sett onto bare canvas became
    an opaque black squiggle lying on the grass beside the road.
- **THE SLOPE LIMIT** (`SLOPE_MAX` tan 38°, `SLOPE_RUN` 3m, `slopeY`,
  `slopeHold`, called beside the pilgrim's `constrain`; his start-of-frame
  position is `player._px/_pz`, taken on the first line of `update`). The
  uphill part of the frame's step along the fall line is removed, so he
  slides along a face and goes down anything. Judged on the ground MESH's
  surface (`pathSurfaceY` / `groundSurfaceY`, `heightAt` in the Mire), so
  a height override — a stair, the plinth, a deck — is never a slope.
  **Two exemptions, both measured:** a face must ALSO rise at the limit
  over `SLOPE_RUN` up its own fall line (a bank is not a wall), and any
  point in a river's, the pond's or a stream's footprint is exempt — with
  only the first, four walks in five out of the river stuck at the bank.
  Measured: stopped at |x|≈6 in shale, maple and birch alike, one gentle
  stretch of maple climbed to the rim; every walk out of the river gets
  out; 0 of 4,709 field spots blocked on three seeds. Enemies are not
  limited. The codex and the Warden's nave are exempt.
- **THE TRAIL IS IN THE GROUND** (`TRAIL_GROUND`, `trailAt`, the ground's
  `aTrail` attribute). The ravine's trail is no longer a ribbon: every path
  tile's ground carries `aTrail` per vertex (`trailAt(t,z)`: 1 on a ravine
  tile, smoothstepped over the eight metres of each seam), and the ground
  shader finds the trail's centre from `TRAIL_WIG` REPEATED IN GLSL
  (`TRAIL_GROUND.frag` — change one, change both), samples `trail`'s middle
  band across it and mixes it in with a noisy soft edge, pulled 32% toward
  the soil and darkened (.7) so the colours meet rather than butt. The
  field's (and the Mire's) ground geometry carries an `aTrail` of zeros:
  do not rely on a missing attribute reading 0 — a disabled vertex
  attribute reads whatever constant that location was last given.
  `TRAIL_GROUND.k` fades it under snow (set in `applyGroundSurface`, blended
  in `xfTick`). The tile BEFORE a ravine is regrounded when a run begins
  (it already was, for `pathEdge`); a run's last tile is regrounded when
  another run begins straight after it, so it loses its fade-out. A
  `roads` entry is still pushed for the decor to keep off. The seam's
  texture keeps only its STONES (the rest is alpha 0), so its last setts
  lie on the painted trail.
- **THE SEAM** (`laySeam`, texture `seam`, `layPath`'s `opt`). Where a
  road meets a ravine trail, either way round, eight metres of block are
  laid centred on the join at `.058`, the width easing from the road's to
  the trail's (`opt.wAt`) and the trail's wander easing in, `v` 0..1 over
  the length (`opt.v01`). It is laid in `stepTile`'s step 1 AFTER the
  tile's own `tileCommit`, in its own capture window committed to the
  EARLIER tile, which is torn down first, while the later tile's own road
  or trail still lies under the half it covered.
  **The option is `opt`, not `o`, because `o` is the wander offset inside
  the loop** — named `o`, it was shadowed, and every seam came out a
  constant-width strip with the texture repeating up it.
- **THE PATH DOES NOT LEAK, AND IT USED TO** (audited, measured over 120
  hexes walked on seed 2 with `BP._reg()`): the heap went 34 → 264 MB and
  GPU geometries 495 → 2,791; now the heap holds 45–70 MB and the geometry
  count levels off. Four causes, each fixed where it starts:
  1. **The rig geometry cache (`geoCache`) was keyed on exact floats**, and
     every hollow is a random scale: 132 entries → 3,610 in forty hexes,
     never freed. `gq()` quantizes every size to 5mm (0.5mm under 5cm)
     before the key is made: it levels off near 550.
  2. **A torn tile kept every list it was built with** (meshes with their
     vertex arrays — `dispose` frees the GPU's copy, not JavaScript's —
     its horrors, its obstacles), and `PATH.tiles` keeps every tile.
     `teardownTile` now empties them IN PLACE (tile 0's arrays are shared
     with `PATH.tile0`), drops the tile's `roadMeshes` and its `roads`
     (tagged with `tile` in `layPath`), and disposes any texture flagged
     `bpOwn` (a path cathedral's cloned floor and plinth maps; r128
     textures have no `userData`).
  3. **`GARG.a` pruned only while it rained**, so every hall's anchors —
     and through them the hall — stayed; it prunes every 30 frames now.
  4. **`pathCath`/`pathTileAt` walked every tile ever built** from every
     `heightAt`, which got 6.6x slower over a run; the dead tiles are a
     prefix and `PATH.lo` marks where the live ones start (advanced in
     `teardownTile`, reset in `initPath`). Any new loop over the path's
     tiles should start at `PATH.lo`.
- **THE HEIGHT CARRIED FORWARD** (`pathBase`, `t.b0`/`t.b1`, `t.bs`/`t.be`,
  `tileCommit`'s `offY`). Every tile carries a base height at each end,
  starting from the last tile's `b1`; `pathBase(z)` is a smoothstep between
  them (zero slope at the joins), or linear over `bs..be` on the stairs.
  It is added at the end of `pathGround`, so everything placed from
  `heightAt` rides it — and that is almost everything: the chunks, the
  host, the roads, the seams, lanterns, mileposts, water levels, decks and
  the viaduct all measure from it. `pathVertY` drops the cliff from
  `min(h, pathBase)`, not from 0. An ordinary tile's `b1` is rolled on its
  own hashed stream at the end of `startTile` (±2.6, pulled back toward
  level by `b0/12`); the codex stays level.
  **LEVEL, ON PURPOSE:** cathedral, ravine run, river, pond, fork, narrows.
  The cathedral is the reason for `offY`: `buildCathedral` places
  everything at fixed heights (`PH`, never `heightAt`), so its step-0
  objects are lifted whole by `b0` in `tileCommit` — positions, hazes,
  pooled lights and every obstacle's `top` — and `pathHeightAt` answers
  `PH+b0` on the plinth and on its stair. A ravine run's walls are one
  feature over several tiles, and a river or pond has its own water level,
  so none of them may ramp. **Anything new built at fixed heights on the
  path must be lifted the same way, or it floats or sinks by the base.**
  Measured: a cathedral at base 5.5 stands with the pilgrim's feet at 6.73
  on the floor (PH 1.2 + 5.5); 70 hexes walked, 0 errors.
  The lookup walks from the last tile it answered (`_pbK`, reset in
  `initPath`), a step or two a call.
- **THE STAIRS** (`SPECIAL.stairs` 66m, `stairAt`, `stairFlat`,
  `PATH.stairs`, `t.stairsF`, CHUNKS.`stairs`). Flights of two steps
  `S.P` (3.4m) apart from `sA` (6m) for `n` flights, each rising `rise`
  (.36–.46; negative going down, chosen when `b0` is already over 9).
  `stairAt` is a height override in `heightAt` (like a deck) inside
  `|x|<S.hw` over the flights, each riser eased over 12cm because the
  pilgrim's root is set straight from `heightAt` with no smoothing. The
  ground under and around is the tile's straight ramp with its swells
  flattened near the flights (`stairFlat`, easing out over 10m across and
  6m along), so every block, run down past the ramp, sits true. The
  parapet's colliders are `addWall` runs that stop at its gaps. Folded
  with `bakeStatic`; no random lanterns on it; the road runs to its foot
  and on from its head; `teardownTile` drops `t.stairsF` from
  `PATH.stairs`. Codex tile 19.
- **THE PATH'S SHORN SIDES ARE A CLIFF** (`pathEdge`, `pathVertY`,
  `pathTileAt`, `pathSurfaceY`, beside `tileGround`). One rule, drawn by
  `tileGround` and read by the fall, so what you see is what holds you.
  - **`pathEdge(t,zl)` is 26 across a hex's middle and 21 at each join —
    except an end of a RAVINE tile that meets more ravine**, which holds 26.
    The taper cut a V out of the rim at every join inside a run, and from
    the trench you saw the fog through the notch (a player's screenshot,
    twice). An end is open when `R.i>0` / `R.i<R.n-1`, or on the
    ravine-only path whenever the neighbour is another run.
    **AND NOW EVERY END THAT TOUCHES A RAVINE AT ALL** — a ravine tile is
    26 its whole length, and so is the end of an ordinary tile whose
    neighbour is a ravine. The 21m taper at a run's first and last join
    cut the full-height walls short, and from the trench the sky showed
    through in orange wedges either side of the trail (a player's
    screenshot, a third time). The tile BEFORE a run is built before the
    run is rolled, so `startTile` calls `regroundTile(prev)` when a run
    begins: its ground is rebuilt against the new neighbour.
    `specialAt` also refuses next to a ravine (its narrows opened the same
    wall to the sky), and `ravineStart` refuses after a special.
  - `groundGone` on the path is `heightAt − pathSurfaceY` past
    `pathEdge−.3`, 0 inside it (the field's rule: inside the lip it is
    always 0, whatever a plinth says); `overBrink` is `|x| −
    (pathEdge − BRINK)`; `brinkOut` is `(sign x, 0)`; `constrain` holds
    everything but the hero at `pathEdge−.9` and the hero at 33. **That
    clamp used to be a flat ±25 for everything**, which at a join left a
    horror standing four metres out over the void.
  - Measured: the pilgrim steps off at x 26.1–26.3 across a hex's middle
    and 21.1 at a join (edge 21.3), and at 26.1 off a ravine rim eight
    metres up; a hollow held at the lip and knocked goes over
    (`fellOff`). Death on the path ends the run, so a fall is the end.
  - **Harness trap:** walking a straight line to the edge in a ravine meets
    the maple's snow fence on one side and a trunk on the other; start the
    walk a few metres short of the rim.
- **THE CROSSING** (`RAV_CROSS` .45, `R.cross`, `viaduct(G,zc,RM,cross)`).
  A highway that goes straight over the gorge, square to the trail: the
  axis is `S` sampled along x at one z (`zc±5`) instead of the curve, and
  everything after the axis — bents, the skip over the trail, the deck, the
  abutments, the `under` ceiling — is unchanged and just follows it. The
  choice is the LAST draw on the run's hashed stream, so no curved layout
  moved. The codex's shale run carries one (`CODEX_TILES`, `cross:true`).
- **THE VERGES** (`V.verge`): scrub down both sides of the trail at
  |x| 2.75–5.4, each a `leafMat` blob (summer's), a `RM.litter` skirt
  (every season — out of summer a bush of bare switches alone was three
  sticks at 383x216) and six to nine forked switches, some thick.
- **THE WAY BACK IS A CLIFF** (`PATH.backZ`, `t.backCut`, `regroundTile`,
  the end of `teardownTile`). A torn-down hex used to leave its colliders
  gone and the pilgrim free to walk back onto soil `heightAt` still
  invented — into a void. Now `teardownTile` marks the next tile
  `backCut`, rebuilds its ground (`pathVertY` drops its south edge the
  way tile 0's always was) and sets `PATH.backZ` to its `z0`.
  `groundGone` answers 9 south of `backZ` with no tile under it,
  `overBrink` and `brinkOut` read the back edge as a rim, and `constrain`
  holds everything but the hero short of it. Measured: the pilgrim goes
  over 0.7m past `backZ` and dies `'fall'`, on both paths.
  **TILE 0 IS TORN DOWN TOO**, which means the start cathedral, the ring
  road and the start lanterns had to become its OBJECTS: three
  `tileCapture`/`tileCommit` windows in `buildWorld` fill `PATH.tile0`,
  which `initPath` hands to `PATH.tiles[0]`. Without them the back view
  showed a cathedral, then the ring road, then the lanterns floating
  beyond the drop, in that order. On the path the quarter roads are
  `[π/2]` only — the north one lay over tile 1's own road.
  **Anything new built at tile 0 on the path must be inside one of those
  windows**, or it outlives the ground it stands on.
- **RIVERS AND THE POND** (`SPECIAL.river`/`.pond`, `specialTerrain`,
  `CHUNKS.river`/`.pond`, `deckAt`, `PATH.decks`, `pathWaterAt`,
  `riverHold`, `waterMats`). Both are special hexes and carry their own
  terrain feature (`t:'river'`, a trench across z; `t:'pond'`, a bowl
  plus the crag `H` on one side), built in `specialTerrain` from
  `startTile` in WORLD frame, with a `level` for the water.
  - **THE BRIDGE IS A DECK IN `heightAt`, NOT IN THE GROUND.** `heightAt`
    asks `deckAt` before `pathHeightAt`; the ground mesh calls
    `pathHeightAt` directly, so the riverbed is drawn under the planks and
    the pilgrim still walks the arch. The deck is registered in
    `PATH.decks` and in `t.decks`, which `teardownTile` filters out.
  - **`riverHold(p,hero)` is in `constrain`, and it has two rules.**
    The PILGRIM (`hero` is `constrain`'s `offEdge`) is held by DEPTH: he
    wades until the water is `RIVER_WAIST` (.9) deep and is walked back
    out of anything deeper. It was a flat `.8*w` from the centre line,
    and the audit measured the bank there half a metre ABOVE the water:
    he could never wet his boots. A HORROR is eased back off the water to
    the line of the deck's ends (a tenth of a metre a frame, never
    snapped) and slid along it to x=0, where the deck takes it: the rails
    run the deck's whole length, so the only way on is at an end. Before,
    every horror on the far bank stood at the water's edge for good
    (measured 23m off after twelve seconds of chase); now they cross and
    close to 2.5m. The pond has no hold: it is 1.5m at the middle and
    meant to be waded.
  - **The water materials are their own** (`RIVER_MAT`, `FALL_MAT`,
    `POND_MAT`, each on a CLONED texture) so `updatePath` can scroll the
    river and the falls without dragging every other water in the game.
  - `wading()` on the path is the stream OR the pilgrim more than .14
    under `pathWaterAt`.
- **THE FENCE BREAKS** (`kind:'fence'`, `fenceHit`, the `fence` branch of
  `breakPew`). The maple's snow fence is one breakable per span, and
  unlike a bush a span HAS a collider — so `bakeStatic`'s claim rule is
  `rec&&b.fold`: a `fold` breakable lets its group be folded and claims
  only `b.obs`. Bushes carry `fold:true` too now. Measured: 17 spans on
  the standing tiles, 10 bake records for the one struck, broken in two
  blows, obstacle and records gone, 0 errors.
- **EVERY BUSH BREAKS, AND IT IS STILL FOLDED** (`kind:'bush'`, `bushHit`,
  the `bush` branch of `breakPew`, `bakeStatic(root,rec)`). Held out of the
  bake, a tile's twenty bushes would be two hundred draws. So the ravine's
  `bakeStatic(G,true)` RECORDS every mesh it folds in `BAKED` (bakeWorld's
  scheme) and lets a bush's group be folded (it claims only `b.obs`, which a
  bush does not have — no collider, you walk through scrub); `breakPew`'s
  existing `unbakeGroup(b.g)` collapses its runs and puts the meshes back,
  and the group is removed. `teardownTile` deletes a torn tile's records
  from `BAKED`, or the Map would hold every bush of a long run. A bush has
  `onHit` because `strikeBreakables`' generic splinters are thrown at the
  PEWS' height (`PH+.7`). Measured: 83 bushes over the standing tiles, 19
  records for the one struck, 0 after, 0 errors.
- **THE STREAM** (`STREAM`, `streamX`, `streamCross`, `streamStones`,
  `streamCarve`, `streamNear`, `streamAt`, `buildStream`, `f.stream`).
  A maple or birch run carries one six times in ten (`RAV_STREAM`, the last
  draw on the run's stream). Everything is a function of WORLD z. The bed
  is a carve in `terrainAt`'s ravine branch; the water is ONE ribbon a
  tile, laid in step 1 in the world's frame at half the bed's depth under
  the UNCUT bank, so its edges are buried and it runs under the bridge's
  strip without showing. Three load-bearing things:
  - **The footbridge is dry ground, not a deck the pilgrim stands on.**
    `heightAt` knows nothing of planks, so the carve is simply switched off
    within 1.3m of the trail over a crossing (`TRAIL_WIG`, which is the
    trail's own wander, hoisted out of `layRoad`'s call for this). The
    planks sit on that strip; the water is on either side of it.
  - **A stepping stone is a shallow spot in the carve** (×.22 within .34m
    of each stone), so the pilgrim stands on the stones and `wading`
    (which on the path is `streamAt(x,z)` with the carve over .3) is false
    there.
  - **Nothing stands in the bed**: the chunk's `free()`, the maple's fence,
    the viaduct's columns, the lanterns and the milepost all ask
    `streamNear`. Anything new that places things in a ravine must too.
  The codex's maple run is forced to cross in the middle of its second
  tile (`force.stream` sets `ph`), where the codex looks.
- **THE SPECIAL HEXES** (`SPECIAL`, `specialAt`, `t.special`, CHUNKS.`fork`
  and `.narrows`, `forkRoads`, `forkHost`, `t.cache`). Rolled FIRST in
  `startTile` on their own hashed stream (the ravine's lesson), because
  they change the tile's LENGTH (fork 54m, narrows 42m) and `len` is fixed
  before anything else. Never two running, never in a run, never on the
  ravine-only path. `t.terrain` is empty for both: no bowl under a spine.
  - **The narrows are nothing but `pathEdge`**: 21 at the joins down to
    4.5 through the middle. The ground, the fall, `overBrink` and the
    clamp all follow. The parapet has NO collider — a body knocked over it
    must go.
  - **`drainSpawns` clamps every queued horror inside `pathEdge−1.4`.**
    The host sows by the WEDGE (up to 19m out), which on the narrows was a
    host buried in the air; it also fixes the joins of ordinary hexes.
  - **The fork's host is its own** (`forkHost`, replacing `pathHost` on
    that tile): half again the purse, all on the host's side, a third
    red; one `ambush` on the quiet side. The quiet side's shrine sets
    `t.cache`, and `updatePath` spends it (an element — a third of the
    time `skull` — and a `health` drop) when the pilgrim comes within 14m:
    spawned at build it would be culled by the four-drop cap long before
    anyone got there.
  - **The signpost is read by COLOUR, not letters** (`armQuiet` bone,
    `armHost` blood with a skull): a word on a 1.7m board is about five
    pixels tall at six metres. The canvas is drawn stretched 3.4x
    vertically because the box maps it onto a face that much wider than
    tall.
  - `layRoad` takes an eighth argument, `lift`: the fork's diagonals ride
    at .065 so they do not z-fight the straight ribbons where they overlap.
- **THE MILEPOSTS** (`milepost`, `t.post`, `t.disp`). A box with a material
  ARRAY, the number on face 4 (+z, the face walked up to). Each face is its
  own 64px canvas; `t.disp` holds it and its material and `teardownTile`
  disposes them, or a long run leaks one texture a hex.
- **THE DAY TURNS** (`turnDay`, `HOUR_NEXT`, `WX_WORD`, `PATH.turnK`). In
  the middle of each cathedral's nave, or on the ravine-only path at a
  run's start, never within six hexes of the last: the hour moves on one
  and 40% of the time the weather too (`setWeather` applies the hour, so
  `RUN.time` is set first). **It is gradual now** (`XF`, `xfStart`,
  `xfTick`, `xfEnd`, `XF_DUR` 40s, beside `HOURS`): the old 0.47s dip of
  `#fade` is gone.
  - `xfStart` snapshots everything `applyTime` writes (`xfSnap`), applies
    the target with `XF.busy` set, snapshots again, and puts the first
    back; `xfSet(A,B,u)` writes the blend. **Anything new that
    `applyTime` writes must be added to `xfSnap`/`xfSet`**, or a turn
    snaps it at the start.
  - Four things are not numbers: the SKY is a second dome (`XF.dome2`,
    transparent, `renderOrder` −1.5, riding the camera in `renderFrame`
    like the first); the SUN and MOON fade by opacity; what FALLS thins
    over the first half and the new weather's thickens over the second
    (`xfSwap` at the middle changes `RUN.weather` and the roads'
    surface); the GROUND's cover is a second map in the ground shader
    (`uGB`, `uGBMap`, `uGBK` — the ratio of the two maps' repeats), with
    `applyGroundSurface` doing the real swap at the end; the LEAVES
    dissolve (`LEAF.u`, a hashed-pixel discard wrapped round `psx`'s
    `onBeforeCompile` in `leafMat` — opaque the whole way, nothing to
    sort).
  - `xfTick` runs in `updateAmbient` AFTER `updateWeather`, because a
    blizzard writes its own fog every frame and the blend must have the
    last word. An instant change (`applyTime`/`setWeather` from the menu or
    the codex) lands any blend first; so does a new turn.
  - Measured on a short blend: hemi 1.22 → 0.48, the ground's snow share
    and the second sky 0 → .51 → 1 at a quarter, half and the end, the
    leaves .84 → 0, 0 errors across clear→snow, blizzard→clear and
    storm→summer.
- **THE RAVINE-ONLY PATH (`?mode=ravine`, `PATH.only`, `PATH.ravCarry`,
  `PATH.ravLast`).** `cathEvery` is `Infinity`, so tile 0 is the only
  cathedral; `ravineStart` answers from tile 1 on, runs are 3–5 and never
  the same variant twice running. Two things are load-bearing:
  - **The runs CROSS-FADE, and the arithmetic is why it works.** A feature
    carries `tp0`/`tp1` (its taper at each end) where it used to have one
    `tp`. On this path each run reaches 12m past its end and eases over
    24m, and the next run's feature reaches 12m back over the same ground
    with the mirror taper — a smoothstep and its mirror sum to exactly one,
    so the wall heights blend and never dip. Measured over 1.5km: the wall
    above the trail never below 2.99m. `terrainAt` reads
    `min(1,(z0-z)/tp0,(z-z1)/tp1)`; **any new terrain feature must carry
    both**, or it divides by undefined and the ground goes NaN.
  - **The feature that reaches into the next run's first tile goes WITH
    that tile** (`ravCarry` is pushed into tile i=0's `t.terrain`), not with
    its own last tile, or the teardown drops it from under the tile still
    standing.
- **SUMMER, AND WHY THE LEAVES ARE A MATERIAL FLAG** (`LEAF`, `leafMat`,
  `syncLeaves`, `posHash`, beside `WEDGE_N`). Every tree and bush is BARE
  unless `RUN.weather==='summer'`. The crowns are always BUILT and it is
  the leaf MATERIALS' `visible` that switches: the ravine tiles are
  `bakeStatic`'d and the field's groves `bakeWorld`'d, so a crown is not a
  mesh anyone can find afterwards — but a folded mesh keeps its material,
  and one flag on it takes a whole baked tile's leaves on or off with no
  rebuild. `setWeather` calls `syncLeaves()`. **Every new piece of foliage
  goes through `leafMat()`**, or it stays in leaf all year.
  - The field's `tree()` shapes its crowns with `posHash(x,z,i)`, NOT
    `rnd()`: a draw there would shift every placement after it and change
    the whole field for every seed. Anything added to an existing chunk
    wants the same.
  - The ravine's FALLEN leaves (`RM.litter`) are a plain `lam`, not
    `leafMat` — the fall lies on the ground in every season.
  - Summer is in `WX_NAMES` (the one list: the seed's pick, `?wx=`, the
    pause cycle and `setWeather` all validate against it). It has no
    particles (`setupWeather` returns on it like clear); its whole look is
    a branch in `applyTime` (fog toward 0xd6cc9e, hemi warmer, ground-glow
    greener, key up 5%) and `applyGroundSurface` tinting `groundMat` off
    `userData.base`. Measured on the field: 304 draws clear, 312 summer.
- **DENSE FOG** (`'fog'` in `WX_NAMES`, `FOG_BY_WX.fog` [1.5,24],
  `G.fogK`, `worldLights.domeCol`, `AudioSys.setMuffle`).
  - **`G.fogK`** is thickness from the fog's far distance, 0 at 60m and
    over, 1 at 26 — so a blizzard gets it too — and it is computed in
    `renderFrame` from `scene.fog.far`, which means a gradual turn eases
    every consumer by itself. Consumers: **the far plane**
    (`camera.far = fog.far+16`, floor 28, 220 in clear air — what the fog
    has swallowed is culled by the frustum; measured 464 → 231 draws on
    the field at seed 7), **the sky dome's scale** (it must stay inside the
    far plane, or the far plane cuts it away), `setMuffle` (the master
    lowpass, 6.8kHz → 1.9kHz), the lanterns' haze (×2.3) and `lodUpdate`
    (×1.8 on the apparent range). The general "do not pull the far plane
    in" note stands for clear air: this only moves it when the fog has
    already hidden everything past it.
  - **THERE IS NO SKY IN SETTLED FOG.** The fog's dome map is plain white
    (`skyFog`) coloured by `worldLights.domeCol` (the fog's own colour),
    which lets a gradual turn fade the sky INTO fog. But once settled, the
    dome is HIDDEN (`!(domeCol&&!XF.on)` in the frame): drawn, even in the
    fog's exact colour, it came out a shade lighter than fogged geometry,
    and the far plane's cut showed hard against it. The clear colour is
    the fog. `xfSnap`/`xfSet` carry `domeCol`.
  - The mist is the rain's `Points` system (so XF thins and thickens it)
    with 70 soft `glow` puffs at ground height, drifting, respawned round
    the eye; its colour is taken from `RUN.fog` every frame (×1.28), or it
    glows at night.
- **THE AUTO-LOCK SWITCH** (`G.lockAuto`, `setAutoLock`, `#lockBtn`, T on
  a keyboard, remembered as `bp_lock`). Off, `updateLock` takes its early
  return — the same one a gun behind the eyes takes — so there is no mark,
  no lock-facing and no camera on a foe. Nothing else reads it; do not
  gate individual lock consumers on it, gate the lock. The Mire's SPEND button
  used to sit exactly where LOCK now does (`right:108px`); it is at 166, left of it.

- **THE GOTHIC CATHEDRAL** (the blocks headed THE GOTHIC CATHEDRAL and
  THE ROOF in `buildCathedral`). It read as a barn; now it has twin front
  towers with spires, a raised nave (arcade `NX`=8.25 on the columns,
  clerestory to `WC`=17, high vault springing at 15.7 to 21.1, high roof
  to `RIDGE`=27.5), aisles under lean-tos (`AE`→`AT`, 9.5→12.3), flying
  buttresses, stepped buttresses with gabled caps and pinnacles, paired
  pointed lancets under an oculus with outside tracery, a portal of three
  archivolts with a tympanum and a wimperg (the trumeau — a pillar parting
  the doorway — was built and taken out again by request: the opening is
  clear), a traceried rose
  over each door, gargoyles, and a flèche. Helpers: `gArch` (a
  two-centred pointed arch's points, `k` the radius over the half-span),
  `lancetGeo` (a pointed ShapeGeometry with its uv put back to 0..1, which
  a ShapeGeometry does not give you), `archBeams`, `pinnacle`, `beamTo`.
  **What did NOT move, on purpose: the collision.** The outer walls, the
  portal gap, the nave rect (`HW`/`HL`/`WALLT`) and the plinth are where
  they were. The arcade stands on the colonnade that was there, with one
  more pair at z=±20. The towers stand IN the aisles' last bay at the
  front (x 8.8..13.8, z 18.3..24.3): an obstacle each for bodies, a box in
  `camStone` for the lens, and `TWR()` keeps buttresses, flyers, gargoyles
  and the aisle roof out of them. On the path the towers are on the +z end
  only.
  **The bay over the altar is still open, vault and slates** (`beamBay`).
  **Cost, measured**: draws unchanged (181 at one heading, seed 7); the
  cathedral from across the field 397 draws / 71k triangles, against 423 /
  52k before. Crockets and finials are TETRAHEDRA: as icosahedra they were
  ten thousand triangles on their own. `srand(444)` still precedes the
  vault's rolls, and the field's wedges reseed after it, so no draw here
  moves the field.
  **THE GARGOYLES SPOUT** (`GARG`, its `tick` in `updateAmbient`): each
  cathedral hands in plain `Object3D` anchors at the mouths (`bakeStatic`
  folds meshes, never anchors, and a path cathedral's ride its tile's
  shift); in rain or storm the sixteen nearest pour twelve drops each on
  a parabola, one `Points` draw; anchors whose hall has gone are dropped.
- **THE CODEX (`?mode=codex`, `PATH.codex`, `CODEX`, `CODEX_TILES`,
  `CODEX_CATS`, `codexShow`, `codexTick`, `codexCam`, the section headed
  THE CODEX just above `begin`).** A browser of everything in the game.
  It is the PATH with `CODEX_TILES` forcing each tile's kind (one of every
  chunk, then maple ×3 with the underpass and the stream, shale ×3 with
  the crossing in the middle, birch ×2, a fork, the narrows, the river and the pond), all built at boot by `initPath`, `pathHost` skipped, `updatePath`
  never run, and only the viewed tile ±1 drawn (`cxTiles`). Always seed 7,
  noon, clear, unless the URL says otherwise. How it works, and what each
  piece is guarding against:
  - **`G.mode` is 'play' the whole time**, because every horror's AI is
    gated on it (`dist<aggroR&&G.mode==='play'` and a dozen like it). So
    the codex is play with four overrides: `codexTick` runs right before
    `player.update` and owns `IN` outright (nothing the player's thumbs do
    reaches the pilgrim; `#controls` is hidden by `body.codex`);
    `player.takeHit` returns 'immune' on `CODEX.on`; `cutPlay` refuses on
    it; and `codexCam` stands in for the follow camera.
  - **For a horror the pilgrim is invisible and NOT UPDATED**, parked 4.5m
    in front of the specimen (`CX_STAGE`, on tile 0's approach, well south
    of the stair) so it has something to fight. He is never hurt, so he
    never dies and `G.mode` never leaves 'play'.
  - **The Warden needed one gate**: `constrain(this,this.boss&&...)` holds
    a boss inside the nave, and in the codex that dragged it into the
    cathedral and the lens after it. `&&!CODEX.on`, beside the Mire's own.
  - **`opts.plain`** on `Enemy` stops the 14% red roll, so the codex's
    hollow is a hollow. Do not use `red:false` for this — the host's
    templates pass `red:false` everywhere and still expect the roll.
  - **For arms and armour he IS updated** and swings at the air: `LOADOUT`
    is written in memory (never `saveLoadout`) and `rebuild()` redresses
    him. **His facing runs the other way from a horror's** (0 looks south
    here) and a strike with nothing marked turns him to where the eye
    looks, so `codexTick` pins `G.camYaw=π` or every swing turns his back
    on the lens.
  - **The horror section is a list of `make(x,z,px,pz)`** that build the
    game's own classes exactly as the game does (the Warden as `defSummon`
    makes it, the Bell-Called through `summonBellHorror`). **A new horror
    is not in the codex until it has an entry there.** Weapons, armour and
    weathers are read off `HERO_OPTS` and `WX_NAMES` at open, so a new one
    appears by itself — but its words live in `CX_BLADES`, `CX_ARMOUR` and
    `CX_WX`, and without a line there the card is blank.
  - Measured: every entry of all five sections shown in turn, 0 errors;
    boot about 6s in the software-rendered harness (thirteen tiles built at
    once); 350–470 draws on a horror or the hero, 60–330 on a place.
- **THERE IS NO BLADE VIEWMODEL** — see *THE FIRST-PERSON SWING IS THE
  THIRD-PERSON SWING*, far below. `VM_BLADE`, `ensureBladeVm`,
  `bladePose`, `VM_SEAM` and `SW_FLIP` are gone. The one thing worth
  keeping from that pass: a clone of the real weapon half a metre off the
  lens covers 0.77 of the screen's width and **2.13 of its height** (the
  ultra 1.17 x 3.12), measured by projecting its world box through the
  camera — which is how to check ANY of this, and why a carried clone
  always needed a scale of its own while the real weapon, at its real
  distance, needs none.

- **THE ICON IS PAINTED BY A SCRIPT, NOT DRAWN** (`tools/make_icons.py`,
  output in `icons/`, wired up in the `<head>` and in
  `manifest.webmanifest`). It is the only thing beside `index.html` that
  the site serves, and it exists because a home screen reads an icon
  before the page runs — so it cannot be built at boot like everything
  else. It is still procedural: a 64-cell grid of superellipses, distance
  fields and ordered dither, scaled up nearest-neighbour the same way the
  game upscales its 383x216 buffer. Re-run the script rather than editing
  a PNG; nothing else should ever write into `icons/`.
  - **A GAP THINNER THAN ONE CELL IS NOT THERE AT ALL.** The teeth were
    given their true proportions first time — a hairline between each —
    and at 64 cells every gap fell between the sample points: the jaw
    rendered as a blank pale slab with nothing wrong in the source. One
    cell is `1/SKS` = 1.32 skull units, so a gap must be at least that
    wide. Same trap waits for the bite line and any suture. If a detail
    is missing, measure it against the cell before anything else.
  - **A SMALL CIRCLE CUTS A NOTCH, AND A NOTCH READS AS AN EAR.** The
    temple pinch is struck from (±24, −3) with r 9.2 — a long way out, so
    the arc is nearly flat where it bites. At (±21.5, −3) r 7.2 it took
    the same 3-cell bite out of the silhouette but left a visible step,
    and the skull grew ears.
  - The face is lit twice: once by a distance field (depth inside the
    silhouette → surface normal, so a head-on skull still has a near
    side) and once from inside by its own sockets. Drop the second and it
    reads as a pale cut-out rather than a lit thing.
  - `manifest.webmanifest` is a real file now. It was an inline
    `data:application/manifest+json` URI, and a data URI has no base, so
    relative icon paths in it resolve against nothing. Do not put it back.
  - The maskable variant paints the WHOLE picture at 78% (`paint(0.78)`),
    not just the skull — a launcher may crop to the middle 80%, and what
    it is allowed to take is the arch's legs.

- **DEFENDER (`DEF`, `?mode=defend`, THE MIRE, THE HOUSE, THE ROUNDS, THE
  SHOP — five headed sections above the pews).** A third mode-as-a-page
  beside the field and the path. Traps, in the order they bit:
  - **Every `if(!PATH.on)` in `buildWorld` is a field-only gate, and most
    of them had to become `!PATH.on&&!DEF.on`.** The wedges, the piles, the
    three landmarks, `makeFogGate`, `spawnEnemies`, the 800-marrow angel.
    Search for `PATH.on` before adding anything to the field.
  - **The cathedral is not built, and neither is its footing — but the
    plinth still exists in the RULES.** `heightAt` answers PH inside the
    PW/PL rect, `constrainCath` pushes bodies off its rim, `onStone` is
    `cathDist<4.5`, `camStone` is the hall's shell. Every one of them
    returns early in the Mire (`heightAt` → `mireGround`, `constrainCath`
    → return, `onStone` → false, `camStone` → false). The first build kept
    the plinth and stood the house on it, and the Drowned had to clamber a
    half-metre step to reach a wall; the house stands on the soil now.
    **If anything in the Mire ever floats or sinks by 1.2m, a PH rule has
    leaked through.**
  - **THE HOUSE IS AT `MIRE.hx/hz` (0,−27), NOT THE ORIGIN.** `buildHouse`
    builds in the group's own frame and carries `ox/oz/oy` into every
    registry (`addWall`, `addObstacle`, `addBreakable`'s x/z) — the
    segments' `x/z` are WORLD, their planks are LOCAL, and `roofFall`'s
    bay test subtracts `HOUSE.oz`. `mireGround`'s rise is an oval about
    the house and the yard (`MIRE.yardZ`, −8), flattened to `MIRE.pad`
    under the house; the three lanes (`MIRE.lanes`) fan SOUTH from the
    yard. The field's ring road and quarter roads are gated `!DEF.on`.
  - **Everything spawns in the south** (`spawnDrowned`: a lane bearing
    six times in ten, else `π/2 ± .8`, 30–38m from the yard) and
    `defBossSpot` walks out from the house THROUGH the pilgrim and rejects
    anything north of the house's back wall. The pilgrim starts in the yard
    facing south (`G.checkpoint` beside the house's front door).
  - **THE NAVE TRIGGER.** `frame()` starts the Warden fight when the
    pilgrim stands inside the HW/HL rect with the cathedral open — which
    in the Mire is the inside of the house, and `boss` is null there. It
    took the game down the first time anyone walked indoors. Gated on
    `!DEF.on`; `G.bossActive` must never be set in the Mire (it clamps the
    camera and the pilgrim into a nave that does not exist).
  - **A round's boss is a `mini`, never `G.bossActive`.** The Warden is
    `new Enemy('boss')` with `mini=true, engaged=true, name`, so
    `updateHUD`'s mini bar carries it; its `die()` skips `onBossDead` in
    the Mire; `constrain(this,this.boss&&!DEF.on)`. The Mother is a
    `zombie` with `mother:true`, likewise. Cycle scaling multiplies
    `maxHp` after the summon.
  - **The Mother breeds from `update()`, not from her walk.** Ticked in
    `zombieMove` she only bred while in `chase`, and a Mother kept busy
    swinging never bred at all (measured: 4 → 0.83 on the timer in six
    seconds of `chase`). `breed(dt)` runs every living frame outside the
    rise and her cutscene.
  - **The player's blade and rounds never damage the house.**
    `strikeBreakables` skips `b.noPlayer`; only `bashSeg` (from the
    Drowned's `bash` strike, and `breakPew` for kind `house`) does. A
    fallen segment is REMOVED from `breakables` and `obstacles` and put
    back by `mendSeg`; `HOUSE.segs` holds all twelve regardless. Roof
    meshes are `name='roof'` so the static bake leaves them out.
  - **Stuck on a tree.** A body steering straight at a wall through the
    wood is pushed out of a trunk and steps back into it for ever —
    measured, two of six stood at 28m for a whole wave. `zombieMove`
    watches the ground covered and takes a 1.3s sideways detour after
    1.5s of going nowhere. Any new siege-walker needs the same.
  - **A dead `#shop` CSS block from the old marrowfire offerings was
    still in the stylesheet** and overrode the new overlay (a 380px
    centred box). It is deleted. The shop borrows the pause panel's rules
    by selector (`#pause X,#shop X`), and `setPaused` refuses while
    `DEF.shopOpen` so the two overlays cannot stack; Esc closes the shop
    first.
  - **`DEF.might` is applied in every horror's `takeHit`** (`heroDmg`, six
    classes — Enemy, Crow, FallenAngel, GraveGhoul, BoneHand, GiantSkull),
    not at the producers: arrows, bubbles, bolts, the katana's throw and
    the shockwaves all land there, and a new weapon gets it for nothing.
    Do not also multiply at a call site or it stacks. `player.init` forces
    the greatsword when the saved weapon is not owned; `cycleLoadout`
    filters `HERO_OPTS.weapon` by `DEF.owned` in the Mire.
  - Spawn is 30–38m from the yard; at 43–52 from the house a round-one
    wave took forty seconds to arrive, which is a long time to look at
    water. The bog slows the Drowned to .82, the pilgrim to .6.

- **MARROW IS ESSENCE (`MARROW`, `shedMarrow`, `updateMarrow`, beside the
  marrow drop).** Every horror's `die()` calls `shedMarrow(this,amount)`
  in place of `player.marrow+=`; nothing else may add marrow for a kill.
  The motes are one `Points` buffer (`MARROW.N` slots, unused parked at
  y −999), three phases — `fly`, `rest`, `home` — and a toast and a sound
  are throttled over the collections rather than fired per mote. Home
  motes ignore walls (it is essence). If the field ever feels short of
  marrow, motes are lying out in the water or over the rim: the cap
  (`N`) sends the eldest resting mote home of its own accord, and the
  wade is deliberate.
- **The Mire's second pass, for whoever tunes it:** stakes are
  `HOUSE.stakes[lane]`, built by `buildStakes(i)` and never mended —
  `segFall` nulls the slot and drops the group; `siegeTargets()` is what
  the Drowned pick from (walls plus stakes). Which side of a target a
  body stands on is the sign of `dot(body − target, outward normal)` —
  no house-rect test, so the same rule serves a stake in the yard and a
  wall with a Drowned already indoors. A ROOF target is a pseudo-segment
  `{roof:sec,…}` with a zero normal, so the near point is the body's own
  feet and it bashes where it stands; `bashSeg` branches on `s.roof`
  first. `DEF.heavy` is the round's lane and `laneLamps(i)` recolours
  the lane-head lanterns (`MIRE.laneLamps`, returned by `lantern()`).
  Variants are `opts.variant` on a zombie (`runner`/`hulk`) and read in
  five places in the constructor; the runner is `hunting` always. The
  hearth is `HOUSE.hearth`, healed in `updateDefend`, put out by
  `hearthOut()` from `roofFall` (its own bay) and `houseFallen`. The
  window pass is in `hitscan`'s breakable loop, keyed on `b.win` and the
  pane's band (`oy+1.72..2.58`, `|off|<.8`). `defBoss` is the TELL and
  `defSummon` the summon; `DEF.tellSpot` is chosen once so the rings and
  the thing agree.

- **THE PHANTOM HALL, AND TWO MORE THINGS THAT WERE THE CATHEDRAL'S.**
  `bladeMeetsStone` tests "the hall's walls" geometrically off HW/HL —
  and in the Mire that rect stands invisible across the yard's flanks,
  so every swing there bounced off nothing. Gated `!DEF.on`. **Any rule
  that reasons from HW/HL/PW/PL/PH is a cathedral rule and needs the same
  gate**; grep those names before trusting a new mode.
- **A PARRY IS A BLOW AIMED AT YOU.** The rule was "the horror is
  mid-windup or striking", and a Drowned pounding a WALL is exactly that
  for most of its life — so every cut on one clanged, halved its damage
  and froze the frame, and the blade read as bouncing off bodies. It now
  also asks that the attack is not `bash` and that the horror is FACING
  the pilgrim (within a radian). Tune that arc, not the state test.
- **The over-the-shoulder mark is SMOOTHED** (`FHUD.sx/sy`): the ray
  meets the skull's sphere one frame and the trunk's the next as a body
  bobs, and the reticle leapt a head's height with it. It eases at 16/s
  and snaps only on a jump over a fifth of the screen (a new target).
- **THE PANELS ARE TABBED** (`.tabs`/`.tab[data-t]` and `.col[data-t]`,
  `panelTab(root,t)`, remembered under `bp_tab_<id>`). The pause screen
  is four sections — the pilgrim (portrait beside its selectors), this
  run, controls, the field — and the shop three; one shows at a time.
  The `.panel` is a flex column: `.cols` scrolls and `.btns` is pinned,
  so Resume is never below the fold on a 390px phone. Every id the JS
  reaches (`heroView`, `sel*`, `ps*`, `sh*`) is unchanged; the second
  pause column was split at "The field (testing)" into its own tab. The
  title's three ways are CARDS with their own blurbs, so the two JS
  writes into `#titleHint` are gone and the hint is one generic line.
  **A harness that clicks the middle of the title screen now presses the
  middle CARD and reloads into the path**; press `#modeDefend` (or the
  card you mean) by id.

- **THE WEAPON VANISHED AFTER A BACKSTAB, AND IT WAS A THREE-ENTRY
  ARRAY.** The pose springs keep `rig._sm[joint]` as SIX numbers — the
  pose and its velocity. The backstab's aim (and the arm IK's two
  snapshots) wrote `[x,y,z]`, so `p[3]` was `undefined`, one spring step
  made the joint NaN, and a NaN matrix draws nothing, silently, for the
  rest of the run. Reproduced: after a backstab `rig.weapon.quaternion`
  read null/null/null/null and so did `_sm.weapon`. Every snapshot is
  six wide now and the spring rebuilds any state that is short or
  non-finite from the pose. **If a limb or a blade ever vanishes with no
  error, read `rig._sm[k]` for NaN before anything else.**

- **THE FIRST-PERSON SWING IS THE THIRD-PERSON SWING. THERE IS NO
  VIEWMODEL AND THERE MUST NOT BE ONE AGAIN.** Three were built and
  thrown away before this. The first turned the blade about its own
  length: sampled frame by frame the pitch never moved, all the motion
  was a yaw and a roll, and the blade at the carry pointed **(−.32, .54,
  −.78)** from the grip — mostly ALONG the view — so a yaw and a roll
  spin a stick about itself. The second gave it a real arc but a
  hand-written one, a table of axes and angles per combo: a SECOND
  animation beside the body's, which can never match it. The third read
  the motion off the rig (`bladePose`, `root⁻¹·weapon` laid onto a carry
  in the eye's frame) and was the closest, but it still carried a clone
  on the camera at its own scale, with its own gain, its own seam blend
  and its own three pages of notes.
  **Now the camera is simply put at the eye and the pilgrim's own body
  and his own weapon are what you see.** Whatever happens over the
  shoulder happens behind the eyes, because it is the same rig, the same
  pose, the same springs and the same steel. Every state, every weapon,
  every chain comes free and can never disagree with the body.
  What the earlier notes gave as reasons this could not work, re-measured:
    - **"the body encloses the lens" — WRONG, and it was a bounding
      SPHERE.** Boxes say the head holds the camera and nothing else does;
      the nearest part after it is 0.63m away.
    - **"at rest the weapon is BEHIND the eye"** (the sword's nearest
      point 1.10m behind the lens, the ultra's 1.49m) — TRUE, and not a
      fault. A man with a greatsword on his shoulder cannot see it
      either. Measured through a cut it comes round: nearest point 0.38m
      in FRONT at the strike, the whole weapon across the picture.
  **What IS true, and is the price:** the greatsword's arc lives at chest
  height and the eye is 40cm above it, so an UNLOCKED, level swing reads
  in the bottom third of the frame — measured, the weapon's on-screen
  box centres at y −1.0 to −2.6 through the cut. **Locked it is right**,
  because the lock tips the eye 6–9 degrees down onto the chest and the
  arms and the blade come up into the picture with the horror. If a
  swing ever looks empty, check whether the shot was locked before you
  reach for a pose. And at REST there is no weapon in the frame at all,
  which is also correct — see the carry, above.
- **BEHIND THE EYES THE PILGRIM IS TWO ARMS AND A WEAPON** (`fpsMaskRig`,
  `fpsMaskSet`, beside `syncFpsRig`). The keep-list is `rig.armR`,
  `rig.armL` and everything under them; the rest of the rig goes onto a
  layer nothing draws. Forty-seven meshes of eighty-three on the knight,
  fifty-two with the katana, forty-five on the wizard.
  It got there in two steps, and the first is worth keeping because the
  second does not replace it. The lens at 1.74 is inside the head AND the
  top of the trunk: measured at rest, ONE collar plate covered **0.65 of
  the screen** and the next 0.46, both straddling the near plane, and the
  picture was a teal wall with a strip of field over it. Cutting
  everything above the eye line fixed that — and left the tabard, the
  skirt and the greaves swinging across the lower frame, which is armour
  you do not need to see to fight. So the body is not drawn at all now.
  **THE ARMS ARE STILL CUT AT THE EYE LINE**, because the pauldrons top
  out at 1.92 and would straddle the near plane exactly as the collar
  did; the WEAPON is never cut, whatever height it reaches.
  Three things about it are load-bearing:
  1. **The line is taken off the LIVING rig, not the fresh one.** A rig
     straight out of `makeKnightRig` stands 19cm lower than the same rig
     once the game is posing it — the shoulder plates that come up at 1.92
     in play top out at 1.73 on the workbench, UNDER the line, and the
     first pass cut nothing. It is built the first frame it is wanted,
     against `heightAt + FPS.eyeY`, after a quarter-second of standing in
     `free` so the springs have settled.
  2. **The box is recomputed by hand.** `Box3.setFromObject` trusts a
     geometry's cached `boundingBox`, and the rig's are stale.
  3. **IT IS A LAYER, NOT A `visible` FLAG.** A masked mesh goes to layer
     3, which no camera pass renders, so it can never fight the fourteen
     places that write `visible` on a rig, nor a severed limb, nor the
     LOD. Each mesh remembers its own mask and is put back to exactly it.
  **Death takes the eye out of the helm, and the gun goes with it.**
  `updateGun` stops running when G.mode leaves 'play', so dying behind the
  eyes left the viewmodel, the crosshair and any scope hanging in front of
  the ragdoll. `syncFpsRig` (which runs in dead frames) puts them away once
  on the way down (`FPS.downHud`, `gunHudOff()`, `body.downed` hiding
  `#fpsCtl`).
  **And the GUN puts itself away.** `updateViewmodel` is the only thing
  that writes the viewmodel's visibility and it runs inside `updateGun`,
  which a blade never calls — so a viewmodel raised once stood on the
  screen for ever, with every gun in the rack showing at once because
  none had been picked. `syncFpsRig` clears it.

- **A BLADE BEHIND THE EYES KEEPS THE SHOOTER'S BUTTONS, AND THIS WAS
  TRIED BOTH WAYS.** For one build the four went away and the right thumb
  carried the third-person gesture behind the eyes as well — flick to
  roll, tap to strike, hold still for the heavy, hold and drag for the
  eye. It works, and it is wrong: in first person the thumb is the LOOK,
  and a gesture that has to decide what it is costs you the look for
  `HOLD_MS` (240ms) every time, while anything fast enough to turn
  quickly reads as a dodge (26px inside 220ms). They are back.
  So the gesture is born `'cam'` whenever `fpsMode` — the whole right half
  is the look, at once — and the buttons do the rest: either TRIGGER
  strikes, either one HELD past `HEAVY_HOLD` (180ms) also winds the heavy
  (the press still swings at once, because a tap must never wait to find
  out what it was, and the hero only reads `chargeHeld` back in `free`),
  the AIM button is the charge (`#fpsCtl.blade>#fbAds span.t::after` adds
  " / charge" to its label), and the ROLL button dodges. On a keyboard L
  winds in either view, except behind the eyes with a GUN, where it is
  the sights.
  **`fireDownT` is stamped in `fireDown()`, not at one button.** It used
  to be set only by the right trigger's own pointer handler, so a LEFT
  trigger tap after any earlier right-trigger press read as a heavy
  already held past `HEAVY_HOLD` and wound the blade on a tap. It is the
  moment the FIRST thumb went down, whichever button that was.

- **THE LOCK IS THE FOLLOW CAMERA'S LOCK, IN EITHER VIEW, AND THERE IS NO
  SWITCH.** `updateLock`'s only special case now is a GUN behind the
  eyes, which locks nothing (the crosshair IS the eye there, and an eye
  that leans on its own would pull every shot off the mark). Everything
  else runs the one rule, so the leaving (`LOCK_LEAVE`), the stickiness
  and the half-second a fallen horror keeps the eye are the same wherever
  you stand.
  **AND IT LOOKS AT THE CHEST, NOT THE HIPS.** The aim point was a flat
  `foeY + .95` (1.4 for a big one) while the eye sits at 1.74 — so the
  lens tipped DOWN onto every horror it held and you fought a pair of
  boots. It is `markY(L) − LOCK_CHEST` (.4) now: `markY` already knows
  what it is looking at (1.9 over a hollow, 2.3 a brute, 3.6 the Warden,
  its own for a crow or a heap), so a hand's drop under the ring is the
  chest of whatever is there. Measured on a hollow: at 2.1m the pitch
  goes **−20.3° → −6.2°**, at 1.7m **−26.4° → −9.4°**, at 4.8m
  **−11.0° → −4.5°**, and at 4.8m the whole body is inside the frame
  (feet −0.54, crown +0.13 in NDC).

- **THE RISE IS A LEVER BEFORE IT IS A LIFT** (`RISE_UP`, `riseUp`,
  `riseRate`, `RISE_DEEP`, `RISE_CLAW`, `RISE_PLANT`, `plantHand`,
  `riseToWalk`, `poseRise`). A hand breaks the soil and claws; the thing
  scrabbles its shoulders clear; then it puts ONE HAND FLAT ON THE GROUND
  and straightens that arm, which is what actually brings the trunk out;
  the second hand joins it and the two press the hips clear; and the last
  beat is the hands leaving the soil and the pose walking away.
  1. **THE CLIMB CAME BACK TO ZERO BETWEEN HEAVES.** It was
     `up=max(h1*.3,h2*.6,h3)` where every `h` was a bump that returned to
     zero, so the body climbed a third, sank to the BOTTOM of its hole,
     climbed two thirds, sank to the bottom again, lay buried for a beat,
     and then glided the whole way up on one ease. Measured over sixty
     samples: **0.95m given back — the entire gain — and 21 of 60 frames
     travelling DOWNWARD.** That is the whole of "it floats up and down".
     `RISE_UP` is a table of (time, height) and the interpolation is
     ASYMMETRIC because the halves of a failed lift do not look alike: a
     heave is explosive and runs out (ease-OUT), a slip holds an instant
     and then lets go (ease-IN). Now **0.17m of 2.10 given back on a
     hollow and 0.25m of 3.00 on a brute** — 8% of the climb, all inside
     the designed slips — and the floor of the grave is never touched
     twice.
  2. **`RISE_DEEP` IS PER METRE OF RIG (`*r.s`), NOT METRES.** The head's
     crown stands 1.89m above the root in this pose (2.53 on a neutral
     rig — the fold drops it), and the depth was a flat 1.55: the skull
     was **34cm PROUD OF THE SOIL on the first frame** and the first thing
     out of a grave was a face. A constant is only right for one body — at
     2.05 a brute, whose crown is 2.85 above its root, stood most of a
     metre out before it began. At 2.271 of its own scale every body
     starts with its crown half a metre under, measured hollow −0.87 and
     brute −1.13.
  3. **THE TRUNK FOLD EATS THE REACH.** The body is folded `RISE_FOLD`
     (1.3) over itself all the way up and that fold is what keeps the head
     down — so an arm "raised overhead" at `armR.rotation.x = -2.75` comes
     out nearly HORIZONTAL and the hand cleared the soil by **4cm**; what
     you saw was the weapon lying flat on the mound. Swept WITH the fold
     applied: −3.2 puts the hand 0.79m proud, −3.6 1.20m, −4.0 1.36m, the
     head still 0.22m under at all of them. **Sweep the shoulder with the
     fold applied, never on a neutral rig** — a neutral sweep says −2.75
     reaches 3.72 above the root and is useless. `RISE_CLAW` is a PULSE
     over the breach alone, and it is .45 and not .95 for a resolution
     reason: at .95 the hand stood 1.42m proud and at 383x216 what came
     out of the ground read as a FENCE POST. Anything thrust out of the
     soil has to be a DIAGONAL at this size.
  **A PLANTED HAND IS A CONSTRAINT, NOT AN ANIMATION**, which is why
  `plantHand` bisects the shoulder every frame instead of playing a curve.
  A hardcoded angle table was written and thrown away: hollows randomise
  their scale and a brute is not a scaled hollow (its planting band is up
  .42–.66 where a hollow's is .46–.78), so one table is wrong for almost
  every body in the field. Measured, both hands now hold the soil to
  **±2cm on the right and ±5mm on the left** across their presses.
  Five things about it each cost a measurement:
  - **THE TARGET IS 0.** The root carries the BURIAL OFFSET, so the soil
    is y=0 in the rig's own frame and the game adds the ground height
    afterwards. Solving against `-gy` — which looks reasonable, and was
    the first version — pins the hands a metre ABOVE the ground: the right
    hand ran −1.00 to +0.59 with a mean of +0.26 where every sample should
    read 0.
  - **THE TIP IS MEASURED PER ARM.** A hollow's LEFT ARM HAS NO HAND: the
    right forearm reaches −0.55 to its fingertips, the left stops at the
    wrist at −0.35. Taking the tip off `foreR` and using it for both put
    the left solve 20cm out, so that palm floated a hand's width over the
    soil for its whole press while every number in the solve read zero.
  - **WHEN EACH HAND CAN BE DOWN IS THE ARM'S TO SAY.** The arm is 0.59
    from shoulder to wrist and the shoulder sits 1.29 above the root, so
    while the body is two metres down the shoulder is three quarters of a
    metre UNDER the soil and **a plant is geometrically impossible** — the
    hand can barely poke its fingers out. That is why the scrabble comes
    first and both presses are in the upper half. The short left arm holds
    the soil only while the root is under −0.78 and the right down to
    −0.46, so the left joins EARLY and releases first and the longer right
    arm finishes the push. `RISE_PLANT` is
    `[rightDown, rightUntil, leftDown, leftUntil]`.
  - **THE BRACKET'S LOW END IS THE ARM'S FURTHEST REACH, and that is not
    where you would first put it.** The hand's height is not monotone in
    the shoulder angle, it is a U: measured at p .78, 0.21 at armRx −1.2,
    down through −0.00 at −0.4, up to 0.79 at +1.4. So the soil has TWO
    solutions, the bisection crossed between branches, and when the near
    one vanished the angle leapt from −0.16 to the bracket end — a 0.23m
    teleport on a hollow and 0.44m on a brute in a hundredth of a second.
    `PLANT_LO` is the bottom of that U (−.35, stable across the press),
    the function is non-decreasing over the bracket, and the clamp at `lo`
    is then the max-reach pose and moves smoothly as the shoulder rises.
  - **THE RESIDUAL IS NOT A WEIGHT.** Fading the solve out as the arm ran
    out of reach (`res>.02 ? max(0,1-res*2.2) : 1`) is a switch, and a
    switch is a discontinuity. It guarded against nothing: out of reach,
    the bisection already returns the lowest angle the shoulder CAN hold.
  - Cost: **13–19us per rising body per frame** (software-rendered
    harness, so the spread is the harness) against 1.4us for the same pose
    with no plant — about 0.1% of a 60fps frame, and only while something
    is rising. The ancestors are walked once per solve, not once per step.
  **`eff` WAS DISCONTINUOUS AT EVERY BREAKPOINT IN THE LADDER**, and the
  shudder, the head, the arms and the legs are all hung on it, so all of
  them stepped together at every join. The cause is the EASE, not the
  table: an ease-out segment arrives with a derivative near zero and the
  next leaves with its steepest, so a central difference over a hundredth
  of a second reads a cliff. Measured across p .86, `eff` jumped 0.35 in
  one frame and every channel moved in exact proportion to its own eff
  coefficient — kneeR −0.209 on a −.6, legR +0.174 on a +.5, head +0.187
  on a +.55. `riseRate` reads the rate over THREE widths and averages.
  **A one-sample derivative of a piecewise-eased table is always a cliff;
  do not narrow that window.**
  **AND A BLEND WANTS SMOOTHSTEP, NEVER EASE-OUT** (`sstep`). `easeOut`
  has its STEEPEST slope at u=0, so the rise-to-walk hand-off spent eight
  per cent of the whole gap on its first frame — a 0.24m step in the hand,
  right at the seam it exists to hide. Every weight that blends one pose
  into another goes through `sstep`; the ones that describe a MOTION (a
  hand swinging over, a heave) keep their ease. For the same reason a
  raise that hands over to a solve must fade on its own RELEASE and not
  against the solve's weight — fading `lRaise` against `lOn` multiplied
  two fast ramps and stepped the left shoulder 0.355 rad in one frame.
  **IT FLOWS INTO THE WALK BECAUSE THE LAST BEAT IS THE WALK.** Horror
  rigs are `smoothPose:false`, so a hand-off with nothing across it IS a
  snap. `riseToWalk` snapshots the rise's channels, evaluates
  `poseWalk` at the phase the chase will use that very frame
  (`G.time+this.homeX`, passed in as `wt`), and lerps between them over
  the last `1-RISE_WALK`. Measured, the pose step at the hand-off is 0.
  **THE BOSS'S ENTRANCE IS NOT THIS.** The Warden rises in 1.1s inside its
  own cutscene and hands over to a fight, not to a walk; there is no room
  in a second for two plants to read. It is told apart by having no walk
  phase passed in (`lever===false`) and keeps the old flat depth, so its
  entrance is untouched.
  **THE RISE CANNOT BE INTERRUPTED, so every beat is always seen:**
  `wake()` returns early unless the state is `dormant`, nothing else
  writes `state='rise'` on a live body, and a rising horror is excluded
  from auto-target, lock and `execTarget`. It runs the full 2.6s (1.1s for
  the boss — **if a harness reads 1.1, it picked the boss**; filter
  `!x.boss&&!x.mini`).
  Two more harness traps: `rig.imp` (the LOD impostor, three boxes, a
  direct child of root) is the topmost mesh on the rig at 2.21, so exclude
  it and the shadow disc's `lodKeep` or every height measurement is the
  impostor's; and **`min y` of the forearm group is the ELBOW when the arm
  is raised and the fingertips when it is planted** — which is why an
  early sweep concluded the hand could not get within a metre of the
  surface.

- **THE LAG BEFORE A FINISHING CUT WAS SHADER COMPILATION, EVERY CUT.**
  `splitEnemy` clones every material on the body with a clipping plane,
  and a clipped material is its own shader program. three.js counts the
  materials on a program and DELETES the program when the last is
  disposed, so the halves' five programs (a Basic, two Phong, two
  Lambert) were linked on the frame of the hit and destroyed 2.8s later,
  and the next cut linked them again. Measured: the hit frame 1250ms plus
  650ms on the one after it (the GPU process compiling at first draw);
  now 216ms and no link. Two halves to the fix, both needed:
  1. **`THREE.Material.prototype.dispose` is wrapped (beside
     `localClippingEnabled`) so the first material to reach each program
     is kept in `PROG_KEEP` and the program lives for ever.** The game
     needs about thirty; a program is a few tens of kilobytes. Every
     effect that clones-shows-disposes (bone pieces, halves) is covered
     without knowing about it.
  2. **`clipWarm(rig,kind)`** compiles the halves' programs when the horror
     is BUILT (boot on the field, the wave's spawn in the Mire) and
     `warmEffects()` at boot does the trail, the drop's face, a bone piece
     and a Line. The stand-ins ride a metre ahead of the eye
     (`clipWarmPlace`), invisible: the clipped ones discard every fragment
     (plane constant +1e6), the rest are alpha 0 or add black.
     **What has to be drawn was found by measurement and is not
     explicable from the source:** one triangle per material class linked
     every program and the hit still stalled 400-530ms; a clone of the
     whole body alone, the same; a clone of the body PLUS one small
     stand-in per part, nothing. Both are drawn, two frames each, once per
     kind. Whatever the driver keys its pipelines on under the program,
     that covers it. If the stall ever returns, hook `gl.linkProgram` and
     time `renderer.render` per frame (the harness in the notes did
     exactly that): a stall with no link and no render time is the GPU
     process, and the answer is a more faithful stand-in, not less work.
  - **A stand-in's GEOMETRY is part of the key.** The trail's stand-in on a
    bare triangle left `vertexAlphas` undefined where the real trail's
    colour attribute makes it false, and the real trail linked its shader
    again on the first swing. A stand-in carries the attribute set of the
    thing it stands for.


- **THE CASTLE AND THE RIDER** (`CASTLE`, `CHUNKS.castle`, `castleStone`,
  `castleWalk`, `castleMats`, `winchStruck`, `castleTick`, `castleHost`,
  `RiderHorror`, `makeRiderRig`, `makeRiderFootRig`, `riderHarness`,
  `riderYard`, `riderFell`, `swingFlail`, `cutRider`). Asked for by name:
  hex 30 of the first path mode is a castle, a waypoint (the path goes on
  past it), with a new boss, and a gate opened by a lever or a bell. The
  winch is the bell's machinery (`tough` + `onHit`), so any blow or round
  is one turn.
  - **It takes the cathedral's slot.** 30 is a multiple of `cathEvery`, so
    `startTile`'s `cath` excludes `castleK`, and `ravineStart`'s room stops
    short of it as it stops short of a cathedral. It is a `SPECIAL` with
    `p:0`, which the roll never draws; `specialAt` answers it by index.
  - **The ends of the curtain run down the cliff** (`CLIFF` 16m of wall
    under the rim) because the crag's edge (`CASTLE.edge`, 30) is past the
    corner towers: without the spurs there was a 1.8m strip round each
    corner tower to walk past the gate on. Measured: walking straight at
    the shut gate stops at zl 30.95 (the grille is at 30.3); at the wall at
    x 12 and round both ends at x ±29, 29.45; at x 31.5, off the cliff.
    The rear gate stops a body at zl −23.05 until the Rider is dead.
  - **Draws.** As first built the castle view cost 382 draws at the
    approach and 311 in the yard, against 85 on an ordinary stretch: the
    two portcullises were 27 meshes each, the winch 20, and the horse 57.
    Folding each rigid set on its own (`bakeStatic` on the grille, the
    winch's frame and wheel, and three sub-groups of the horse) took it to
    278 and 252 with the triangle count identical (24.2k / 21.8k) — the
    check that the fold lost nothing. Castle meshes 118 → 47, the Rider's
    107 → 74 (the rider's humanoid is most of what is left).
  - **The banners were black**, three colours running, and the cause was
    the texture, not the hex: `rag` and `cloth` are dark weaves, and a
    saturated colour multiplied into one under a Lambert face comes out
    near black. Recoloured pure green to prove it, it was still dark green.
    An untextured `lam` reads as red. The horse's caparison went the same
    way.
  - **Harness traps.** Everything spawned for a tile arrives a couple a
    frame through `drainSpawns`, so moving the guards aside once at the
    start misses the ones still queued; the third of three winch swings
    was once taken by a brute that arrived mid-test. An unlocked strike
    turns the pilgrim to where the CAMERA looks, so point `G.camYaw` at the
    winch (−π/2 faces +x). And the 800-marrow Fallen One arrives on the
    path too: the Rider's two halves are worth 1150, so a cutscene starting
    after the Rider dies is the angel, not a bug.
  - Measured end to end on `?castle=3`: three sword swings wind the gate,
    the scene plays, the charge floors a standing pilgrim for 20 and runs
    on 34m to skid and wheel; the horse at zero throws the rider, the bar
    reads 50% and hands over; the rider on foot killed lifts the keep and
    the walk on to hex 10 tears the castle down with 0 errors.

- **NOTHING STOOD CLEAR OF THE PATH'S ROAD** (`roadPlan`, `BUILD.plan`,
  `nearRoad`). Reported as gravestones on the path; measured with a
  harness that walks forty hexes on each of several seeds and, for every
  hex, lists every obstacle and breakable of that hex within a road's width
  of that hex's own `roads` segments. Over 160 hexes on four seeds: **48
  gravestones, 27 trees, 24 causeway stones, 37 lengths of ruin and chapel
  wall, 12 stones and a lantern on the fork's branches** — all ON the road.
  The cause was the build order: a chunk is built in step 0 and the road
  laid in step 1, so every `clearSpot` asked a road list without this
  hex's road in it, and on the path a wedge's axis is the road. Two more
  things fell out of it:
  - the ruins' "nudge off the road" was reading OTHER hexes' roads, which
    are stored in the world's frame while a hex is built in its own — the
    start's ring road lies under the first house's spot, so the nudge swung
    the house ONTO the path's road. During a build `nearRoad` now reads the
    plan alone.
  - the chapel was centred on the axis, so the road ran in at its door and
    into its back wall; the causeway's stones were strung down the axis;
    the fork's shrine stood square on its own branch; a lantern at x 2.3
    could stand on a fork branch. Each has a path branch now, gated on
    `BUILD.plan` (the field's layout and its draws are untouched).
  After: **0 on the road over 320 hexes on eight seeds**, apart from the
  castle's two portcullises, which lift.
- **THE ARM'S INTRODUCTION WAS MESSY, AND IT WAS TWO THINGS.** Filmed a
  frame every 0.3s through the scene. (1) The first eruption was UNDER the
  pilgrim, and a scene is shot along the line between him and the thing
  (`CUT.base`), which there was `atan2(0,0)` — the shots came from an
  arbitrary side, often through a wall, and the eruption floored him and
  `cutPlay` stood him back up inside the bones. The first tell is at home
  now, a dozen metres ahead. (2) The scene held the Arm's `x/z` from its
  first frame, and with the hand still buried that is the PALM, six metres
  toward the pilgrim: every orbit was centred on empty ground and the lens
  sat 12–15m out instead of 7–9. `this.x/z` is the root while its own scene
  plays. The roar is shot round the hand (`cutOrbitOn`) at its rest height
  (6m: at the scene's start it is under the soil, so it cannot be read
  there), and the title from the side, because at rest the arm leans out
  over the pilgrim and a lens between them is under the hand. Its idle
  cooldown no longer runs during the scene — it went straight back under
  the moment the name was up.

- **BATCH ONE OF THE NEW HORRORS: THE SHIELDBEARER, THE FOG WRAITH, THE
  RAVINE WYRM.**
  - *The Shieldbearer* (`addShield`, `shieldBlocks`). Measured by calling
    `meleeHit` against one standing on guard: a light blow from in front
    did 0 and threw the pilgrim into `recoil`; the fourth light one broke
    the guard (stagger, `guardT` 2.4); a blow while broken did its 20; a
    charged blow from in front broke it outright for 0; from behind a blow
    landed (36, a telling one). Left to fight a standing pilgrim for five
    seconds it had its shield up 45% of the frames and struck five times.
    The first version of the gun hook returned `undefined` from `gunHit`,
    whose caller reads `.kill` — it would have thrown on the first round.
  - *The fog wraith* (`FogWraith`, `wraithTick`). The first lunge glided a
    fixed 2.7m from six metres and lingered 3.5m out: it never hit, and it
    was never in reach to be punished. The glide is sized to the distance
    now (it ends 1.1m off) and the claw is checked at the END of the glide
    (checked at 60% of it, it still missed). A second wraith stalled at
    14m, held off by the rim; a drifting wraith that stops closing for 2.5s
    slips through the fog onto its ring. Two in step manifested together;
    they take turns. After: a heart every three seconds or so against a
    pilgrim who does nothing, and 0 damage to one struck while faded.
  - *The Ravine Wyrm* (`RavineWyrm`, `makeWyrmRig`, `cutWyrm`). At first
    build (28 segments at .62, a third of today's thickness) it read as a
    pale thread over the wall across the ravine; it is 24 at .8, 1.6x as
    thick, with a head half again the size, rearing to 5.2m. The entrance
    was first shot with the lens swung a radian to the side, and in a
    ravine that is up the wall's slope with the soil filling half the
    frame; it is shot along the trench now. The LIE after a snap was 1.1s,
    which is less than the knockdown it deals, so there was nothing left of
    the opening by the time the pilgrim was up; it is 1.6s. Measured on
    the ravine-only path: under → strike (the scene on the first rear) →
    snap (a standing pilgrim floored for 20) → cross → strike → erupt, and
    killed it is pruned with its tile's other dead. 0 errors.

- **BATCH TWO: THE LAMPLIGHTER, THE OSSUARY SWARM, THE HANGED.**
  - *The Lamplighter* (`makeLampRig`, `lampNear`). A hollow two metres off
    one read `lampNear` true with eyes `ffa040`; one fifteen metres off read
    false. Killed, the near one's eyes went back to `_eyeBase` within a
    third of a second (the cache is 20 frames). The lantern is not a light:
    the pool stays at its count.
  - *The Ossuary Swarm* (`OssuarySwarm`). At a bite every 0.6s it took 40
    of a pilgrim's life in four seconds of standing still, which is a death
    to something that looks like litter; it bites every 0.8s now. A light
    blow of 20 killed 3 pieces; a charged one 16; it scattered under five.
    Sixty pieces, two draws.
  - *The Hanged* (`Hanged`). Hangs 3.35m up by its own rope. Walked under,
    it dropped and the pilgrim went to `'grabbed'`; pressing threw it off
    into its stunned lie; killed, it shed its 30. A roll's iframes at the
    end of the drop put it in the dirt instead (`'down'`). 0 errors.

- **BATCH THREE: THE DROWNED BRIDE, THE GARGOYLE, THE FROSTBOUND.**
  - *The Drowned Bride* (`DrownedBride`). On seed 2 the first river is hex
    17; she was sown in its water (x 13.6, 2.7m off the channel's line).
    Walked up the bank from ten metres: she rose at 2.8m, reached, lunged,
    and the pilgrim was grabbed and dragged 1.5m toward the channel before
    five presses threw her off. 20 struck while she founders did 30; while
    she is under, 0. Her body is sunk 3.4m under the bed, not hidden,
    because `lodUpdate` owns `body.visible`.
  - *The Gargoyle* (`Gargoyle`, `PERCH`). The first perch sat on the aisle
    wall's top at x 12.9, and the aisle's lean-to roof starts at 13.4 on
    the wall's head and climbs inward: at 12.9 its slates are 0.3m above
    the wall, so the feet stood inside the roof. It crouches on the eave's
    edge now (13.3, 0.6 up). Against a pilgrim who stands still the first
    cut hit him eleven times in fifteen seconds: the dive, and then the
    claw straight after it, while he was still getting up. The claw waits
    0.9s after landing now, and the circling is longer (2.2 to 3.4s). A
    blow on it while landed did 20; on its perch or aloft, 0.
  - *The Frostbound* (`Enemy.frost`, `ICE`). Seed 7 in snow: 2 of 12
    hollows frozen. Encased, the root stood on the ground (0.09 down, for
    the snow). Four metres off it burst, left one patch and went straight
    to the chase. Moving at 6 m/s with the stick let go, the pilgrim slid
    3.9m in half a second on the ice and 0.9m on the snow beside it. The
    first ice was near-white and vanished against the snow; it is a darker
    blue now, which reads as cleared ice.

- **BATCH FOUR: THE OSSUARY KING, THE SHADE.**
  - *The Ossuary King* (`OssuaryKing`). In the codex it first framed its
    knees: the codex sizes its lens from `markY`, and a `markUp` of 2.2 is
    a hollow's height, not a 4m giant's. It is 3.6 now. From eight metres
    it rose, leapt (it was more than seven off), then stomped and swept in
    turn, an attack about every second and a half; a pilgrim who stood
    still was hit fifteen times. Driven to 69%: it came apart, its one
    sphere was the heart, and a 20 on the heart did 50. Hit once there
    (under 90), it rebuilt with 63 back (7%).
  - *The Shade* (`Enemy.shade`). Unseen until woken; woken, the bar read
    THE SHADE. Swung at from 2.5m twelve times with its cooldown cleared,
    it rolled out seven times (it rolls 60% of the time). At 40% life with
    eight metres of room it drank once: 86 back, a third of 260, one flask
    left. The field's comes once, at twenty kills.

- **THE AUDIT AFTER THE ELEVEN (`isHost`, `staggers`, `alertPack`).**
  Every horror of its own class — the Arm, the Rider on its horse, the
  wraith, the Wyrm and all of the eleven but the variants — was open to
  the player's blows that write a HOLLOW'S state onto whatever they meet:
  the thunder's hold and the stuck katana write 'stagger', the iai and
  the backstab 'held', the earthshaker 'down'. Those classes have no such
  state, so the horror stood where it was for good. Measured on the
  pushed build: the finishing stab (`backstabTarget`) chose the bride,
  a landed gargoyle and the swarm; after, none of them. Worse,
  `alertPack` called `wake()` on anything lying 'dormant' within eight
  metres of a death, and the swarm and the Wyrm lie 'dormant' with no
  `wake()`: `e.wake is not a function`, thrown from inside a kill. The
  swarm has a `wake()` now (a death in the bowl gets it up); the Wyrm is
  skipped. A crit's blast also scattered the Shade into white bones (it
  is not `big`); a mini is never scattered now. And on a snowy path two
  Frostbound in three were ROAMING hollows, which `patrol()` stood up and
  walked about still in their ice; they stay put. The Shade's roll set
  `untouchable` and cleared it only when the roll ended, so a roll cut
  short by a freeze could leave it untouchable; it is set every frame.
  A blade stroke through `meleeHit` (not `takeHit` straight) did its 20
  on the bride, a landed gargoyle, the King, the Hanged down, the Shade
  and the Frostbound, and killed three pieces of the swarm.
  The gargoyle's perch was checked by picture at last, through the codex
  lens: it crouches on the aisle roof's eave over the carved spout.

- **WHAT THE MARROW REMEMBERS (`LORE`, `meetTick`, `loreBest`).** The path
  and the ravine ended with a line of totals and kept nothing; the field
  kept nothing either; only the house kept a best. And none of the eleven
  new horrors but the bosses was ever named in play: a Lamplighter came at
  you with no word for what it was. One record now, `bp_lore`: met,
  felled (by codex key, counted in `shedMarrow` because every kill goes
  through it), and the best of each mode. Measured on the path: a
  Lamplighter four metres off put up its card ("the host, burning / the
  Lamplighter") inside half a second, was tallied when killed, a death
  eight hexes on wrote `best.path={hex:8}` and "the farthest yet", and the
  title after a reload read "best · hex 8". The codex's stats line reads
  "felled 1" for it, and "not yet met" for the swarm.
  The ice left by a Frostbound was near white at noon: a pale blue under a
  noon sun on snow grades to white. It is a dark slate (0x2c5070) now, and
  reads blue at noon and at night.

- **KEPT ON THE DEVICE (`sw.js`, `keepAsk`, `saveOut`/`saveIn`).** The
  records were always on the phone (localStorage), but there was a
  manifest and no service worker, so the game needed a signal to load, and
  on an iPhone Safari deletes a site's storage after seven days unused
  unless it is on the Home Screen, whose storage is SEPARATE from Safari's.
  `sw.js` keeps the page, the manifest and the icons, network first (a
  cache-first keeper would pin a phone to an old build). Measured over
  http: the keeper took all eight files; with the network cut, a reload
  booted the title and a mode switch (a new page load, `?mode=path`)
  booted the path. A save copied out (218 characters) and loaded into a
  fresh profile brought its "best · hex 17" and 42 felled hollows with it;
  a pasted "nonsense" was refused. The first layout of the record tab put
  the save buttons below the fold of a landscape phone; they lead now.

- **CLEAN CANVAS UPLOADS (`cleanCanvasUploads`).** In Safari (iPhone and
  Mac) every soft glow, light pool and see-through gradient showed random
  red, green and blue speckles; Chrome was clean. Safari garbles the
  semi-transparent pixels of a 2D canvas uploaded to WebGL as itself, while
  the same canvas read with `getImageData` is clean (found in another
  project). WebGL's `texImage2D`/`texSubImage2D` are patched before the
  renderer exists to upload the `getImageData` pixels instead. It is placed
  after `'use strict'`: above it, the directive stops being the script's
  first statement and the whole game silently leaves strict mode.
  Measured in Chromium: uploading the ImageData gives byte-identical texels
  to uploading the canvas for all eight cases (flipY on/off, premultiply
  on/off, texImage2D and texSubImage2D) on a gradient with 3000
  see-through texels, so colour and orientation do not move. At boot 76
  canvases go through it (about 90ms in all, once, in software GL). In play
  only the ground paint (`GP`, 1024 square) is re-uploaded often: once per
  boot print or scar, about once a second walking in snow; the read adds
  about 3ms to each (3.8 to 6.7ms, software GL). The repainted canvases
  (`GP`, the bark and stone marks) are made `willReadFrequently`, which on a
  phone keeps them in memory so the read is not a GPU readback; it changes
  nothing in a headless browser, whose canvases are never on the GPU. Not
  yet seen in Safari from here: `?rawcanvas` turns the patch off for a
  side-by-side on the device. If the ground paint ever hitches, upload only
  the painted rectangle (`getImageData` of it, through `texSubImage2D`).

- **THE OSSUARY SWARM, REMOVED.** It was felt to be silly, and taken out
  whole: the class, its sowing in the sunken hollow's bowl (the bowl keeps
  its bone piles, and past the eighth hex sometimes the King), its spawn
  kind, its codex entry and its `BP` handle. Its `wake()` went with it, so
  `alertPack`'s guard is what keeps a dormant class without one safe. A
  browser's lore may still hold felled swarms; `felledLine` drops kinds
  the codex no longer has.
- **THE VERSION AND CHECK FOR UPDATES (`BP_BUILD`, `checkUpdate`).** A hand
  version could not be trusted to be bumped on every push, so the build is
  the commit count, stamped by `pages.yml` at deploy (166 when it came in).
  Tested as deployed, over http with a stamped copy: "up to date"; a new
  build put behind it made the button read "update to v1.0.167 — tap"; the
  tap reloaded into v1.0.167; with the network cut the page still loaded
  and the check said "no signal". The first update awaited
  `registration.update()`, which never resolved under test, and the page
  never reloaded; it is fired and not awaited now. The keeper had to change
  too: the page itself is fetched `no-cache`, because GitHub Pages lets a
  browser keep the page ten minutes, and a reload inside that window would
  have shown the old build after an update.

- **THE TITLE MENU (`MENU`).** The old title was four equal cards of
  paragraph text, a breathing "touch a way to begin", the codex button, a
  line of controls and a version stamp, all at once. Worse was what a tap
  did: every card but the page's own RELOADED the page into its mode and
  showed the same title again, so a way took two taps with a reload
  between and nothing said so; and a tap on empty space began whatever the
  page happened to be. And two of the four cards, the path and the ravine,
  were one way on different ground. Now: a list of three ways (the
  ravine is the path's second route, each route keeping its own best), the
  codex under a rule, and one card for the chosen way with its best and a
  single BEGIN. Beginning a way the page is not reloads with `?go=1`, and
  that page begins at the end of its boot without showing its title
  (`html.going`, set by a line in the head before the body is drawn). A
  phone will not start sound without a touch, so `wakeOnTouch` starts it
  on the first. Measured: each of the field, the path, the ravines, the
  house and the codex began (or opened) from one tap of BEGIN; a reload of
  a `go` page is the title; the controls line went (the pause screen has
  them) for a "turn the phone" note in portrait. The first cut chose the
  menu's way before the world was built, when `PATH.on` is still false, so
  a path page opened on the field; `menuInit` runs after `buildWorld`.
  The names alone stand in the list: with their epithets beside them they
  wrapped on a phone.

- **The controller, and the picture.** Asked for together: a PS5 pad on a
  desktop or a phone, and more resolution without losing the console.
  The pad is the Gamepad API polled once a frame (`Input.pad`), since a
  browser raises no events for a pad's buttons; it has to run before the
  pause check in `frame`, because a paused frame returns before `poll`
  and OPTIONS could then begin a pause and never end it. It writes into
  `st`, so nothing downstream knows about it. Held things (`PAD.trig`,
  `PAD.ads`, the sticks) are folded in `poll` beside the keys. R2 behind
  the eyes with a blade waits `HEAVY_HOLD` like the touch trigger, or the
  wind would beat the cut on the same frame. The panels are walked by a
  cursor that raises `pointerdown` on what it stands on, so there is no
  second set of handlers; the shop redraws itself on a purchase, so the
  cursor re-finds the nearest thing to where it stood. Proven with a
  stubbed `navigator.getGamepads` headless: menu, begin, walk, look,
  strike, roll, charge (`charge` then `dslash`), lock, view, rumble, the
  pause cursor and tabs. NOT proven on a real DualSense, and the
  unmapped Firefox order (`PAD_RAW`) is from documentation only. With the
  lock held the right stick does nothing, which is the lock camera's rule
  and not the pad's.
  The picture is `VIEW.res`: 1, 1.5 or 2 times the 216 lines, capped at
  the glass. What keeps it the same game is that the snap grid and the
  dither grid do NOT follow it: `snapUniform` and the grade's `uSize` are
  set from the console frame (`bw`,`bh`), and the two shaders that
  stipple by `gl_FragCoord` (the leaves, the slash arc) divide by
  `uResK`. Compared at 844x390: `sharp` and `fine` clean the edges and
  leave texels, wobble and dither chunky. Frame cost was not measurable
  here (software GL); it is fill only, and wants a phone.

- **The pool went out with the first hex.** `addLight` makes the twelve
  pool lights lazily, the first time a lantern asks, and that is inside
  hex 0's `tileCapture` window: so `tileCommit` recorded the pool as the
  hex's own scene children and `teardownTile` took it away with the hex.
  Measured on the path at z about -83: pool lights in the scene 12 to 0,
  seven lit programs relinked in one frame (371ms, then a 1.1s stall), and
  `syncLightPool` writing into lights that were no longer anywhere, so no
  lantern lit the ground for the rest of the run. `tileCommit` now passes
  over the pool. After: twelve in the scene at z -260 with hex 0 gone, and
  no link. Found by the audit's performance pass, which also measured: a
  red hollow's clone was made without `psx()` (three programs linked the
  first time one appeared, 161ms, and it did not wobble); `airSlash` had no
  caller and is gone. Left alone and written up for a decision: 39 live
  point lights on the field (the pool is the path's only), 77 draws for the
  pilgrim's rig in every mode, about a hundred one-quad glow draws, the
  pews' hundred draws at a path cathedral, and the ground paint reading
  back its whole 1024 sheet for each mark.

- **After the audit: the pool everywhere, a quicker fold, and a lighter
  page.** The field had 39 point lights in the scene and the Mire 29;
  `addLight` now pools in every mode, so each has the twelve nearest and
  the seven that were never lanterns: 19, counted in the field, the Mire
  and the path. The hearth is in no `lanternLights` entry, so it is found
  through `LPOOL.extra`. What is lost: a lantern past the twelve nearest
  lights no ground, which a scope can see.
  `bakeStatic` pushed every float onto a plain array and converted it
  afterwards, which was 246 of the 416ms four path cathedrals cost to
  build; it now counts first and pours into typed arrays.
  And the page is served without its notes. Comments are a third of the
  script (493 KB) and about 212 KB of the gzipped download. The deploy
  strips comments and whitespace only (terser, no compress, no mangle,
  quotes kept): 670 KB to 437 KB gzipped. Renaming would save about 20 KB
  more and cost readable stack traces and `window.BP`, so it does not.
  The update check reads the `BP_BUILD` and `BP_MAJOR` lines out of the
  live page's text, so the script fails if either changes by a character.
  `check.yml` boots the stripped page as well as the source.

- **The stone's own shade.** Asked for as "baked lighting". A prototype
  injected from outside (`tools/bakelight/`, sheets in `docs/bakelight/`)
  tried sky occlusion per vertex, contact shade in the ground's paint
  sheet, and a baked moon shadow, over the field, the path, the ravine and
  the Mire. What it found: the nave and the doorway are the whole win;
  open ground sees the sky and gains nothing; the baked shadow is nothing
  at noon and blotches at dusk on a ground too coarse to draw it, and
  would be wrong whenever the hour turned. A plain vertex colour was the
  wrong carrier, because it dimmed the lantern pools under the roof.
  What went in is the narrow part: `bakeSky(cath)` after the cathedral's
  fold. The cathedral turned out to be nine folded meshes and one plane
  (102k vertices), so the folds are both casters and receivers and no
  geometry is cloned. Sixteen 512 depth maps of proxies in a scene of
  their own, one readback each; `aBake` is one normalized byte a vertex
  and scales the hemisphere's irradiance in a twin material. The twin
  shares the original's `color`/`emissive` objects, so a tint reaches
  both. Measured here (software GL): 400ms at build, six twins, five more
  programs, draw calls unchanged. Compared in the nave at noon, dusk and
  night: clear at noon, slighter after dark, where `G.naveDim` had already
  dimmed the sky's light for the same reason (both are kept; the floor is
  .42). NOT measured: a phone's readback time, which lands in the
  cathedral hex's build on the path. If that hitch shows, spread the
  sixteen maps over frames. Not done: the paint-sheet feet (two functions
  wipe that sheet), the castle, the Mire's house.

- **three.js r128 to r187, and the picture did not move.** Fifty-nine
  revisions in one step, with the look held to the pixel. The whole
  account, the table and the sheets are in `docs/three-r187/`; this is
  the part worth remembering.
  WHAT HAD TO BE FOUND FIRST: a way to tell. A game that runs on
  `Math.random` and the wall clock never draws the same frame twice, so
  `tools/three-parity` gives the page a clock and a dice of its own before
  its first script runs (`__pump(n)` turns frames, the timers ride on
  them), and gives the LIBRARY a separate dice (it rolls four times for
  every uuid and each revision makes a different number of them; the
  caller's line number tells the two apart, the library being one line).
  Two runs of r128 then differ by nothing at all, in every shot. That is
  the floor everything below is read against.
  WHAT r128 DID THAT r187 DOES NOT, each put back (`legacy.js`, `PATCHES`):
  1. Lambert lit at the vertex (gone in r144). Restored as the material's
     own shader in `ShaderLib.lambert`, with `lights_lambert_vertex` a
     chunk again so `skyTwin` can still rewrite its hemisphere line.
     `flatShading` was "not a property" of r128's Lambert (it logged a
     warning at every boot, for years): the world's faceting
     is its GEOMETRY's normals. A property accessor keeps it without effect.
  2. Light units. r128's shaders multiplied irradiance by pi and its
     Lambert BRDF divided it out; the library later dropped the pi, and in
     r165 the switch that kept it.
     The pi is back in the ambient and hemisphere terms, in the Lambert
     sum and in Phong's `RE_Direct`, and the point light's falloff is the
     old `(1-d/distance)^decay`. Intensities in the game are untouched.
  3. Colour. `ColorManagement.enabled=false`. r128 stored every texture
     RGBA8 and decoded sRGB in the shader AFTER filtering; r187 would
     store SRGB8_ALPHA8, which decodes BEFORE filtering and so changes
     every mip level of every dark, busy texture. A source patch keeps
     RGBA8 and sends every sRGB map down the decode path three keeps for
     video. A render target was written in its `encoding`; r187 writes
     every target linear; a second patch writes it in its texture's
     `colorSpace`.
  4. Things nobody would think of. A see-through two-sided face is now drawn
     twice (back, then front): `forceSinglePass` for all. An
     opaque material's alpha is now forced to 1: written as given
     again (it reaches the pause portrait's canvas). The Blinn-Phong
     Fresnel takes V.H where r128 took L.H, equal on paper and a unit
     apart in a float: r128's arithmetic. `LatheGeometry` now works its
     normals out analytically and every highlight on a helm
     and a pauldron moved: r128's file, whole, and `ExtrudeGeometry`'s
     with it (other diagonals on the caps). `MeshDepthMaterial` packs
     with R as the top byte (`bakeSky` reads it the new way round).
  5. Programs. r187 keys a program on things r128 did not (see-through
     or not, normals or not, "flat" for a Lambert without normals): three
     more programs on the field, each a stall at first draw. Patched out
     of the key; the count is r128's again.
  6. The card's unpack state. r187 CACHES `pixelStorei` in
     `renderer.state`. `flushPaint` (main's partial upload of the ground
     paint, merged in afterwards) called `gl.pixelStorei` itself, which
     under r187 leaves the cache believing the old values: the next
     texture three uploads would skip its own flip. It goes through
     `renderer.state.pixelStorei` now. Any raw GL on three's textures does.
  WHAT DOES NOT MATCH, and is left: a render target without a depth
  texture had a 16-bit depth buffer and has 24 now, so the pause
  portrait's z-fighting specks (63 pixels of 48,000, on the belt and the
  pauldron trim) fall differently. Proved by giving r128 a 24-bit buffer:
  the portraits are then identical. And cones no longer carry a zero-area
  face at the tip: 350 fewer triangles on the field, the same picture.
  WHAT IS GONE: WebGL1. r163 dropped it, so a device without WebGL2 does
  not start (every iPhone since iOS 15 has it). `HAZE_SEP`'s fallback is
  now dead code, left in place.
  THE LINE IS BUILT (`tools/build/three/build.js`, esbuild, from three's
  `src/`): there is no UMD build to inline any more. It carries only the
  names the game uses (read out of `index.html`), so a new `THREE.Name`
  is a rebuild, and `parse` runs the line in a bare VM and says which
  name is missing. `check.yml` rebuilds it and fails on a byte's
  difference. 603 KB to 591 KB; gzipped 148.7 to 148.6.
  After main's batched glows, folded rigs and partial paint were merged
  in, the whole set was shot again against main on r128: 32 of 39 frames
  identical, six within fourteen pixels, the portrait as above.
  NOT measured: a phone, and Safari. The clean-canvas path was checked
  here (every canvas still arrives as `ImageData`: r187 uses
  `texStorage2D` and a seven-argument `texSubImage2D`, which the wrapper
  already covered), but the speckle it prevents only shows on Safari.
- **The rest of the audit's draws.** Four things, each measured against the
  build before it on one frozen frame (seed 7, night, 844x390):
  field 517 draws to 387, path 467 to 283, ravine 452 to 303, Mire 232 to
  221; triangles unchanged.
  THE GLOWS. A hundred Sprites, one draw each, are now two meshes
  (`glowSync`). What made it safe is that they are additive and write no
  depth, so order means nothing. What made it small is that `glow()` hands
  back an Object3D with the few things callers used of a Sprite, still a
  child of the scene, so `tileCapture`/`tileCommit`/`teardownTile` count,
  shift and remove it as before. The batch meshes are made at definition,
  before `buildWorld`, because anything made inside hex 0's window is torn
  down with it (the light pool's bug). The shader is the Sprite's own
  chunks (fog, encoding). Lost: per-sprite frustum culling (nothing) and
  depth ordering against other see-through things (the wisps draw last).
  THE PEWS AND PILES. A pew was five boxes; broken, it is thrown away and
  replaced by planks, so nothing needed its parts: one shared `PEW.geo`,
  kept out of teardown's dispose. A bone pile is folded on the path only;
  on the field `bakeWorld` already takes the bones into its cells and
  skips anything already baked.
  THE RIGS. The audit hoped for 77 to 30 on the pilgrim. Measured: his
  wardrobe gives him 34 materials, so joint-and-material folding could
  reach 50 at best, and `dressSnow` reads each mesh's own height and the
  first-person mask takes arm meshes singly. So his body is left alone and
  only a plain blade's furniture is folded (77 to 60). The host is where
  it pays: a hollow 37 to 21. `foldRig` excludes whatever the rig holds by
  name, found by walking the rig's own properties. Stress run on folded
  rigs (field, snow, path): sixteen severs, three splits, two home runs,
  hits, kills, first person and back: no error, no NaN. The first cache
  key was exact to a tenth of a millimetre and a hollow's scale is any
  number, so the cache grew with every horror sown (1431 geometries at hex
  80 against 1111). Keyed to two centimetres it saturates: 258 entries
  after 800 spawned hollows, and 1052 geometries at hex 80.
  THE PAINT. A mark re-read and re-sent the whole 1024 sheet. Now the marks
  keep a box and `flushPaint` sends that box with `texSubImage2D` on
  three's own handle, from `getImageData` (the Safari rule). Identical
  pixels to a full upload; a mark's frame 9.4ms to 2.9ms here.
  Also seen: r128 warns that `flatShading` is not a property of
  MeshLambertMaterial. `flatMat` asks for it and has never had it; the
  facets come from unshared vertices.

- **HERO_HI, the crisp pass, removed.** A switch that drew the pilgrim a
  second time at the device's own resolution, depth-tested against the
  low-resolution world and laid over the PSX frame by the grade quad. It
  had been off (`HERO_HI=false`) for a long time: the hero belongs in the
  same dithered, snapped frame as the world, which is the whole look. Off,
  it still made a render target (`crispRT`) and the grade shader sampled
  it on every pixel and multiplied the result by zero. Gone with it:
  `heroify`, `heroifyObject` (called once, from `rebuild`, where it did
  nothing), `heroRes`, `worldDepth`, `heroClip`, `lightSweep`, and the two
  `BP` exports nothing used. The finer picture a player may now choose is
  `VIEW.res` ("the picture"), which raises the whole frame together and
  keeps the snap and the dither on the console's grid. Held against the
  frames from before it with `tools/three-parity`.

- **WebGL1 out, and the shade paid in steps.** three.js stopped drawing
  with WebGL1 at r163, so `HAZE_SEP` (true wherever there was WebGL2 or a
  depth texture) was always true and its fallback, which drew the halos
  into the scene and graded them with it, could never run. It is gone:
  `hazeScene` is always its own pass, `uHazeOn` is gone from the grade,
  `hazeSep()` from the tile capture. What a WebGL1-only browser got after
  the upgrade was a black page; it now gets a sentence (checked by asking a
  scratch canvas for `webgl2` before the renderer is made, and stopping
  the script there).
  `bakeSky` was one synchronous lump in the cathedral hex's build (about
  770ms of it here, in software GL). It now queues a job; `skyTick`, at
  the top of `frame`, does one step a frame: gather (9 to 74ms here), one
  of sixteen directions (median 46, worst 210), write (9 to 17). Walking 30
  hexes of the path: five cathedrals shaded, one at boot and four in play,
  never more than one queued. The folds draw unshaded for those eighteen
  frames, and a path cathedral is built well ahead of the pilgrim.
  `skyDrain` after `buildWorld` keeps the boot cathedral shaded before its
  first frame, so every parity shot is unchanged. A job whose hex is torn
  down first is dropped (`skyAttached`).

- **`CLAUDE.md` cut to one line a rule** (35 KB to 22 KB), because it is
  read into every session. Every code name it held is still in it (checked
  name by name); the explanations are here. The whole of it as it stood
  before the cut follows, so nothing it said is lost.


- **The r187 heap, accounted for.** The upgrade left the heap 0.7 to 2.2 MB
  larger. Measured again on the seeded clock and dice, with forced GC and
  heap snapshots diffed by retainer, against r128 (5be81a4): the field
  +1.20 MB, the path +1.07, the Mire +0.67, the codex +0.63. (The earlier
  4.5 MB in the codex was the harness: `perf.js` sets `player.maxHp=1e6`,
  and the HUD builds a hundred thousand hearts.) Nothing leaks: the path's
  objects shrink between 20 and 60 seconds in both builds, and at 150
  seconds the two are 40 KB apart.
  What it was: the renderer clones a material's whole `ShaderLib` uniform
  table the first time it draws it, about 325 materials on the field, and
  r187's tables are larger: a Lambert's went from 48 entries and two
  Matrix3s to 71 and ten, for a uv transform on every map type and the env
  map's rotation (+527 KB). The game sets none of those maps. `legacy.js`
  section 8 takes them out of the five tables the game uses and makes the
  maps unsettable (a setter throws, so a later use fails loudly instead of
  reading a missing uniform). Saved: 0.69 MB on the field, 0.64 on the
  path, 0.23 in the Mire, 0.17 in the codex. All 39 parity shots 0 pixels,
  same programs and draws. What remains, about half a megabyte, is r187's
  own: compiled code for a different library, larger shader chunk strings,
  a `Source` a texture. It is fixed, not growing.

## The great review (December 2026)

Thirteen reviewers read and played the game at once, each with one part of
it. What they found and what was done, by what it taught:

- **The marrow loop that never ended.** `shedMarrow` sent the oldest mote
  home `while(MARROW.motes.length>MARROW.N)`, but going home does not
  shorten the list until the mote arrives, and with every mote already on
  its way it could find none: a rocket into a crowd froze the page. It is
  a bounded `for` now. A `while` on a list must shorten that list.
- **A `//` in the middle of a long line ate the rest of it.** The blade on
  stone lost its shake, hitstop and buzz that way when a note was added in
  the middle of the line (and an edit during this very review did the same
  to the shop's prompt). Notes inside a line are `/* */`.
- **`meleeHit` carried one body's sum to the next.** `dmg` and `kb` were
  changed inside the loop (the ultra's threefold on the small, a parry's
  half), so whoever stood second took the first one's figure. They are
  reset at the head of each body.
- **`rebuild()` freed him from anything.** Swapping a gun ended a grab, a
  knockdown, a roll, and hung him in the air past the rim for ever.
  `BODY_STATES` are what happens to the man, not to the weapon; `rebuild`
  and `setPov` leave them alone.
- **The pool of lights ranked by the middle of a lamp.** The nave's
  moonlight reaches 22 metres and the candles 13, so from the door the
  moonlight was the thirteenth nearest of thirteen and went out: the
  Warden's entrance was half as bright as it was made. `syncLightPool`
  ranks by the distance to a light's EDGE.
- **Sound asked for while the clock sleeps all plays when it wakes.** With
  the AudioContext suspended `currentTime` stands still, and a minute of
  footsteps lands on one instant. `noise`, `tone` and the voices return
  unless `ac.state==='running'`. The page's own hiding suspends it, and
  every way back resumes whatever is not running (iOS says `interrupted`).
- **Lanterns were black boxes.** The flame was a small box inside a closed
  iron one. The lamp is lit glass between two caps, and in the codex the
  posts by the stage are not raised (their light is: the pool never changes).
- **Snow that tiles.** `grime`'s noise does not meet itself at the edge; on
  ground laid in big tiles the seam was a grid of straight lines.
  `grimeT` blends it with its own copy a tile over. A blizzard's dome is
  the fog's own white sky, or it stood darker than the land.
- **The record forgot most runs.** Only an ending wrote it, so closing the
  page lost the walk; `runKeep` writes on pause-to-leave, hide and leave.
  The hex kept is `G.hexAt`, the farthest STOOD on.
- **The purse was counted after it was dropped.** `die` lays the marrow
  down, then the end screen read an empty purse: 0 on every path and Mire
  run. `marrowHeld()` counts what was laid down too.
- **A field that could not be finished.** One purse of 850 lost for good
  leaves margins of 5 to 160 marrow; two cannot reach a thousand.
  `fieldGoal()` lowers the asking to what can still be had, at each waking.
- **The tiger blade struck three times.** Its fronts overlap near the
  blade; three hits and 12 poise a cast against the Warden's 11 held him
  down till he died, for no hearts. One set of the struck, shared; and one
  front's worth went from 24/30 to 43/54, since at the old figure a cast
  then did less than plain cuts (Warden 20.7 s against 16.6; now 11.2).
- **`sw.js` kept a page for every address.** `?mode=`, `?go=1` and the rest
  each stored another megabyte. One page is kept, under one key.
- **A gun over the shoulder shot past the thing in front of it.** The ray
  began at the muzzle, a metre ahead of him, at head height and (long guns)
  a hand to the right: the Barrett hit a hollow dead ahead 0 times in 42.
  `gunShoulderAt` starts it on his centre line. (Only moving it back along
  the muzzle's own line was tried first and still missed.)
- **The deploy only parsed.** A page that threw at its first line would have
  gone live. `pages.yml` boots every mode of the stripped page first.
- **Draws, again** (`bakeHex`, the Mire's house, `CATH_KEEP`, `grain`, `SEAL`,
  the opaque sort by program). Path at noon 443 -> 271 draws, at night
  483 -> 255, the ravine 228 -> 165, the Mire 205 -> 107, a cathedral hex's
  build 112 -> 66 ms on the test box; forty frozen frames differ by at most
  153 faint pixels (`three-parity`). Three traps on the way:
  a hex is built in the origin's frame and moved AFTER it is folded, so a
  piece standing in `world` by itself came back out of the fold up to a
  thousand metres off, and was in no hex's list to be torn down (`unbake`
  adds the fold's own position and hands it to the hex); the Warden's seal
  first hid him from a camera INSIDE the nave too; and folding the crow,
  the Hanged and the gargoyle through `RIGFOLD` was left out, because its
  keys round to 2 cm and whichever rig folds first lends its skull to an
  ordinary hollow.
- **The Ossuary King let nobody go.** His bar and music had no leash; past
  40 m they end, within 20 they are back, and he is still coming. Arrows
  stand in the nearest bone of the Wyrm (`stickPart`), whose root never moves.
- **The Pages workflow is dispatched afresh, never re-run:** a re-run leaves
  two artifacts of one name and fails for that.
- **The checks never struck a blow.** `run.js` loads and walks; it could not
  have seen most of the above. `tools/check/play.js` plays: 14 weapons and 27
  charges land, every horror is maimed, halved and killed, twelve deaths, the
  controller's every button, junk in every saved key, five Mire rounds with
  their bosses, every weather and hour (and a second tour compiles nothing).
- **The bot's lesson:** too many browsers at once make a harness lie. Three
  at a time, and long timeouts.

## The Warden fights back (22 December 2026)

Measured with a bot that closes, fires and never dodges, six seeds a row
(median seconds to kill him / hearts it cost):

| | before | after |
|---|---|---|
| M4 | 2.1 / 0 | 11.1 / 11 |
| UMP | 4.7 / 0 | 10.9 / 11.5 |
| 1911 | 9.0 / 0 | 10.5 / 11 |
| Desert Eagle | 4.5 / 0 | 11.8 / 10.5 |
| SPAS-12 | 5.1 / 0 | 11.5 / 10.5 |
| Barrett | 3.3 / 0 | 12.2 / 11 |
| Kar98k | 7.5 / 0 | 12.0 / 13.5 |
| rocket (untouched) | 9.9 / 7 | 9.9 / 6.5 |
| sword, frosted | 9.7 / 0 | 11.5 / 5.5 |
| ultra's thrust | 2.6 / 3 | 7.1 / 5.5 |
| sword, plain (untouched) | 16.1 / 14.5 | 16.4 / 13 |

The same bot rolling three blows in four loses 0 to 2.5 hearts to a gun.

- **Lead is a budget, not a multiplier.** A flat resistance big enough to
  make the M4 fair would, by arithmetic, have the Kar98k take over half a minute. `LEAD.RATE` is what his bone gives
  way to in a second, so every gun comes out near the same time and differs in
  how it gets there. A shell's stagger is divided by its pellets: undivided,
  the SPAS still kept him from ever swinging.
- **He needed a way to arrive.** Without the stagger he was still harmless: his
  lunge carried 3.4 m and the man shooting stood at ten. Shot at, it is thrown
  at the speed that covers the distance.
- **Frost as a shorter hold did not work**: every blow renews it. It is a slow
  (.5 left him unable to reach a man backing away with an M4; .65 does).
- **The thrust** is `DUR=.5*swing()` with its lunge still three metres, and
  `bossK` .5. Cutting the blow itself (.65 for everyone) made a brute take
  three of them, so the cut is the boss's alone.

**Walls.** Before: 69 of 69 blows and bones tried through ruin walls and the
nave's side landed. After: 1 of 69, a bone over the top of a low wall. The
same blows from his own side of the wall still land. `stoneBars` ignores
height, as `bladeMeetsStone` does. A bone is asked at .2 below its middle
(it tumbles), and never of the soil: it flies level, and on a slope would have
buried itself short of anyone standing uphill. `play.js warden` holds all of it.

## The figures, cut again (22 December 2026)

Five outfits and four horrors, each rebuilt in its own function on the same
joints, so no pose, blow or hit sphere moved. `tools/models/turn.js` walks round
any of them. Draws before and after: Knight 56 to 16, Sheet Knight 51 to 21,
Thief 31 to 14, OG knight 28 to 18, Wizard 31 to 14, Brute 17 to 15, the Drowned
17 to 15, the Fallen One 54 to 16, the Unburied 37 to 17. Triangles went up:
about 3,000 a hero, 1,100 a host horror, 2,000 a mini-boss.

- **Thief and Wizard were black slabs** because a colour multiplied into the dark
  `cloth` and `rag` sheets has nowhere to go. The colour is in the vertices now,
  over a pale sheet or none.
- **A merged joint breaks what measured its parts.** `dressSnow` lays a patch on
  the top of a part's BOX, and the box of a whole joint is a tray in the air: each
  part sets its own `boundingBox` for the snow.
- **`lodImpostor`'s boxes have no colours**, and a `vertexColors` material draws
  them black: a horror painted that way brings its own `rig.imp`.
- **Cloth stood on end** after a dash, and hung there. `lift` is the share of its
  hanging depth a stitch always keeps, in the frame it is pinned in.
- **Arms burned white in first person at noon**, held flat to the sun: `dimArm`
  takes the steel of the arms down and leaves the leather.
- The cloth of the heaviest outfit (Wizard, 133 points) steps in .16 ms on the
  test machine; the old Knight's took .05.

## The shore (24 December 2026)

The test was played and called fun, so hexes 31 to 60 are a country now. What the test had as one hex is one system.

- **One function, no joins.** The ground asks the world's x and z (`shoreShape`), and a hex's own shapes die away six metres inside each end, so there is nothing to match where two meet. The first draft of the test
  banked the sea inside its hex; the whole look of the thing is that it is not banked.
- **It lies 3.6 m under the castle.** The road goes down to it over twenty-two metres and up off it over twenty, and the sea is cut off (`SEA_CUT`) across the land at both ends but goes round the sides of it.
- **The cathedrals did not need changing.** Lifted `EB.ISLE` (.95) over the sand they are islands, at the first try the best thing in it. The rock has to be back down to sand within 7.2 m of the plinth, where the
  hex ends: it was not, and there was a 25 cm step.
- **Salt pans are laid on the ground mesh's own rows and columns** (`PAN`, 2 m by 1.57). A dyke between two of them would be walked on and not drawn.
- **The groynes were a trap.** Chest-high planking in runs of fourteen metres: a hollow with no notion of going round, a man on the other side, and both beating on the wood. One bot stood there nine minutes and lost 422
  hearts to what else came. Ankle deep now, and only the stumps stop a body.
- **It was easier than the country before it.** The same purse over sixty metres in place of thirty. A bot (greatsword, no relics, dodges blades and not bones): 4.6 hearts a hex; inland, hexes 19 to 23, about 14, and it fell off
  twice in six. At 1.6 times the purse, 10.7. It stands at 1.4, 1.1 on the first.
- **Sprinting the causeway still works**: five hexes in 29 s, as on any road in the game. What stops a runner is the nave at the end of it, and he comes to it with no marrow.
- **`PATH.from`.** The castle could not be hex nought (hex nought is a cathedral, built before the path is). So a run that begins past it counts its own hexes from nought and says thirty more, with `castleK` 0. The guards,
  the purse, the altar's prices, the milepost, the helm and the record all ask the number a player sees.
- Bosses: the four sites and the ravines keep off the shore. The naves at 36, 42, 48, 54 and 60 are guarded as before.
- Cost at noon, seed 7: 225 to 468 draws and 51 to 312 thousand triangles, the highest looking at a cathedral.
- `?ebb=2` still answers, and lays the shore from hex 2.
- Not done: nothing new lives there yet, it is in no codex, and hex sixty is an ordinary cathedral.

## The Ebb, a test (24 December 2026)

Past the castle the path is the same country again: hexes 31 to 60 are 1 to 30 drawn afresh. The plan is a shore, and the risk written against it was that waiting for a tide is dull. One hex, to find out.

- **It was dull, and the numbers said so before anybody had to play it.** As first built, the bot that minded the bell took 119 s and lost 5.5 hearts; the one that took no notice, 54 s and half a
  heart. Obeying was standing on a stone for half a minute. And whoever simply ran was through in ten seconds and never saw the sea.
- **What turned it round:** the bell goes as you arrive; the rising water sends the whole hex to wherever you stand; the dead go on getting up only while you are IN it; and from dry ground into the water
  a blow does half again and staggers (`ebbAbove`). Eight seeds each, greatsword: minding it 7.6 hearts, 78 s, 530 marrow; not minding it 12.4 hearts, 87 s, 781. So it is a choice: safer, or richer.
  Fights of one hex are noisy (batches of five seeds have come out the other way round): do not tune by fewer than eight.
- The first careful bot stopped fighting at the BELL and was surrounded for it. No player would. It fights now till the water comes. An earlier one never dodged at all: a horror's blow is `windup`, not `attack`.
- **Running is still through in ten seconds.** One hex cannot cure that; a shore of several, with the water in, would.
- **The deep hands you back** along the ground's own slope (`ebbHold`), .055 m a step and seven steps a frame. The shelf had to be steep: a flat bed just short of his waist let him wade to the end of the world.
- **The sunset came up through the shallows**: from low down you look through the water and out past the end of the ground, at sky. A dark bed three metres under it (`ebbBed`), one draw.
- The sea takes the hour from `fogColor`, so nothing in `applyTime` knows about it. `Vector4` and `Euler` are not in the bundle; a plain `{x,y,z,w}` does for a `vec4` uniform.
- The ground shader has one more `if(uEbbOn>.5)`, off everywhere else. Parity: 38 frames of `shots.js` compared, all the same to the pixel.
- Cost at noon, seed 7: 264 to 405 draws and 65 to 147 thousand triangles across the hex, against 180 to 543 and 152 to 218 for the ordinary hex it stands in for.
- Not done: it is in no codex, nothing else in the region exists, and the marrow is hard to see on pale sand at noon.

## The Drover, and two of the four (24 December 2026)

Last of the four, and the one marked riskiest: a boss who wants you off a road is a boss who can end a run with one shove.

- **The fall is a price, not an end.** Two hearts at the lip, and back on the road, while there are more than two to pay with. The rule belongs to the drove alone (`lipCatch` asks `PATH.drove`):
  everywhere else an edge is what it was.
- **The cheapest death on the road was his own roll.** The first bots went over five and eight times, and most of it was dodging: the ground stopped being there before the roll did. Now only a THROW
  takes a man over (`floored` or `grabbed`), and not the last drifting half metre of one either (`vx` under 1.6). The careful bot has not gone over since; the masher does two to eight times.
- **Why the whirl slows.** At one speed of the head a longer radius turns slower. Hammer throwers enter the turns at no more than about 1.9 a second
  (Frontiers in Bioengineering and Biotechnology 2024, 12:1449465); he keeps the head at 13 m/s and lets the chain from 1.1 m to 2.6, so it goes 1.9 a second, then .8. The slowing is the tell.
- **The hook went through whoever stood close.** It was asked at the hook, which starts over his hat and comes down. It is asked along its line on the ground now, and takes a man at 2.6 m and at 9.
- He almost never threw it at a pressing player. Having thrown you off him he follows with it three times in five (`thrown`).
- **The rope held the man who had been hit.** The follower's leash pulled him back into line as he flew: a man with `kx` over 1.5 is off it until he lands. A light cut from the crown of the road does not
  reach the edge; from halfway out it does.
- The pull of the five on him was counted before the line that cleared his state, so he shrugged it off. It is asked first.
- Real swings at him on his back, from three sides at 1.2 to 2.3 m: greatsword 4 of 4, katana 5, ultra 2, M4 up to 13. (The film had shown none, and the film was wrong: its pilgrim stood too far off.)
- Greatsword, a bot: mashing 17 to 31 hearts in 65 to 82 s, careful 5 to 8 in 54 to 63. Katana careful 0 in 32; M4 35 s, none. Life 760 (began at 640), rounds at half.
- The parapet is one mesh (`parSet` folds a slot to nothing), twenty-seven stones at seed 7, and is what shows the edge in fog and at night.
- **The draw.** One of 9 and 15, one of 21 and 27 (`SITES` is two pairs now), so a run always has one early and one late; each stands one run in two. Seeds draw afresh: a seed that had the
  anchorhold may have the lych-yard now. `road` holds the pairs on every seed it walks and the odds over three thousand.
- The relic doubles the knock in `meleeHit` and `gunHit`, before a horror hears of it.
- Cost at noon, seed 7: 80 draws and 27,000 triangles from the gate, 103 and 36,000 in the player's own view with the hex before it in sight.

## Two of the three (24 December 2026)

With all three built a run had seven fights nobody could walk round between the ninth hex and the thirtieth (9, 12, 15, 18, 21, 24, 30), the same seven every time. `siteOut` leaves one of the three out by
`hash32` of the seed and of the lap (every thirty hexes), a stream of its own: no other draw moves, and where a site is left out its hex is rolled like any other (`specialAt` goes on, a ravine may run over it).
Seeds that lose one are therefore back, at that hex, to the road they had before it was built. The odds of missing the same one twice running are one in nine. `road` counts them on every seed it walks.

## The Anchoress (24 December 2026)

Third of the four. The risk written against her was that crawling is the hardest gait to make convincing, and that what is armour and what is not must be plain at 216 lines.

- **How people crawl.** Cole et al. 2019 (PMC6345180) filmed adults on hands and feet: 56 in a hundred strides moved both limbs of one side together, and 37 the diagonal pair. Of people who had crawled
  all their lives, 84 in a hundred were diagonal. The first looks like somebody trying it. She has done nothing else, so she trots. Their pace was .4 body lengths a second; she is 3.3 m from hand to foot
  and hunts at 1.7 m/s, a little over it. The elbows stand up past her head because the arm is far too long for the height.
- **Pale limbs, dark stone, nothing between.** It reads in fog: at night all there is of her is a lit window coming nearer.
- Her stones were a chessboard at first: a block is cut in quarters a face, and the colours went by quarter. One colour a block, and a shade by its slot.
- **Four ways to fight her, and they cost differently** (greatsword, a bot): in front of her 4 to 8 hearts, round the side 1.5 to 5, far off while she throws herself away 1 (and twice as long), mashing 17.
  To open a side costs what the front's three fifths costs: 4 stones of 40 and then flesh, against 340 at three fifths.
- She raked and raked at whoever stood before her: `back` takes her off you and throws.
- Her roof, fallen, was as big as a shed and hid the second half. It goes to pieces where it lands.
- `THREE.Euler` is not in the bundle: an `Object3D`'s rotation does the same work.
- **The bar went out level**, at the height of the window, over his head, and hurt him. The test had it right (he stood in the line and was hit); the film showed it. It stabs down now.
- Her doorways were 2.5 m in the clear; `road` found them. 3.4 m now.
- Three checks were wrong and not the game: `greed`'s masher swung himself off the rim of the field one run in three and died of it (he is held to his ground); `pilgrim` walks to the twelfth hex and now
  passes a guard on the way; `leak` took the obstacles at hex 40 and hex 80 for the same thing, and what a hex holds is what it IS (12 to 63). It asks now whether any stands on a hex that is gone.
- The relic (`squint`) moves the lit eye only. `armoured()` still counts from `EYE_CUE`: seen sooner, not hardened sooner.
- Cost at noon, seed 7, from the door: 68 draws, 52,000 triangles.
- An existing seed's ninth hex is a different place now.

## The Ploughman (24 December 2026)

Second of the four that were drawn up. He is a man seen close, hauling a weight, which is where this game's animation has been least sure, so his walk was looked up first.

- **How men really drag.** Keogh et al. 2010, heavy sled pulls (over body mass), as tabled in Hindle et al. 2019 (PMC6901656): stronger pullers, first strides: trunk 29 to 31 degrees off
  the HORIZONTAL, stride .85 m, 1.5 strides a second, foot down .42 s and up .28, knee 125 at the strike and 148 at toe-off. Osterwald et al. 2021 (PMC8538495) agree in kind: more load,
  more lean, more bend. He is 1.9 of a man, so lengths go by 1.9 and times by its root: steps of .8 m at 1.9 m/s, trunk pitched 1.0 rad, the foot set down a quarter of the way and left three quarters behind.
- **The plough is a tractrix**: the nose is pulled to the chain's length, the share follows the nose. Two lines, and it jackknifes, overruns and swings out by itself. It cannot be backed, so he never turns
  in place: he walks round, which is why he looks like an ox.
- **The share could not hit anyone.** It ran in the man's own track, and whoever had left his track had left the plough's. A test that stepped one pace aside found it. Now `slew` runs it out
  to the side you went: a pace is not enough, three and a half metres is.
- **And then it slewed round the stones**, after whoever had stepped aside, which is what everybody using a stone does. The tests stood still behind theirs; the film did not, and showed it. A stone in his line
  wins (`stoneIn`).
- **Stones by the far wall never caught it**: he pulls up at the headland with the share still eight metres back. They were moved in, and the share still catches while he is stopping.
- **He slammed the yoke thirteen times running** at whoever stood in front of him, and never ran. `away`: after a close exchange he leaves you and goes to the end of the row.
- The first pose of his introduction was his back: he is turned to you on the cut (`wake`).
- The furrows began as smooth ridges and looked like logs laid in the grass. Thirty-two points a strip, each a different height, black in the cut.
- Life 840 (was 760), rounds at half (`leadK` .5): the M4 took 29 s and takes 43. A masher with the greatsword loses 10 to 13 hearts; the bot that steps aside 2 to 4.5 in 70 to 90 s; the one that leads him onto stones 0 to 4.5.
- The relic (`share`) arms while a charge is held past full and fires on that blow's own `hitDone` (`relicTick`), through the `groundWave` the overhead already had. No charge was touched.
- Cost at noon, seed 7, from the gate: 83 draws and 43,000 triangles with him in view.
- An existing seed's twenty-first hex is a different place now.

## The guns pay (24 December 2026)

Measured first, twenty seconds of trigger into a hollow that cannot die: M4 99 a second, Barrett 88, UMP 83, against the katana's 47 to 59 and the greatsword's
22 to 30, and all of it from out of reach. Ammunition was no cost: a kill gives back about what it took.

- **The first price did nothing** (3 a round, breath back after .4 s). Breath fills in a second and a half, and horrors arrive one at a time with longer gaps than that.
  Tuning by crowd fights was hopeless too: most of the time in them is horrors walking. The dummy settled it.
- **The slow guns paid nothing at any price**: the Barrett had the whole of it back between two rounds. `shotWait` is always longer than the gun's own cycle, so a held
  trigger gets none back.
- **Holding the trigger beat pacing it** while a winded round did three fifths, because a gun loses no footing by it. A winded round grazes (`GRAZE` .45): paced, the M4
  does 60 and held 56.
- Five horrors at once, trigger held: the M4 lost no hearts, now 1.5. The Long Burial: 48 s with it, was 34.
- The SPAS and the Kar98k were never the trouble and barely moved. (The Kar98k is the one gun still better held: 39 to 30.)
- `gunHit` reads `player.slack`, set by the round itself; the cone and the heaving sights ask `winded()`.

## The audit of 27 December, and what it found (28 December 2026)

Four readers and a set of bots went over the whole game; thirty-four faults
were mended together. `play.js mended`, `mended2` and `phone` hold the tests
(the first two were run against the old build too, and fail there), so read
those for the exact case. The ones with a lesson in them:

- **A burn passes no `takeHit`.** It takes `e.hp` down by itself. The
  Ploughman's half was tested as "was above, is below" inside `takeHit`, so
  a burn that carried him over the line left him under it for good, and
  every blow after put him back to half: he could not be killed. The gate is
  now a method (`gate()`), asked by both, and it looks at where the life IS,
  not at what crossed.
- **The mark came before the bosses did.** `reaperFinish` spared `e.boss`,
  which is the Warden alone; the four with a place of their own went from
  full life in one cut, their second halves never seen. `markBlunt`.
- **The chain between the Drover and his line is a body** (so a blade can
  find it) and had no `die`, so fire on it threw every frame.
- **`e.hp-=` anywhere skips the relics.** The backstab did it. `heroDmg`.
- **`pagehide` saves.** Loading a save reloads the page, and leaving wrote
  the run that was on over the save just loaded. `saveLoading`.
- **A record was "better" by marrow alone at the same hex**, so a man who won
  at the thirtieth and walked off with more marrow lost the win.
- **The iaido draw went through a shut portcullis**: one step a frame, up to
  a metre long. It goes in pieces of .3 with a `pushOut` each, as the thrust
  did already, and ends where it is stopped.
- **The stairs' parapets were stone**, and stone stops a blow and a throw
  (`stoneBars`, `bladeMeetsStone`): fifty metres of it, and a thing on the
  hill beside you could neither reach nor be reached. They are waist high
  now to a blow, and open at every ninth stone.
- **The snow on the sand** was the ground's own cover (`uGB`), which is only
  the TURN of the weather: at its end the grass sheet has the snow in it and
  the uniform goes back to nought, and the beach went bare in a frame. It
  has its own (`uEbbSnow`).
- **The coffin had places it never touched**, and only the last was found by
  re-running the audit's own script: exactly level with the grave on its far
  side, `Math.sign(0)` gave it no end to go round by and it stood there. A
  man across the grave was charged at for ever, always into the hole
  (`shyRam`), and one against the wall stood past where a charge stops. (The
  audit's "corners" were outside the oval wall: nobody can stand there.)
- **Three helms.** One key was read by the path, the shore and the ravines.

**What the weapons do**, measured on a body that cannot die, twenty-four
seconds each, the charge let go the moment it is full (harm a second):

| | tap | charges |
|---|---|---|
| greatsword | 32 | double slash 31, spin 36, wave 37, thrust 52, quake 22, Thor 24 |
| slab | 59 | thrust 121, quake 36 |
| katana | 47 | thrust 38, draw 33, storm 55 |
| bat | 32 | |

The katana had done 63: its cut went from 30 to 22. That costs no more cuts
on the host (it still cleaves a hollow at the second and a brute at the
third, because it cleaves at HALF a life); only a boss is longer about it.
The first measure of the charges had been wrong by holding each a second and
a half; held `.6` and let go they are mostly worth it.

**A weak signal** was tried with a server that answers after twenty seconds:
the kept page came up at five. `respondWith` races the network with the
clock, and the answer that comes late is still kept.

## The Long Burial (24 December 2026)

The first boss designed for this game and nothing else. Four were drawn up (the Ploughman, the Anchoress and the Drover wait); this one first because it has no
weapon in a hand, and because "a load you choose how to drop" is not a thing any boss here asked before.

- **One rigid thing.** The blow is the coffin on a curve written in `update`, so damage and contact cannot part. Everything else is told by it: `place` puts each
  man under his corner, and his hip is whatever height the pole leaves him.
- **The legs plant.** A foot is a place in the world. The load's beat (`beat`, `beatN`) says whose turn it is; the foot flies to half a stride ahead of the hip and
  stays. Two bones solve the knee. It is the first gait here that cannot slide, and it needed no keys at all.
- **The first version was far too soft**: the bot that only mashes won in 39 seconds for 2.5 hearts, because each fall of the coffin gave three free seconds at half again,
  and the two left died in them (phase two was never seen). Now: 180 life a man (was 140), the arm 190; a struck man brings the next blow sooner; whoever
  stands over what he dropped cannot be finished until he has lifted it. The masher loses 12.5 hearts (58 s), a bot that rolls as the thing arrives 1 to 2.5 (66 to 84 s).
- **The turn came round by the wrong side** until a test stood a man in its way: with the pivot behind, the loose end is ahead and the sign flips.
- **They walked into the open grave** in their own introduction. On foot they go round it now; only the ram goes in, which makes the grave a trap you set.
- It answered with the same swing sixteen times running: `last` makes a repeat three times less likely.
- The lens is often inside the coffin when you are under it: the stone is not drawn while the eye is in its box.
- The grave is a black plane and a rule (`lychTick`), not a hole: nothing in `heightAt` changed. A roll carries over it.
- `cxKeyOf('bearer')` is null: a man is not a horror of his own, only the Burial is felled.
- Cost at noon in the yard, seed 7: 78 draws with one man in view, about 130 with the whole of it and both gates.
- Its introduction showed an old fault: a hard vertical line in the sky beside the sun. The cloud lobes that ran over the edge of the sky's canvas were cut off
  there, and the canvas goes right round the dome. They are drawn on both sides now (no draw of `rnd` moved).
- An existing seed's fifteenth hex is a different place now, and a ravine that ran over it stops short.

## Greed (24 December 2026)

The owner wants it brutal. The first idea was stamina; a simulation of the swing, parry, poise and roll code said something else first.

- **Stamina alone did nothing to a masher** (simulated: hex 12 before, hex 12 after). He was living on an accident: any cut landing after 40% of a
  horror's raise parried it, a greatsword's chained cuts land every .50 s, and a brute's window was .53 s wide. He could not miss it. Making the parry
  deliberate took him to hex 5 by itself.
- **The same bot in the real game, 16 fights each, live build against this one** (hearts lost a fight, median seconds):

  | | live | now |
  |---|---|---|
  | masher, one hollow | 0.0, 3.2 s | 0.6, 5.4 s |
  | masher, one brute | 0.6, 3.9 s | 1.9, 5.9 s |
  | masher, three hollows | 0.7, 9.8 s | 1.5, 10.4 s |
  | two cuts then waits, one hollow | 0.0, 4.0 s | 0.0, 4.8 s |
  | two cuts then waits, one brute | 0.0, 3.8 s | 0.0, 8.3 s |
  | two cuts then waits, three hollows | 1.5, 13.3 s | 0.4, 13.4 s |

  The careful player is not punished; his brute takes twice as long. If that drags under a real thumb, raise `BR.BACK` before cutting costs.
- **This is the MILDER of two packages.** Left out, by the owner's choice: horrors that answer a third cut at once, a smaller life orb, poise that
  drains, weapon kills lost on a path death. The guns pay nothing yet and are still the easy way through the host.
- **The double slash never broke a guard.** Its first cut had poise two, was thrown back off the planks, and the recoil ate the second. It has three now,
  as has the whirlwind's first turn.
- The flare went from .25 to .33 s because the old one asked for a roll within .31 s, near a thumb's limit. The short rolls (the path's, the thief's)
  ended before the blow at that length: `IF1` grew with it.
- "Patience pays" is not for rounds: a held trigger would have staggered the Warden for free.

## The hands on the sword (24 December 2026)

The owner: "the animations are getting better, but there's something off", and then, of the fencing books, "depictions are second source data;
look up real data of professionals". Both were right.

**What was off, measured.** The greatsword was held backwards: the right hand on the pommel, the left reaching up past it to the cross, 45 cm
apart, and at rest the blade lay folded along the forearm at 169 degrees. The katana had its hands the right way round, but the left palm hung 11 cm
off the handle, and up to 17 in a cut; the ultra's was off by up to 28. The host's swords ran out of the forearm like a spike and struck with the flat.

**Measured people (the first authority).**
- Murase et al. 2025, Archives of Budo 21, 285-296: ten eighth-dan kendo masters, a men strike, 250 Hz, 41 markers. The curves in the PDF are
  vectors of 101 points, so the angles were read out exactly, not off a picture (`MEN`). The strike takes .76 s; the sword begins to rise halfway,
  is highest at 85% and lands at 100%: a tenth of a second down. The shoulders are still RISING at the hit; the elbows and wrists open.
- Nakata et al. 2014 (eight skilled batters): hips fastest 90 ms before contact, chest 71 ms, bat at it; the chest turns 126 degrees into the
  ball and 55 to 85 more after it. Lim et al. 2015 (ISBS 6368): 389, 601 and 1953 degrees a second. Hirano (ISBS 1535): the front foot
  lands 190 to 200 ms before contact.
**Drawings (the second).** Meyer 1570 (Met 27568), only for where the hands sit on a longsword, which no motion study here covers.
**Not found:** motion data for European two-handed swords, or for a slab like the ultra. Their overhead is the kendo sequence slowed down, which is a
judgement. The video sites, and the CMU motion library, could not be reached from the build machine.

**What was learned the hard way.**
- The first flat cuts cocked the wrist upwards, like the overhead, and swung an upright blade round like an umbrella. A flat cut cocks sideways, which
  the old Euler order could not say with a rolled blade: hence `XZY`.
- `seg4` finishes at the hit. A batter does not: `swing` peaks there and spends the other half of its turn after.
- Leads of the full measured gaps put the hips and chest too far ahead, because the springs already make the outer joints late.
- An arm that cannot reach moves its shoulder up to 20 cm (`GIRDLE`), as a shoulder does; the hand no longer stops short in the air.
- The Warden's heave took his sword across his own legs and through the floor: the sign was wrong. It goes round his sword side.
- The floor guard jumped a metre and a half in a frame on first contact: it starts from where the blade is now.

## The weight of a blow (23 December 2026)

Read off `tools/check/tip.js`, which follows the weapon's point a frame at a time.

- **What made the horrors rigid was one frame.** The strike cut to standing in a single
  frame: the point "moved" at 114 m/s for a hollow and 359 for the Warden. They had no
  springs and no recovery. Now 4 and 24.
- **The Warden's sword hit the floor .22 s before it hurt you**; the pilgrim's overhead hurt
  them with its point still 3.8 m up (now 2.2; the slab's 3.9 is 1.0). The damage frames never
  moved, only the poses: no balance changed there.
- The blow is timed BACK from the damage, less the springs' lag. With the lag guessed at .06
  the peak came .03 early; .04/.055/.062 for small, big and boss.
- **A blade longer than a hand is high** goes through the floor whenever it hangs, and passes
  under it on the way back. Three cures together: it trails (`trailWeapon`), it is heaved round
  the side (the hump on `weapon.z`), and what is left is held up by `bladeFloor`, which must
  remember its side and be rate-limited or it flips from front to back in a frame (412 m/s).
- **The hitstop read `dmg` after the loop had given it back** to every body it passed: the last
  horror in the list decided. Katana .16, slab .12. By weapon now: .10, .12, .22.
- The walk ran on a clock: the Warden's standing foot slid 166% of the way he went, in .41 m
  steps. 38%, in 1.63 m.
- Thirty horrors: .73 ms a frame before, about .97 after (desktop, scripts alone).
- `weapon()` says 'sword' for the slab too: ask `ultra()`.
- Not cured: the Warden's point still passes under the floor for a moment as he cocks the lunge (-1.7) and the sweep (-.9),
  and the lunge's point is past its peak speed when it lands: the whole body is what carries that one.

## The cathedral's stone, and the pilgrimage (23 December 2026)

- **Planks.** `BoxGeometry` lays the sheet once on each face: the aisle walls had blocks 11 m
  long, an arch's stone forty bricks. `ashlar` writes uvs by the metre just before the fold.
  It first ran over the carved pieces too (they are cathM as well) and threw every pillar
  into one mortar joint: a black band at 4.2 m and black door shafts. Hence `userData.ash`.
- **The gable had always hidden the tympanum**, the old one too. It is open under the arch now.
- Sources: Met 471339, 470282 (capitals), 470313 (doorway), 470899 (altar), 463192 (screen),
  471230 (candle stand). 93 kB of text; a view of the nave 99k -> 126k triangles, the same draws.
- **The leak check failed and was right.** Tagging every geometry on the card at hex 80 found
  374 idle: a `CircleGeometry` a body (the ground shade), a moonbeam a cathedral, a bat's
  wings. None was new; the walk from hex 40 to 80 had been near its ceiling. All in `geoCache`.
- **Why the pilgrimage.** Marrow bought nothing outside the Mire, hex 20 played as hex 1, the
  fork was the one choice, and nothing outlived a run. The 6,000 goal had to go: spending
  would have pushed the end further off.
- The arena clamp lets go past `HL+8`: a harness walking three metres a frame is not held.

## The dead, from Blender (23 December 2026)

Fourth on the list in `docs/blender/WORLD_AUDIT.md`. The old skeleton was a ball, a
barrel with ribs painted on it and pipes. `tools/blender/bones.py` draws a real one
after `Two Flayed Men and Their Skeletons` (Met 358117) and Duerer's skull (336220).

- **The first was 2,500 triangles**, which a crowd cannot be. A host's bone has a side
  fewer and a rib is a wedge (`HI` false); the Warden keeps the finer set. Host 1,600
  to 2,100 (were 830), Warden 3,900. The far body is 100. Draws: a hollow 15 meshes
  (were 17), the Rider on foot 16 (were 22).
- **The skull is carved, then painted**: solids welded, sockets pushed in on the dense
  mesh, cut to 170 triangles, and any face whose middle lies in a hollow is ink. Ink is
  what reads at ten metres, not depth.
- **Colour by `k%3` on a lathe is a checkerboard.** Cloth takes its colour by the column.
- Bone at #a39678 burned to cream at noon; it is #857960 now.
- The Warden's old blade was Phong and went white; the new one wears the bone's own
  painted material, iron and rust in the corners.
- 111 kB of text. `sed`'s copies with one `make` forced are how each was judged.

## The Rider's horse, from Stubbs (24 December 2026)

The rider had been rebuilt and still sat on boxes and cylinders under a salmon blanket.
`tools/blender/horse.py`; `GAIT`, `gaitAt`, `RiderHorror.gait` in the game.

- **Sources, all the Met's open pictures.** The bones: the first skeleton table of Stubbs's
  `Anatomy of the Horse` (359031, image DP353983; its other two images are the flesh). Hide,
  mane and cloth on a dead horse: Stefano della Bella, `Death on the Battlefield` (363470).
  Gallop: Muybridge 266441. Trot: 266439, which also keeps a leaping horse (hind feet planted,
  forelegs folded) that the rear is after. **266429 to 266438 are people, an elephant and a
  dog**, not horses. The museum has no plate of a walk: ours is the trot's leg on a walk's beat.
- **Joints were read off the table in pixels** (1300 to the ground, 990 to the withers: `S`).
  A leg has two joints here and a horse's has five, so the humerus and radius are one piece to
  the wrist, the femur and tibia one piece to the hock. What that costs is a stifle that
  cannot fold; the hock and a slide of the hip make it up.
- **The old neck joint stood .33 m too far out**, and with real bones on it the horse was a
  dragon. The neck is at the first rib now. The hit spheres were NOT moved: they ride
  empties (`rig.hitP`, `hitB`, `hitN`, `hitH`) that move as the first horse did, and the head's
  lands on the middle of the new face. (The rider's own two follow him, as they did: the new
  pitch of the gallop moves them less than .1 m.)
- **The gait was one bound for every speed**: the hind pair half a stride from the fore pair,
  .12 apart, at a trot as at a gallop. A row of `GAIT` is one leg from the frame its hoof
  lands, two angles measured on each of twelve frames (both legs of a pair measured, then
  averaged: mostly within ten degrees, as much as forty just as a hind hoof swings through). Landings, as shares of the stride: hind .90,
  hind .06, fore .23, fore .40.
- **A hoof that is down should not slide**: the swing is scaled by ground speed over
  `duty`, `hz` and `reach`. The beats are those the hoof sounds already had (.30 s a beat at a
  walk and trot, .11 at a gallop), so no sound moved. Lowest corner of a hoof that is down:
  within 6 cm of the soil at every gait; the old one stood 8 cm under it.
- A shoulder hangs in muscle, so `L.dy` lets the joint slide up to 13 cm to meet the ground.
- A skid solved like the hind leg buckled the forelegs at the wrist. A horse pulling up props
  itself on straight ones: both angles the same.
- **The tail curled up over the croup like a dog's** (positive x lifts what points at -z).
- **The first horse was 3,200 triangles**; it is 1,900 (was 1,250) in 20 meshes (were 33). What
  went was never seen: edges of flat bones (`leaf`), a fifth side on each leg bone, the ribs
  behind the shoulder.
- `drape` coloured by `k%2` over three breadths is the checkerboard again: `(k%n)%2`.
- Its colours are its own list, hung on the end of `BONE_BLOCK.pal` (`p` in a part), so a new
  colour for the host moves none of them.
- To look: `node tools/models/turn.js index.html OUT rider`.

## What lies about, and what is in the house (24 December 2026)

Sixth and seventh of `docs/blender/WORLD_AUDIT.md`, the last of it. `tools/blender/props.py`:
18 pieces, 4,100 triangles, 59 kB of text, laid by hand with `cathedral.py`'s `K` and packed
by its `pack` (which can now be told the piece stands on soil). Sources: Met 10383, 283626,
265967 (rock), 471133 (arch), 252453 (column), 246994 (statue), 471240 and 467989 (pews),
358117 (bones), 208966 (table), 471241 (fireplace), 3364 (hinge).

- **No seed moves, and it was proved, not argued**: seeds 1 to 5, 7, 11, 23 and 31, on the field,
  over ten hexes and more of the path and (1 and 2) in the Mire, old page against new: every obstacle, breakable, lantern
  post, tile and queued horror the same to the millimetre. Two things make it so. The old boxes'
  draws are still drawn (and what they said still used: how many bones, how they lie). And the
  new stones are set down LAST and flagged `dress`, which `clearSpot` passes over: a boulder it
  could see would refuse a place to a horror sown after it, and every draw after that would shift.
  The price: a horror can be sown inside a stone. `pushOut` puts it beside it (one in seed 4, one
  in seed 7, .4 and .8 m).
- **On the path `posHash` of a place in the hex is the same in every hex** (a hex is built in the
  origin's frame): `dress` hashes the hex's number and the seed.
- **A boulder in `M.wall` is a ball of bricks**, and always had been; so were the standing stones.
  The grave's sheet is the only plain stone, with an epitaph across its middle: `blankV` holds
  every triangle inside the blank third that runs over the sheet's edge. Folding the uv back and
  forth instead (the first try) streaked: a face longer than the fold is stretched between two
  points of it.
- **The arch's middle was clear of the road and its foot was not** (seed 2, hex 2: `road` caught
  it). `flat` asks the road all round.
- **Draws were paid for.** New stone in cells that had none was +7 on the field. The field's loose
  stone and bone are one fold each now (`userData.wide`), the fallen bell's twelve draws are five,
  and a path's graves fold with their hex and are unbaked as they break. Before to after: field at
  noon 276 to 262 draws, 145k to 154k triangles; the nave 189 to 186, 122k to 131k; a hex of graves
  60 to 37; nine hexes of seed 3's path 556 to 484; the Mire's house from within 50 to 47, 38k to
  41k. One path view went 168 to 169.
- `mathutils.noise` is another noise every time it is run, so `world.py` never makes the same tree
  twice: run it and every tree in the game changes a little. `props.py` rolls its own.
- A concave outline must be cut (`tessellate_polygon`), not fanned: the arch's end and the pew's
  looked hollow. `props.py` prints `twisted`, the edges two faces walk the same way; keep it 0.
- Bone burned to cream at noon and a skull had no eyes: `M.bone` has a colour. In the Mire oiled
  wood was a hole in the dark: the table and doors wear `plainM`, brighter than white.

## The world's pieces, from Blender (23 December 2026)

First of the list in `docs/blender/WORLD_AUDIT.md`: trees, lanterns, graves.
Wood is a skeleton with thicknesses under Blender's Skin modifier; stone is
closed solids welded by a voxel remesh, roughened twice and cut down (Decimate),
whose uneven triangles are the weathering; iron is lathes and tubes. The shade is
96 rays a vertex, with the ground under it.

- **Text**: 17 pieces, 47 kB. 16 bit positions: at 8 bits a six metre tree moves in
  2.5 cm steps and a twig is thinner than that.
- **Folds refuse `vertexColors`**, so the shade is an attribute of its own, `aSh`,
  carried as one byte (`shFold`), like the moss.
- **Two patched materials can have the same `onBeforeCompile` text and not be the
  same shader** (`mossy` over `psx`, `mossy` over `shaded`): three's program cache
  goes by that text. `shaded` gives its own `customProgramCacheKey`.
- **Each lantern had an iron of its own**, so a post was a draw. One iron, and they
  fold by the cell. Seed 7, draws and thousands of triangles, before to after:
  the graves 27 to 20 and 51 to 56; the tree line 84 to 78 and 75 to 93; the road by
  the lanterns 107 to 87 and 70 to 90; the ravine 29 and 29, 45 to 52; summer on the
  field 93 to 87 and 79 to 105.
- The crowns were too dark with the full shade (.68): theirs stops at .30.
- A ringed cross needs arms longer than its ring, or it is a club.

## The two knights, from the source (22 December 2026)

The Knight and the Sheet Knight went live and were called terrible, rightly, and
the instruction was to stop correcting what was on the screen and work backwards
from a real thing. So: the Metropolitan Museum's open pictures (public domain),
a composed armour of the later fifteenth century (object 24814, front and three
quarter), a bascinet (21988), a brigandine (23080), a mail shirt (26849).

- **The silhouette was read off the photograph by program**: half widths at forty
  heights, as shares of the figure. Helm .145 of him, waist at .61, knee .29,
  thigh .083 across, ankle .04. Our joints already stood there (knee .273,
  shoulder .776). Only the flesh was wrong: a head .22 of him, padded legs.
- **Plates are calm.** The old ones carried a stripe every ten centimetres; the
  real ones have one face, a rolled edge and a dark line under it (`hsPlate`).
- **Steel is what it is standing in.** Lambert over grey is card. `hsRoom` is a
  64px painted room looked up by the way a corner faces, times the light. At
  3.1 it burned white at noon; 2.25 holds from noon to dusk.
- A raised arm carries its shoulder plate away: `hsRoot` is mail on the trunk.
- The Sheet Knight's face is a hole, so the shell needs a dark lining right up
  under the brow or the sky shows through it.
- Triangles 6,800 and 6,000 (were 3,200); draws 16 each. `loft` bands marked
  `skip` are a hard change of colour with no face spent on it.
- The straw pelt and the bordered tabard are gone. The green stayed, as cloth.
- **Then the owner asked for the mood of a game's hero they love**, and the
  Knight was dressed again over the same steel. What was taken is contrast, not
  particulars: pale fur on dark steel, slim dark legs in tall boots, a long blue
  coat open in front. No crest, no cross-shaped slit, no engraving, no beast. Fur
  is `hsFur`: locks of three faces over a hide, dark at the root. The first locks
  were wound inside out (only the far side showed), then too broad: they read as
  leaves until they were 3.5 cm wide and 12 long, 28 to a row.
- The Knight is 7,700 triangles, 16 meshes.

## The worn world (22 December 2026)

Worn edges, blended moss and clustered plants, tried together because the
pictures all said the same thing: dead straight walls standing on bare soil.

- **The first broken crown was a battlement.** Every column took its own drop,
  so a ruin read as a castle's parapet. A wall falls from an END: the drop is now
  a slope of whole courses from one end, with a rare single bite in what stands.
  Columns are drawn together at a step so the break is upright, and the uv is
  moved with the vertex so bricks do not stretch.
- **The first moss and grass were lime.** `ColorManagement` is off, so a colour
  written in a shader or a vertex is a LINEAR number and the picture encodes it
  after: .13 green comes out near .4. Both were halved.
- **Frost on a blade ate the blade.** White tips on white snow left floating dark
  shards. In snow they stay straw and sink a hand's width.
- **Cost, seed 7** (draws / triangles, before to after): the ruins 97 to 110 and
  61.6k to 75.8k; the cathedral's foot 203 to 215 and 66.8k to 78.3k; the path
  236 to 239 and 22.9k to 46.8k; the ravine 110 to 113 and 23.6k to 44.6k.
  Sowing a hex takes about 10 ms on the test machine, so it has a frame of its own.
- A tile's cell was first cut by `floor(x/200)`, which splits at x 0: two draws a
  hex for nothing. A hex is one cell now.
- The Mire has the chips and the moss, and no plants.

## The long rules (CLAUDE.md as it stood on 2026-11-16)

    # BONEPATH — working notes for Claude

    ## What this project is

    A haunted PSX-style souls-like that runs on a phone. The **entire game is
    `index.html`** — one self-contained file, no build step, no install, no
    server. Open it in a browser and it runs.

    This file is the RULES and the TRAPS, kept short because it is loaded into
    every session. **The reasons, the measurements and the dead ends are in
    `docs/NOTES.md`** — search it by the code's own names before changing a
    system, and put the story of any new rule there.

    ## Read this before you touch anything

    **One line of `index.html` is the inlined three.js r187 bundle — a single
    minified 591 KB line** (149 KB gzipped; r128's was 603 and 149). **It is
    BUILT, never edited:** `tools/build/three/build.js` bundles three's WebGL
    renderer (not webgpu/tsl) into one classic script that defines
    `window.THREE`, carrying only the `THREE.Name`s the game uses, and stamps
    it in. A new name is a rebuild (`cd tools/build/three && npm ci && node
    build.js`); `parse` fails until then. See *three.js* under the rules.
    It will swamp every grep. Its line number moves with
    every edit above it, so find it, then filter it out:

    ```sh
    BUNDLE=$(awk 'length($0)>5000 {print NR}' index.html)
    grep -n "PATTERN" index.html | grep -v "^$BUNDLE:"
    ```

    Everything after that line is the game (~20,700 lines). **Its first comment
    is a CONTENTS list** of the major sections with the names to search for.
    Keep it current when you add a section.

    A syntax error anywhere takes the whole game down. Run the checks (see
    *Testing*) before every push.

    ## Branch layout

    **`main` is the default branch and the only live one. Work there.**

    It was once called `claude/dark-souls-mobile-poc-xnquc4`. If you are a
    session told to work on that name, or any other branch: **that instruction
    is stale — work on `main`**, and say so, rather than pushing the old branch
    back into existence (it happened once, and stranded `main` behind it).

    **The version** is `BP_MAJOR` (by hand) and `BP_BUILD`/`BP_BUILT`, which
    `pages.yml` stamps at deploy from main's commit count by `sed` on the line
    `const BP_BUILD='dev',BP_BUILT='';` exactly: never reformat it, or the
    deploy fails. The title's update check reads that line from the live page.

    **The served page is the source with its comments and whitespace stripped**
    (`tools/build/minify.js`, run by `pages.yml` after the stamp, on the
    runner's checkout only). The file in the repository is never minified and
    still runs from disk with no build. Names are not changed. It fails the
    deploy if the `BP_BUILD` or `BP_MAJOR` line does not survive.

    `.github/workflows/pages.yml` deploys from `main` alone. **Do not add a
    second branch to it.** A push anywhere else stops the site updating, which
    is the signal you want.

    The repo once held an unrelated Godot project; it was removed. If you find
    `project.godot` or `.tscn` files, you are on the wrong branch. Recovery SHAs
    are in `docs/NOTES.md`.

    ## The aesthetic is the point

    This is a **deliberate PlayStation 1 tribute**, not a game that happens to
    look dated. Preserve it:

    - Low internal render resolution, upscaled nearest-neighbor. Never "fix"
      the blurriness or raise the DEFAULT resolution: 216 lines is the game.
      The player may choose a finer raster (`VIEW.res`, "the picture"); the
      vertex snap and every dither stay on the 216-line grid (`resK`), so a
      new screen-space pattern divides `gl_FragCoord` by `uResK`.
    - Clip-space vertex snapping (the PSX wobble). Keep it.
    - Dithering, film grain, vignette, coarse colour grading.
    - Flat-shaded low-poly hulls. No smooth normals, no PBR, no soft shadows.
    - Everything procedural, generated at boot: textures are 256px canvases,
      audio is synthesized WebAudio, geometry is built in code. **No external
      asset files.** The single-file property is non-negotiable.
      The exceptions are the home-screen icon (`icons/`), because a launcher
      reads it before the page runs, and the offline keeper `sw.js` with the
      manifest. `tools/make_icons.py` paints the icon; re-run the script, never
      edit a PNG. Nothing the GAME draws may come from disk. A new file the
      page needs offline goes into `sw.js`'s `KEEP` list.

    When asked to improve graphics, improve *art direction within the
    constraint* — lighting, colour, silhouette, texture design. Do not
    modernize toward higher fidelity.

    ## Performance

    Target is 60fps on an iPhone. `antialias:false`, `setPixelRatio(1)`, no
    realtime shadow maps. Keep it that way. The draw call count is the number
    that matters on a phone; the frame counter is under *The field (testing)*
    on the pause screen.

    - **Never change the number of lights in the scene.** three.js recompiles
      every lit shader when it changes. `LPOOL` is a fixed pool in EVERY mode: a lantern's light goes through
      `addLight` and into `lanternLights` (or `LPOOL.extra` if nothing flickers
      it), never `scene.add`. It is made
      inside hex 0's capture window and `tileCommit` must go on skipping it; `bladeLight`
      stays at intensity 0 for ever (do not delete it, do not light it).
      Muzzle flashes, flames, bubbles, glows: sprites and haze, NEVER a light.
    - **Folding.** `bakeStatic(root)` folds a cathedral (or a tile group);
      `bakeWorld()` folds the field's and the Mire's scenery, never the path's
      (tile capture counts `world.children` by index). Anything interactive
      must be registered (`breakables`, `obstacles`, `MARKABLE`,
      `lanternLights`, `scars`) before the bake. **Anything that animates a
      world mesh or reads `mesh.parent` must call `unbake(o)` first or check
      `BAKED`.** `unbakeGroup(g)` asks by record, not by traversal. A `fold`
      breakable lets its group fold and claims only its `obs`.
    - The pause screen renders every fifth frame and the title every third.
    - **The cathedral's folds carry a baked shade** (`bakeSky`, `aBake`, one
      byte a vertex: how much sky it sees). It scales the HEMISPHERE's light
      only, through a twin of the fold's material (`skyTwin`) that shares the
      original's colour objects and carries its `onBeforeCompile`. Never bake
      it into a vertex colour (that dims the lanterns), never bake the moon's
      shadow, and call it only on a fold that never moves. `?sky=0` is off.
    - **Halos and wisps are not Sprites.** `addHaze`/`addWisp` return an empty
      Object3D with a `material` (`color`, `opacity`); `glowSync` draws them
      all as one mesh a pass. A new glow goes through them (or `glow()`), never
      `new THREE.Sprite`, and the two batch meshes are made before the world.
    - **A host rig is folded by joint and material** (`foldRig`, `RIGFOLD`),
      before any tint. It skips anything the rig names in its own properties:
      a part something will move, tint or detach alone must be on the rig by
      name BEFORE the fold. The hero's body is never folded, only a plain blade.
    - A pew is one mesh (`PEW.geo`); a path bone pile is folded where it is made.
    - The ground paint uploads only its dirty box (`flushPaint`); a wipe sets
      `GP.full`. Anything new that paints the sheet grows `GP.box` or sets it.
    - LOD (`lodUpdate`): the threshold is APPARENT size, not distance (scopes).
      Never swap the boss, a mini, anything dead, ragdolling, burning or
      scattering. A part added directly to a rig's `root` is LOD'd unless
      tagged `userData.lodKeep`. `lodUpdate` owns `rig.body.visible`; nothing
      else writes it.
    - `geoCache` keys are quantized by `gq()`; keep every rig size going
      through it or the cache grows without bound.
    - The world sits within ~80 units of the origin. Do not pull the far plane
      in for clear air — it was measured. Dense fog moves it via `G.fogK`.
    - Folding and LOD figures, and every other measurement, are in NOTES.

    ## Rules and traps, by system

    Each line is a rule. The why is in NOTES under the same names.

    ### three.js (r187, wearing r128's light)

    The game was drawn against r128, and its look is made of things the
    library has since stopped doing. `tools/build/three/legacy.js` (THE OLD
    LIGHT, bundled into the line) and the `PATCHES` in `build.js` put each
    back; every one is checked at build or at load, so a new revision fails
    loudly. `docs/three-r187/README.md` has the proof, picture by picture.

    - **Lambert is lit per VERTEX** (`lights_lambert_vertex`, `vLightFront`,
      `vIndirectFront`), and `flatShading` on a Lambert does nothing, as in
      r128: it follows the geometry's normals. Never "restore" three's own
      per-fragment Lambert: the pool of point lights is cheap only this way.
    - **Light intensities are r128's**, not physical: no candela, a point
      light reaches zero AT its `distance` (`(1-d/distance)^decay`), and every
      `PointLight` names its decay (the library's default is now 2). Only
      Lambert and Phong carry the old units: no Standard/Physical/Toon.
    - **No colour management** (`ColorManagement.enabled=false`): a hex is the
      number it says; "as seen" colours still go through `convertSRGBToLinear`.
    - A texture is sRGB by `tex.colorSpace=THREE.SRGBColorSpace` (was
      `.encoding`); it is stored RGBA8 and decoded in the shader after
      filtering, never SRGB8. A render target's texture `colorSpace` is what
      the shader WRITES into it (`rt`, `hazeRT`, `heroRT` are sRGB; the grade
      quad reads them raw). A texture sampled through a uniform of the game's
      own is raw: decode it with `sRGBTransferEOTF(...)`.
    - Shader names a patch may lean on: `vMapUv` (not `vUv`),
      `<colorspace_fragment>` (not `encodings`), `sRGBTransferEOTF` (not
      `mapTexelToLinear`/`sRGBToLinear`), `geometryNormal` in the light loops.
      **A string replace that matches nothing is silent**: `tools/three-parity`
      counts them (`misses`); run it after touching any `onBeforeCompile`.
    - A partial upload is `attr.addUpdateRange(start,count)`, not `updateRange`.
    - **A raw GL call on one of three's textures goes through `renderer.state`**
      (`bindTexture`, `pixelStorei`): the library caches both, and a bare
      `gl.pixelStorei` leaves it believing the old value, so the NEXT texture
      it uploads comes in upside down (`flushPaint`).
    - `MeshDepthMaterial`'s RGBA packing has R as the TOP byte (`bakeSky`).
    - A see-through two-sided material is drawn in ONE pass, an opaque one
      writes its own alpha, and cones carry no zero-area faces at the tip
      (fewer triangles than r128; the same picture).

    ### Declaration order (boot)

    - **Function DECLARATIONS, not const arrows**: `isThief`, `adsWalk`,
      `buildGunModel`, `isGunKey`, `fpsRespawn`. Each is reached at boot before
      its line; a const puts it in the temporal dead zone and kills the game.
    - `const FPS` is declared beside `G`, ABOVE `player`. `REAPER_T` is below
      `player` and safe only because `takeMark()` never runs at boot. Do not
      move either.
    - `buildGunModel` touches neither `GUNS` nor `FPS` (the rig calls it at boot).

    ### Shading, colour and textures

    - The brick swim is capped in the shader (`PSX_AFFLIM`, `?affine=`). If
      bricks shear, lower the cap; never add geometry. `WSEG` segmenting is for
      the per-vertex lighting.
    - The grade's S-curve is shaped on `min(c,1)`; over-bright goes white.
      Keep it monotonic.
    - A textured material's `color` is a multiplier over white: brighten it
      with `emissive` or `multiplyScalar` above one, never by lerping a tint.
    - `Material.clone()` drops `onBeforeCompile`: reapply `psx()` or the part
      stops wobbling.
    - **Every canvas reaches WebGL through `cleanCanvasUploads`** (Safari
      speckles the see-through pixels of a canvas uploaded as itself). It must
      stay AFTER `'use strict'` and before the renderer. Never upload a canvas
      another way (an `ImageBitmap`, an `OffscreenCanvas`, a raw `texImage2D`
      on a WebGL handle) without its `getImageData` pixels. A canvas repainted
      during play is made with `willReadFrequently`. `?rawcanvas` turns it off.
    - Sky dome: the horizon is the MIDDLE of its texture; paint the top half.
      A radial gradient uses absolute canvas coordinates — scale about the
      lobe's own centre.
    - Anything drawn into the `road` texture that can wander is drawn
      `source-atop`; `road` wraps in y.
    - **A silently absent mesh is back-face culled first.** Check the index
      order (roads wind `(a, a+2, a+1)`). Then recolour it red to prove it is
      there before moving it.
    - A disabled vertex attribute does not read 0: every ground geometry
      carries `aTrail` (zeros on the field and in the Mire).
    - `TRAIL_WIG` is repeated in GLSL inside `TRAIL_GROUND.frag`. Change one,
      change both.
    - The path's own textures are flagged `bpOwn` (a plain property, from
      when r128's textures had no `userData`) and disposed on teardown. A
      texture `clone()` now shares its source's upload; dispose still pairs.
    - A stand-in for shader warming (`clipWarm`, `warmEffects`) carries the
      same attribute set as the thing it stands for; programs live for ever in
      `PROG_KEEP`.
    - A pixel face needs a pixel-sized outline (`OL` 1.6 of a cell), or the
      outline closes its gaps. The heart is `HEART_PX`, one map for the HUD
      and the drop: change it once.
    - Icon: a gap thinner than one cell does not render.
    - A strong colour on a dark texture (`rag`, `cloth`) reads near black under
      Lambert, whatever the colour. For a flat bright colour (a banner) use an
      untextured `lam`, and give the hex raw, not through `lin`.

    ### Snow and marks

    - **`onStone(x,z)` is asked inside every producer** — `snowStamp`,
      `printSnow`, `snowPuff`, `trailPush`, `trailHead` — never at call sites.
      Every copy of the 4.5 reach is `onStone`.
    - Boot-prints are `TROD`, the furrow is `TRAIL`; `PLOUGHS()` picks one,
      never both. No mark gets its own mesh.
    - Marks sit ABOVE the ground and above the road ribbons.
    - `snowSink()` sinks bodies and never changes `heightAt`.
    - `wearSnow` is the hero's whole wardrobe: parts chosen by height up the
      body, boot materials cloned. **Weapon meshes (`wep`) are never tinted**
      (their materials are shared). `tintBlade` writes into
      `rig.snowDress`'s recorded `base`.

    ### The pilgrim

    - Swing weight: `seg4`'s ease-in and the under-damped `JOINT_K`/`JOINT_D`.
      Do not "fix" the overshoot.
    - Any new way into `attack` calls `player.chainIn()` (`ATK_ENTRY`), never
      `t=0`. `CHAIN_OUT` is .88; `CAST_OUT` .80. If an arc looks short, check
      `seamDur` against the weapon's wind before touching a pose.
    - `seamGrab`/`seamBlend` run immediately before `updateRigExtras`. New
      joints go in `SMOOTH_JOINTS`.
    - **`rig._sm[k]` is SIX numbers.** A three-wide snapshot NaNs the joint and
      it vanishes silently. A vanished limb: read `_sm` for NaN first.
    - A rolling attack fires at `R.ROLLED`, not `R.LAND`. Roll `SPD` is balance.
    - Life: `HEART=10`; every enemy `dmg` is a multiple of `HEART/2`.
    - `die(kx,kz,force,kind)` — kinds `blade`/`bone`/`heavy`/`poison`/
      `buried`/`fall`. `respawn()` calls `rebuild()`.
    - **hp is parked at 999 across any `severLimb` call** that is not meant to
      kill (it kills at zero and would count the marrow twice).
    - The dead frame does NOT run `updateRigExtras`; it runs `updateRigCloth`
      only. `_spNow` is zeroed in `die()`. The dead root is placed by whoever
      posed it.
    - `floored` and `poseFall` are the only writers of the living root's pitch;
      it is reset every other frame.
    - **A `grabbed` pilgrim**: `takeHit` returns early after damage. Anything
      new that changes his state on a hit must ask about `grabbed`.
    - `AudioSys.setBlade(k)` is set in `rebuild()`. Never branch on `LOADOUT`
      inside AudioSys. Anything else that swings names its own steel.
    - `ultraThud` never sets hitstop and never plays `quake()`.
    - The imbued glow is gone for good: an element is a shade on the steel.
      Motes are held back in first person.
    - The wand: `bladeMesh` is the ROD (the orb is Basic, no emissive). No
      emissive floor on the wizard. One-handed weapons set `rig.oneHand`.
      Bubbles: `BUB_MAX` 8, two draws each, never a light.
    - The bat: its own `weapon()`, its own carry (`BCARRY`). Trace the barrel
      before touching a swing pose.
    - The iaido draw: test it away from the cathedral plinth.
    - Home run and bat shatter: detached joints get empty stubs; deepest first.

    ### Input

    - **Do not remove any of the stick's ways out** (`endPtr`/`dropStick`,
      `lostpointercapture`, the window-level catch, `reapStale`, the re-seat,
      and `livePtr`). `livePtr` is emptied by up or cancel and nothing else.
    - `fireDownT` is stamped in `fireDown()`, whichever button went first.
    - A blade behind the eyes keeps the shooter's buttons; the right half is
      the look. This was tried both ways.
    - `bindBtn` wraps `setPointerCapture` in a try.
    - `lockAuto` gates the LOCK, never its consumers.
    - The pad (`Input.pad`) is polled at the TOP of `frame`, ahead of the pause
      check, and writes the same `st` the thumbs and keys do. Its menu cursor
      presses by raising `pointerdown`: a new pressable thing in a panel needs
      one of the classes in `padItems`, not a handler of its own.

    ### Camera

    - The camera is clamped inside the world (hex on the field, `|x|<20.5` on
      the path — keep them separate) and walked back from its look point to
      the first stone (`camStone`).
    - The lock looks at the chest (`markY − LOCK_CHEST`). The only lock
      exception is a gun behind the eyes.
    - **A gun owns `G.camPitch`'s resting value.** One writer, gated on
      `G.camHeld`. Do not add a second.
    - `VIEW.fov`/`VIEW.sens` are the player's. **Every aimed field goes through
      `adsFovOf`.** `applyFov()` is the one place the lens returns to rest; the
      rest lens is `baseFov()`, not `VIEW.fov`.
    - The shake is an angle (`SHAKE_ANG`) and the picture's, never the round's
      (`gunRay` reads `FPS.fwd`).
    - Cutscenes animate nothing; they are camera tracks over existing
      entrances. Four beats; epithet above, name below. Bearings are from the
      pilgrim's line. `cutSubject` and `cutHold` both stay. A scene puts the
      sights down and ends with `camSnap()`.

    ### First person and guns

    - **There is no blade viewmodel, and there must not be one again.** The
      camera sits at the eye (`FPS.eyeY` 1.74) and the pilgrim's own arms and
      weapon are what you see. Re-measure the hit spheres before moving the eye.
    - The body is masked by LAYER (`fpsMaskRig`, layer 3), never `visible`,
      and the line is taken off the living rig.
    - **Only `updateGun` shows the viewmodel; only `syncFpsRig` puts it away.**
      Anything a GUN owns belongs in `updateGun`; only what the VIEWMODEL owns
      belongs in `updateViewmodel`.
    - ADS is computed (`ADS_EYE`, `sightH`, `sightZ`, `adsZs`/`splitAds`), never
      hand-tuned. Do not lower `camera.near`. A part goes aft only if it would
      cross the near plane.
    - **Any new or changed viewmodel pose: project its barrel.** Carries are
      sold by roll and drop, never yaw.
    - The sights cap you to a walk (`adsWalk`); they do not come down when you
      move. `gunGiving` caps a retreat, never a charge.
    - The crosshair is sized in the screen's own measure. Do not convert it to
      pixels or scale it with the weapon.
    - The muzzle flash is depth-tested, one true size, and never a light.
    - **Gun materials are shared** (`gunMats()`): no emissive floor, never
      tinted. `g.port` stays out of `vmParts`.
    - **Any new caller of `gunSwapped` checks `FPS.reloading` first.** The only
      reload cancel is a dodge. The reload is one plan table (`RELOAD`,
      `reloadPlan`) driving sound, props, viewmodel and rig.
    - Magazines are `magA` inside `magG`; slides `slideA` inside `slideG`.
    - **`addObstacle` and `addWall` take the crown's world `top`**; every
      breakable goes through `addBreakable`. `BP.obstacles.filter(o=>o.top==null)`
      must stay empty.
    - `hitscan` asks spheres in order: head, limb, trunk.
    - An area hit reports its hitmarker after the loop, from what it touched.
    - Sites keyed on `'sniper'` need a `'kar98k'` case (tracer, hole, vibration,
      two flash sizes). The `sniper` key is the Barrett; keys never change.
    - Sights: a second iron set needs `ring:true`; `attOf` degrades unknown
      choices to `iron`. Nothing may cross an aperture's hole or the ACOG's
      bore (radius under `R`). One bore, one ring. `M.tube` is `DoubleSide`.
      The UMP ring's `ay2` never goes under .0965. The rear element is what
      shrinks, never the front.
    - Modelling: guns are `vmOct`; a cut is narrower than its surface and a
      step off its colour; a detail sits AT the surface. Metal is a saturation
      ramp. Two guns are told apart by proportion, not colour.
    - The weapon bar's selector is `#fpsCtl #fbSwap` (specificity).
    - Reserves by calibre through `resOf`/`setRes`.
    - Harness traps: `fireGun` fires from the rig's muzzle (drive real frames);
      set `FPS.adsOn`, not `FPS.ads`; a scattered skeleton is not shootable.

    ### Audio

    - Background audio runs through `musicMaster` at `BG_GAIN`.
    - `noiseBuf` is BROWN. Clicks, scrapes and strikes use `white:true`.
    - Reload foley is `metal`/`mscrape`; no triangle tone. The arrival is the
      loudest thing in a stage. Measure levels in 10ms RMS, not sample peak.
    - The hitmarker is short, dry and high-banded; reach for the band, not the
      level. Brass is short and inharmonic; shorten it, never raise it.
    - The sniper's tail is density, not a count of echoes.
    - `quake()` is for real explosions (the rocket), never `ultraThud`.

    ### Horrors

    - A hollow is 85, a thrower 70, a brute 140. The Barrett's 96, the Kar98k's
      60 and the red multiplier 2.2 (`Math.round`ed) are tied to them.
    - Fire goes through `fireBite(e)`, never `burnT`. `dowseFlames` on death
      and on tile recycling.
    - `startRagdoll(...,force)` is the only way a boss gets one; do not tidy
      the root's rotation afterwards.
    - **The pilgrim and the horrors go over a rim by different rules**
      (`groundGone` vs `overBrink`). Do not unify them. `groundGone` is 0 inside
      the lip, unconditionally. `ragFree` lets a body off the world, cloth too.
    - Arrows are ballistic; the hit test sweeps the step's height range.
    - The pack: keep `packSteer`'s bounding test; `alertPack` is a beat, not a
      stun.
    - The host: `bigLead` runs first; the draw loop breaks on an empty option
      list. **Changing a template's cost: re-measure the THINNEST seed.**
    - The rise: depth per metre of rig; a planted hand is a solve; blends use
      `sstep`, never `easeOut`; `riseRate` reads three widths; the rise cannot
      be interrupted. Harness: exclude `rig.imp` and `lodKeep` from heights.
    - A parry is a blow aimed at you: not `bash`, and facing the pilgrim.
    - The Bell-Called: the bell is `tough` with `onHit`; the skull is WARDED,
      not `untouchable`; `barFrac` for anything fought in pieces; floaters set
      `flies` (read through `aloft(e)`); the jaw opens on POSITIVE rotation.x;
      the hands are a left and a right (`body.scale.x` keeps its sign); skull
      heights are measured constants. Re-measure claw tips if the hand changes.
    - The Arm: `this.x/z` is the palm near the ground, else the root (the ROOT
      while its own scene plays); `spheres()` for gun hits. A grab is a player
      state. Its FIRST tell is at home, ahead of the pilgrim: a scene needs a
      bearing, and one under his feet has none.
    - **A horror of its own class has none of the host's states.** Anything
      that WRITES `'stagger'` onto a horror asks `staggers(e)`; anything that
      writes `'held'` or `'down'`, or picks a backstab or finishing target,
      asks `isHost(e)`. A horror left in a state it does not know stands
      frozen for good. `alertPack` wakes a `'dormant'` horror only if it has a
      `wake()`: a new class that lies dormant either has one or is skipped.
    - A Frostbound and a Shade never `patrol()`: a roaming template leaves
      them where they were sown.
    - **Every kill's marrow goes through `shedMarrow`**, and so does the lore's
      tally (`loreFell`). A new horror's key is its codex key: if its `kind`
      is not already one, map it in `cxKeyOf`. A kind that enters in its own
      scene goes in `MEET_SCENE`, or it gets a name card as well.
    - `DEF.might` is applied in every horror's `takeHit`, never at a call site.
    - New siege-walkers need `zombieMove`'s stuck-on-a-tree detour.
    - `reaperFinish` spends existing kills; the Warden is excluded.
    - `fellTree` wraps the tree in a pivot at its foot; the obstacle drops the
      instant it starts to fall.
    - NaN bounding spheres: the guard is in `tip()` and `boltLine`/`boltArc`.
    - **A shield is decided BEFORE the blow** (`shieldBlocks`, called from
      `meleeHit`, `gunHit` and `arrowStrike`): the melee loop severs, scatters
      and bleeds AFTER `takeHit`, so a block inside `takeHit` would stop only
      the damage. Area attacks pass the shield on purpose. `gunHit`'s early
      return still returns `{kill,head}` — its caller reads them. Hollows get
      their shields by `posHash` in the pair and patrol templates: no draw
      moves, so the field's host is unchanged.
    - The fog wraith lives only while `RUN.weather==='fog'` (`wraithTick`);
      `leave()` removes one without marrow. One manifests at a time.
    - **The Ravine Wyrm's body follows its head's `trail`**; a segment under
      the soil is hidden, so the chain dives by itself. Its `x/z` is the
      nearest part above the soil (untouchable when there is none). A run
      carries one by `R.wyrm`, the LAST draw on the run's stream. Its scenes
      are shot along the trench: a lens swung to the side is up the wall.
    - The Lamplighter's light is `lampNear(e)`, cached for 20 frames on the
      horror; the extra blow goes through the strike's `hd`, never `this.dmg`.
      Its lantern is a Basic box and a sprite, never a light.
    - The Hanged's rope is a child of its root, placed in world space through
      `worldToLocal`, and `lodKeep`. Its rig is `humanoid=false`. A hanged
      pilgrim uses the Arm's `'grabbed'` state.
    - **Anything a build drops into the host goes through `sowOdd`** (queued
      on the path, straight in on the field). New variants are picked by
      `posHash`, never `rnd()`, so no draw moves.
    - The Drowned Bride's body is SUNK below the bed while she is under
      (`BRIDE.SUNK`), never hidden: `lodUpdate` owns `rig.body.visible`. Her
      ripples ride the root. Her floor is `pathHeightAt`, never the deck.
    - A Gargoyle's perch is an `Object3D` anchor in its hall's group
      (`PERCH`, `perchAdd`), read every frame; `gargTick` wakes one lazily
      near the pilgrim. Its stone is a CLONE of the hall's material (a flash
      on the shared one lights the hall). It never wakes, or chases, under a
      roof (`inNave`).
    - The Frostbound is `Enemy.frost`, rolled by `posHash` (no draw moves).
      Dormant, its root stands ON the ground in its ice (`encase`); `wake()`
      thaws it. Its blows go through `frostBite`. Ice patches (`ICE`) are
      marks: above the ground, wound to face the sky, disposed when they melt.
    - The Ossuary King is its own class with a humanoid rig and
      `rig.humanoid=false`. Its breaks are `KING.BREAK`; while it lies in
      pieces its only sphere is the heart. It takes the sunken hollow's bowl by
      `posHash` on the tile, never `rnd()`.
    - The Shade is `Enemy.shade`. Dormant it is unseen (`root.visible` false)
      and `wake()` steps it out. Its roll and flask are decided in
      `shadeCall` before the state's own step; a blow spills the flask in
      `takeHit`. Its roll reads the pilgrim's attack STATE names: a new
      attack state goes into that list.
    - **The Rider is two bodies.** Mounted it is `RiderHorror` (its own rig, the
      top half of the bar; its `die()` unhorses). On foot it is
      `Enemy('boss',{rider:true})`, so **every `this.boss` rule that means "the
      Warden in the nave" also checks `!this.rider`** (`onBossDead`, the nave
      clamp). `riderYard` holds it to the yard; `riderFell` opens the keep.
      The horse was folded by material (`hbs`/`nks`/`hds`) until 24 December 2026;
      now it is one part a joint ("The Rider's horse, from Stubbs").

    ### The world, the path and the modes

    - **Every per-tile roll gets its own hashed stream** (`hash32`), never the
      second `rnd()`. Chunks shape details with `posHash`, never `rnd()`.
    - Terrain features carry BOTH `tp0` and `tp1`. A ravine run's feature rides
      in its LAST tile (`ravCarry` in the next run's first); a run never
      crosses a cathedral.
    - **Anything built at fixed heights on the path is lifted by the tile's
      base** (`tileCommit`'s `offY`, `pathBase`). Level on purpose: cathedral,
      ravine run, river, pond, fork, narrows.
    - **Anything new built at tile 0 on the path goes inside one of the
      `tileCapture` windows in `buildWorld`**, or it outlives its ground.
    - Loops over path tiles start at `PATH.lo`. `teardownTile` empties a torn
      tile's arrays IN PLACE and drops its roads, decks, stairs, bake records
      and own textures.
    - `bakeStatic` on a tile group is fine; `bakeWorld` on the path is not.
    - **A chunk on the path cannot see its own road** (step 0 builds the chunk,
      step 1 lays the road). `roadPlan(t)` puts the route into `roads` for step
      0 with `BUILD.plan` set, and `nearRoad` then ignores every other road
      (they are in the world's frame). A new special with its own road shape
      adds it to `roadPlan`. On the path a wedge's axis IS the road: anything a
      chunk centres on the axis needs a path branch (the chapel, the causeway,
      the ruins), gated on `BUILD.plan` so the field's draws do not move.
    - Ravine: trunks are `wood` obstacles, not `tree`; the chunk's `free()`
      keeps the trail clear; nothing stands in a stream bed (`streamNear`).
    - **Every piece of foliage goes through `leafMat()`**; fallen leaves do not.
    - **Anything `applyTime` writes goes into `xfSnap`/`xfSet`**, or a gradual
      turn snaps it. `xfTick` runs after `updateWeather`.
    - Weathers are validated against `WX_NAMES`. Settled fog hides the dome.
    - Roads: `layPath` (mitred polylines); its option object is `opt`. The
      ravine trail is painted into the ground (`TRAIL_GROUND`, `aTrail`).
    - The slope limit judges the ground MESH (`slopeHold`); water banks exempt.
    - The path's sides are a cliff (`pathEdge`); the way back is a cliff
      (`PATH.backZ`). `drainSpawns` clamps inside `pathEdge−1.4`.
    - A bridge is a deck in `heightAt` (`deckAt`), not in the ground.
    - Mileposts dispose their canvases on teardown.
    - **The castle** stands at `PATH.castleK` (30; -1 on the ravine-only path
      and the codex, which lays its own; `?castle=N` for testing) and takes that
      hex's cathedral slot. Its measure is ONE table, `CASTLE`, read by the
      build, the flattened ground (`pathGround`), the widened edge (`pathEdge`),
      the camera (`castleStone`/`castleWalk`) and the Rider's yard. **New stone
      on it goes into `castleStone` too.** The gates are obstacles that
      `castleTick` removes when they lift; the winch is a `tough` breakable with
      `onHit` (the bell's rule).
    - **The Mire (`DEF`)**: every field-only gate is `!PATH.on&&!DEF.on`. Every
      rule that reasons from `HW/HL/PW/PL/PH` is a cathedral rule and needs a
      `!DEF.on` gate. `G.bossActive` is never set in the Mire; a round's boss
      is a `mini`. The player's blows never damage the house. The house is at
      `MIRE.hx/hz`, not the origin.
    - The cathedral: collision (`HW`/`HL`/`WALLT`, plinth, portal) did not move
      with the gothic pass; keep it. Crockets are tetrahedra. `srand(444)`
      precedes the vault. Gargoyle anchors are `Object3D`s.
    - The codex: `G.mode` stays 'play'. **A new horror needs a `make` entry**;
      a new weapon, armour or weather needs its words in `CX_BLADES`,
      `CX_ARMOUR` or `CX_WX`. `opts.plain` stops the red roll.

    ### Interface

    - Every record is localStorage under `bp_`. `saveOut` copies every `bp_`
      key but the panels' tabs; a new record needs no more than the prefix.
      `sw.js` is NETWORK FIRST: never make it cache first, or a phone keeps an
      old game for good. It registers only over http(s), never under `file://`.
      It lets `?check` requests through untouched, and fetches the page itself
      `no-cache` (revalidated), so an update arrives on the next load.

    - `#toast` sits at z-index 12, over the pause panel and the shop.
    - Panels are tabbed (`panelTab`); `setPaused` refuses while the shop is open.
    - A thin slider needs a 22px hit box and stopped pointer events.
    - **The title is a menu** (`MENU`, `menuInit`, `menuGo`): three ways and the
      codex, and a card. The path and the ravine are ONE way with two routes
      (`MENU.route`); never put a second path back as a way of its own. A way
      not loaded is begun by reloading with `?go=1`, which begins at boot's end
      and drops `go` from the address; `html.going` hides that page's title
      before it is drawn. `menuInit` runs after `buildWorld` (only then is the
      page's way known). Sound held by a phone starts on the first touch
      (`wakeOnTouch`).
    - A harness begins a run with `enter(pg,'#modeX')` in `tools/check`: it
      taps the way's row (which begins the chosen way) and BEGIN if needed.

    ### How to measure (each one settled an argument)

    - Count an effect's pixels by rendering twice (on, then hidden) and
      differencing.
    - Size anything on screen by projecting its vertices through the camera.
    - Find what fills the picture with a `Raycaster` probe from the camera.
    - Prove a small part is missing by recolouring it.
    - Check a hinge's sign by traversing with `matrixWorld` at two openings.
    - Trap a NaN producer by patching `computeBoundingSphere` and reading the
      vertex count.
    - Stalls: hook `gl.linkProgram` and time `renderer.render` per frame.

    ## Conventions

    - Commit messages are evocative prose, lowercase-leaning, in the game's own
      voice — e.g. *"Sound, third pass: voices for the hero and the Fallen One,
      slush for the Unburied."*
    - `README.md` is the design document and is kept current. When you change
      behaviour, update it in the same commit. New rules go here, their stories
      in `docs/NOTES.md`.
    - Pushing to `main` deploys to GitHub Pages at
      https://arterramarketing-hub.github.io/bonepath/ . The `github-pages`
      environment is set to "No restriction" for deployment branches; narrowing
      it breaks deploys after a rename.

    ## Testing

    `tools/check/run.js` loads the game headless and fails on any page error:

    ```sh
    cd tools/check && npm install     # once; playwright-core only
    node run.js                       # everything, ~6 minutes
    node run.js parse boot            # the quick pass, ~1 minute
    ```

    Checks: `parse` (every inline script compiles, and the three.js line
    carries every `THREE.Name` the game uses), `boot` (field, path, ravine
    and Mire start clean), `codex` (every entry of every section), `path` and
    `ravine` (walk about seventy hexes), `road` (nothing a hex builds stands on
    its own road), `castle` (raised at hex 3: the gate,
    the Rider's two halves, the keep, the road on), `leak` (walk to hex 80;
    ceilings on heap, geometry and the registries). Chromium comes from `$CHROME_PATH`,
    then `/opt/pw-browsers`, then playwright's own install.
    `.github/workflows/check.yml` runs all of it on every push; it never
    deploys.

    `tools/three-parity` holds the PICTURE still: `shots.js` draws some
    forty frozen frames (its own clock and dice, so two runs of one file are
    identical to the pixel) and `compare.js` differences two sets. Take a set
    before and after anything that touches the renderer, a shader patch, a
    material or the three.js line; the floor is zero.

    The game exposes `window.BP` for harnesses (`BP._reg()` counts the
    registries). A new system worth probing should be added to it.

    Run at least `parse boot` before every push, and the whole set after
    anything touching the path, the codex or a registry.

