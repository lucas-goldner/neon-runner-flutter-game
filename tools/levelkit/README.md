# City level kit

One city = one folder `tools/levelkit/cities/<id>/` holding `city.py`. Running
it fetches OpenStreetMap (cached as `osm.json.gz`), builds and validates the
level, writes `assets/data/levels/<id>.json` and renders `preview/*.png`:

```bash
python3 tools/levelkit/cities/<id>/city.py
```

It prints a report ending in `OK`, or `ERROR` lines that must be fixed.
Python needs `numpy`, `pillow` and `shapely`.

## The game

A neon night-time endless-runner set in real streets: the hero drops from the
sky onto the first leg and runs ~30 m/s along a three-lane track (lanes 3.6 m
apart, corridor +-6.8 m), dodging, jumping, sliding, grinding rails and
running along carriage roofs, until a finale at a landmark. World frame:
x = east, y = up, z = SOUTH, metres, origin = `origin`.
Obstacles (fixed and moving), collectibles, lamps, neon signs, buildings, side streets, parks,
water, minimap and HUD names are generated. You design the route, landmarks,
vehicles, look and names.

## `city.py`

```python
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import citylib

CITY = dict(
    id='rome', name='Rome', country='Italy',
    subtitle='Start → Middle → Finale', blurb='one punchy sentence',
    origin=(lat, lon),               # start of the route
    bbox=(south, west, north, east), # OSM extract, keep it <= ~3.5 x 3.5 km
    accent='#RRGGBB', palette=[six '#RRGGBB'],
    legs=[...], finale=dict(...), landmarks=[...],
    vehicles=[...], carriage=dict(...), roller=dict(...), swinger=dict(...), signs=[...], road_signs=[...], theme=dict(...),
    # optional: max_buildings=2000, skyline_min=75 (m), seed=7, skip_buildings=[osm ids],
    # clear_circles=[((lat, lon), radius_m)], extra_queries=[overpass ql],
    # street_walls=True: houses that stand in the track's corridor are cut back
    #   to it instead of dropped, so narrow streets keep their fronts
    #   (street_half=10.2 m from the centre line). Use it in every new city.
    # hurdle=dict(name, parts): the city's own low barrier, see below
    # tree_clear=[((lat, lon), radius_m)]: open lawns without trees (landmark
    #   footprints and the sight lines to them are kept clear automatically),
    # default_height=lambda tags, area, u, x, z: metres   (u = stable random 0..1)
)
if __name__ == '__main__':
    citylib.run(CITY, __file__)
```

### legs: the route, 2200-4200 m in total (aim for 2600-3600)

`dict(name='Via Appia', local='…', via=[(lat, lon), ...], mode='road', prefer=['Via Appia'], height=0, deck='stone_arch', shield='SS7')`

* `mode`: `road` | `path` (roads + footways) | `rail` follow the OSM network
  between the `via` points (shortest path; ways whose name/ref contains a
  `prefer` string are strongly favoured); `line` goes straight through the vias
  (bridges, imagined skyways, plazas).
* Each leg starts where the previous one ended. Leg 1: street level, >= 90 m.
* `height` = track height in metres (0 = street). A change ramps over
  `ramp` metres at the start of the leg (default ~13 m per metre climbed).
  Elevated track gets a visible structure, `deck`: `concrete`, `steel`
  (riveted girders and steel columns), `brick_arch`, `stone_arch`, `bridge`
  (slim deck without piers, for spans over water or inside a landmark bridge).
* `mix` (optional) = the obstacle blocks this leg cycles through, any of
  `gauntlet`, `yard` (parked carriages), `traffic`, `trains`, `slide`, `rail`,
  `combo` (wall run + transfer). Defaults suit most legs.
* Mix street and elevated legs, use 4-8 legs, and give them real names.
* Buildings within 9.5 m of the track are dropped, or cut back with `street_walls`.
* Limits: turn radius >= 18 m, slope <= 17 %, no self-overlap (crossing over
  needs >= 6.5 m of height difference), corners up to ~90 degrees.

### finale

`dict(name='Colosseum', callout='COLOSSEUM IGNITED!', hud_title='ROMA IGNITED', colors=[6 hex])`
The route's last point is a rooftop / terrace podium (elevated, 6-22 m). The
camera then orbits the hero looking FORWARD along the route, so stand the
finale landmark straight ahead, 15-60 m beyond the last route point.

### landmarks: at least 6, built from primitives

```python
dict(id='arch', name='Arch of Titus', at=(lat, lon), yaw=30, scale=1.0, parts=[...])
dict(id='gate', name='Gate', along=(lat, lon), yaw=0, on_deck=False, parts=[...])  # snapped onto the track
```

* `at`: free-standing. `yaw` in degrees; yaw 0 = local +z faces south, 90 = east.
* `along`: (lat, lon), or metres along the route (negative = from the end).
  Snapped to the track and turned with it (local +z = running direction), so
  the hero runs THROUGH it. Openings must stay clear: nothing within
  |x| < 6.4 m below 6.8 m above the track. `on_deck=True` puts y=0 at track
  height; `offset=(lateral, forward)` shifts it. The validator checks this.
  Widen real openings as far as needed; playability beats scale.
* `label=False` hides it from the map. OSM buildings inside its bounding box
  are removed (`keep_buildings=True` to keep them).

Part keys: `shape`, `color` (night-time base colour), optional `emissive` +
`glow` (0..3, light it up: this is a neon game), `rough`, `metal`, `alpha`
(< 1 = glass). Local frame: y up, z forward, x to the LEFT when looking along +z
(right-handed), origin on the ground.

| shape | keys |
| --- | --- |
| `box` | `pos` (centre), `size` [w,h,d], `yaw`, `top` (taper factor) |
| `cylinder` | `pos` (base centre), `r` or `rBottom`+`rTop`, `height`, `seg`, `stretch` [x,z] |
| `sphere` | `pos` (centre), `r` or `radii`, `half=True` for a dome, `seg`, `rings` |
| `prism` | `points` [[x,z],...], `y0`, `y1`, `top` (taper) |
| `gable` | `pos` (base centre), `size` [w,h,d], `yaw`: pitched roof, ridge along z |
| `arch` | `pos` (base centre), `size` [w,h,d], `opening` [w,h], `yaw`: wall with a round-headed opening through z |
| `beam` | `from`, `to`, `thick`: bar / cable between two points |
| `torus` | `pos`, `r`, `tube`, `axis` 'x'/'y'/'z' (axis the ring turns around) |
| `lathe` | `pos` (base centre), `profile` [[r, y], ...] from bottom to top, `seg`, `stretch` [x,z]: onion domes, stupas, bell towers, vases, rounded peaks |
| `loft` | `rings` [[[x,y,z], ...], ...] (all with the same number of points, in the same order), `caps`: a skin over cross-sections: twisted towers, hulls, sails, mountains |

Any part can be tilted with `rot=[rx, ry, rz]` (degrees; around z, then x, then
y) about `pivot` or its `pos`. `smooth=True` on `sphere` and `lathe` rounds the
shading off.

Any part can add `repeat=dict(n=5, step=[dx,dy,dz])` or
`around=dict(n=24, r=30, rz=20, center=[x,z], **{'from': 0, 'to': 360})`
(copies on a circle / ellipse, local +z turned outwards, `pos` relative to the
rim). Budget: < 60 000 faces in total, `seg` 8-20 is plenty.

Good to know:

* Spheres that glow less than 1 and are clearly greener than red and blue are
  drawn as tree crowns. Give green statues and domes a bluer tone.
* A part takes `repeat` or `around`, not both.
* Obstacles keep 12 m clear of `along` landmarks shorter than 90 m.
* Street lamps, crossing cars, swinging weights and falling crates avoid
  landmarks on their own.
* Seas (OSM coastlines), lakes and canals become water, islands and piers stay
  dry, and the sea runs on past the edge of the map. Check them on `map.png`.
  Where the track crosses water at street level it gets a causeway with
  parapets.
* Park trees keep off landmarks and one sight line to each. Add `tree_clear`
  circles where the view from the finish must stay open.

### vehicles and carriage

`vehicles`: 3-5 street vehicles that drive ahead of the hero:
`dict(type='YellowCab', size=[w,h,l], weight=3, parts=[...])`. Origin on the
ground at the centre, front = +z, w <= 2.6. Cars ~ [1.9,1.5,4.6]; buses up to
[2.5,4.2,10]. Include wheels, windows, head and tail lights (emissive).

`carriage`: the parked / oncoming long obstacle whose roof the hero runs on:
`dict(type='UBahn', length=14, height=3.2, parts=[...])`. Flat roof exactly at
`height` (3.0-3.4), body width 2.6-3.0, length 12-15, origin on the ground at
the centre, front = +z. Local rolling stock: tram, metro car, bus, ...

### roller and swinger: the city's own moving hazards

* `roller`: something round and local that rolls down a lane towards the hero.
  `dict(name='FOOTBALL', radius=1.15, parts=[...])`, radius 1.0-1.3. It turns
  around its x axis: a ball, or a wheel / drum / barrel lying along x (width
  <= 3.0).
* `swinger`: something heavy and local that swings across the track on a chain:
  a bell, a lantern, a disco ball. Same format, radius 1.0-1.6; the chain is
  added by the game and is fixed at the top centre (0, radius, 0).
* Both: origin = the CENTRE of the thing, `name` = short capitals shown when
  the hero dodges it (<= 16 characters), 5-60 parts, strong readable colours
  with some `emissive` so it stands out at night from 80 m.

Where these and the other moving obstacles stand is decided by
`obstacles.animate()`: it turns about every third plain row of barriers into a
swinging or rolling thing, a laser gate, a drone drop, a trench, a row of
pistons or a crossing car (`route.movers`). The lane the sparks run in stays
the way through. Cars only cross where both sides of the street are open.

### hurdle: the city's own low barrier

`hurdle=dict(name='FRUIT CART', parts=[...])` replaces the concrete barrier the
hero jumps over (55-90 of them per level): crates, a boat bollard, a flower
trough, a market stall. Origin on the ground at the centre, 2.4-3.0 m wide
(x), 0.85-1.2 m high, at most 1.3 m deep, front = +z towards the hero.
Runners must see at once that it is solid: a bold silhouette with a bright
emissive edge along the top. 8-40 parts.

### signs, theme

* `signs`: 10-16 short neon texts (<= 14 characters, Latin letters incl.
  local accents): districts, streets, food, greetings, puns. No real brands,
  shops, logos or trademarks anywhere, also not on vehicles or landmarks.
* `road_signs`: 3-6 of `dict(s=metres | at=(lat, lon), title='CENTRO', sub=['↑ Colosseo', '← Tevere'], shield='A1')`
* `theme`: `dict(deck='stone_arch', facade=dict(tower='#..', mid='#..', low='#..'),
  facade_style=dict(low='classic', mid='modern'), window='#RRGGBB', tree='#RRGGBB', sign_spacing=11, ped_rails=True)`. The
  facade colours tint night-time building walls (mid tones, e.g. `#C9A27E`
  terracotta, `#A9B8CC` steel), `window` tints the lit windows. `facade_style`
  per height class (`low` < 26 m, `mid` < 58 m, `tower`): `classic` = masonry
  with separate tall windows, shutters and cornices, `modern` = window bands.
  `look` is the sky, light and weather, see below. `far_city` scales the ring of
  made-up towers on the horizon (1 = like the mapped city, 0 = none: islands,
  deserts, small towns); `far_clear=[((lat, lon), radius_m)]` in `CITY` keeps
  parts of it empty (landmarks and the sea always are).

### theme.look: sky, light and weather

The sky is a gradient with clouds, stars and a moon or low sun; the wet road
mirrors it, so these colours set the whole mood. Give every city its own hour
and weather. All keys are optional:

| key | meaning |
| --- | --- |
| `zenith`, `middle`, `horizon` | sky gradient from top to bottom |
| `glow`, `glow_power` 0-1.5 | afterglow at the horizon ahead |
| `orb`, `orb_size` 0.01-0.1, `orb_height` 0.08-0.9 (radians) | moon or sun |
| `stars` 0-1, `clouds` 0-1, `cloud_lit`, `cloud_dark` | |
| `key`, `key_power` 0.4-2, `ambient` [r,g,b] around 1 | main light, fill light |
| `neon` [3 colours] | building trims, shop signs, rim light on the hero |
| `lamp` | street lamps and the lights of the far city |
| `trim` 0-1, `media` 0-1 | how many buildings get neon outlines / video walls |
| `wetness` 0-1 | 0 dry stone, 0.5 damp, 0.9 deep mirror puddles |
| `haze` 0-2, `saturation` 0.8-1.2 | |
| `weather` | `rain`, `clear`, `dust` (blowing sand), `snow`, `confetti` (bright paper), `petals` (pink blossom), `embers` (rising sparks) |
| `water` | sheen of seas and lakes; without it they take the colour of the sky at the horizon (a warm sky makes them brown) |
| `fall_color` | colour of the flakes, petals, dust or embers, e.g. orange marigold petals |
| `aurora` 0-1.5, `aurora_low`, `aurora_high` | northern lights: strength, colour of the hem and of the top |
| `ground`, `street`, `pavement`, `roof` | base colours of the open ground, tarmac, pavements and flat roofs (defaults `#2A3140`, `#222937`, `#4A4F5C`, `#232C3E`): snow, sand, clay |

New York, for example: `zenith='#050C2A', middle='#143A80', horizon='#C4703E',
glow='#FF9A3C', glow_power=0.75, orb='#FFEFD2', orb_size=0.055, stars=1,
cloud_lit='#4C5F9C', cloud_dark='#0A1536', clouds=0.34, key='#C4D6FF',
key_power=1.25, neon=['#2F8BFF','#FF3B3B','#FFB52E'], wetness=0.62, trim=0.5,
media=0.3, lamp='#FFC27A', weather='rain'`. Keep the sky dark enough
(night, blue hour or the last minutes of sunset) for the neon to glow.
