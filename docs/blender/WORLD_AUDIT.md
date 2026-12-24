# The world, looked at with Blender in mind (22 December 2026)

Eighteen set views and nine close ones (seed 7, noon, dusk, night; field, path,
ravine, Mire). The question was which things are poor because of their SHAPE,
which is what Blender mends, and which are poor for another reason.

**Done since (23 December): 1, 2 and 3**, by `tools/blender/world.py`; **4**, by `tools/blender/bones.py`; **5**, by `tools/blender/cathedral.py`, and the plank walls, in code; **6** and **7** (24 December), by `tools/blender/props.py`: the list is finished.

The test (`world_test.png`) stands today's tree,
cross and lantern beside ones modelled in Blender 5.3 in the game's own light.
They keep the look: same textures, same raster, a shade per vertex.

| test piece | triangles | text it would add to the page |
|---|---|---|
| dead tree | 760 | about 8 kB |
| ringed cross | 380 | about 2.5 kB |
| lantern post | 430 | about 5 kB |

## For Blender, in the order they pay

1. **Trees.** 54 on the field, today a five-sided cylinder with sticks; 58 bare
   poles in the ravine; the summer crowns are boulders. Four dead trees, three
   ravine trunks, a stump, a fallen trunk, and crowns made of leaf cards. A trunk
   is felled and marked (`fellTree`, `markTree`): it stays its own mesh.
2. **Lantern posts.** 32 on the field, 23 on the path: always in the picture, and
   a stick with a box on it. One model.
3. **Graves.** 36: boxes and two crossed bars. Ringed cross, tilted slab, open
   tomb, mourning figure, broken stump. Each breaks: keep `addBreakable`.
4. **The Hollow and the Warden.** A ball head, a barrel of painted ribs, pipe
   limbs. The most seen enemy and the last boss. Same joints; the Hollow needs its
   own `rig.imp`.
5. **The cathedral's carving.** The mass is good. The capitals, column feet, door
   surround, altar and candle stands are plain. Carved pieces, folded with the rest.
6. **Rocks and ruins' dressing.** Boulders are one icosahedron. Six rocks, a
   broken arch, a fallen column, a statue without a head.
7. **Bones, pews, the Mire's empty house.** Small, close to the camera.

## Not for Blender

- **Cathedral walls look like planks.** The brick picture is stretched along the
  long walls: blocks three metres wide beside windows. The uv, in code.
- **The stream is a flat blue strip**: a shader, a bed and a bank.
- **The field is one dark green.** Paint and height, in code.

## What it would take

Draw calls stay where they are: trees, lanterns and stones already fold into
their cells and hexes. Triangles go up. 54 trees at 760 is 41k on a field that
draws 75 to 90k, so trees want 350 to 450 and a plain far version. All of the
above is about 100 to 150 kB of text on a 2.3 MB page.
