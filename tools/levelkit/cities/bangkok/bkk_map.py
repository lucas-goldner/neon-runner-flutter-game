"""Bangkok: frame, extract (OpenStreetMap, ODbL) and small geometry helpers."""
import math
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', '..'))
import citylib  # noqa: E402

BBOX = (13.7355, 100.4835, 13.7590, 100.5130)
EXTRA = '''  way["waterway"]({b});
  way["man_made"]({b});
  way["amenity"~"^(place_of_worship|marketplace|ferry_terminal)$"]({b});
  relation["amenity"="place_of_worship"]({b});
  node["amenity"~"^(marketplace|ferry_terminal)$"]({b});
  way["historic"]({b});
  way["tourism"]({b});
  node["tourism"~"^(attraction|artwork|viewpoint)$"]({b});
  way["place"="square"]({b});
  way["barrier"~"^(wall|city_wall)$"]({b});
  way["building:part"]["name"]({b});
  way["bridge"]["name"](13.7300,100.4800,13.7750,100.5130);
);
out geom;'''.replace('{b}', ','.join(f'{v:.5f}' for v in BBOX))
QUERY = citylib.standard_query(BBOX).replace(');\nout geom;', EXTRA)


# Design frame: metres east (x) / south (z) of REF. Every position in this
# level was read from the extract in this frame.
REF = (13.7470, 100.4975)
_M = 111320.0
_K = _M * math.cos(math.radians(REF[0]))


def W(x, z):
    """Design metres -> (lat, lon)."""
    return (REF[0] - z / _M, REF[1] + x / _K)


def L(*p):
    return [W(*q) for q in p]


START = (884.0, 366.0)                    # Yaowarat Road, west of Ratchawong
ORIGIN = W(*START)
PROJ = citylib.Proj(*ORIGIN)
bl = citylib.bl

# ---------------------------------------------------- fixed points (OSM)
SWING = (408.0, -536.0)                   # the red ceremonial gate
PRANG = (-931.0, 368.0)                   # central tower of Wat Arun
FIN = (-800.0, 369.0)                     # terrace on the river, 130 m from it


def arc(c, r, h0, h1, n=8):
    """Points on a circle round c, by the compass bearing seen from c."""
    return [(c[0] + r * math.sin(math.radians(h0 + (h1 - h0) * i / n)), c[1] - r * math.cos(math.radians(h0 + (h1 - h0) * i / n))) for i in range(n + 1)]


CANAL = [(-152, -600), (-138, -470), (-130, -400), (-123, -320), (-127, -230), (-130, -150), (-132, -60), (-133, 20), (-132, 100), (-130, 160), (-124, 220), (-118, 290)]
CAUSEWAY, SKY = 1.3, 19.0

LEGS = [
    dict(name='Yaowarat Road', local='Chinatown', mode='line', shield='1',
         via=L(START, (850, 344), (822, 332), (789, 321), (750, 309), (700, 283), (650, 256), (606, 235)), mix=['traffic', 'slide', 'gauntlet']),
    dict(name='Maha Chai Road', local='Old City Moat', mode='line',
         via=L((606, 235), (578, 222), (559, 200), (566, 168), (578, 130), (593, 70), (606, 14), (622, -45)), mix=['traffic', 'rail']),
    dict(name='Rommaninat Park', local='Lantern Garden', mode='line',
         via=L((622, -45), (631, -90), (616, -140), (580, -186), (540, -238), (506, -290), (481, -334)), mix=['slide', 'combo']),
    dict(name='Giant Swing Square', local='Sao Chingcha', mode='line',
         via=L((481, -334), (469, -372), (470, -420), (477, -470), (470, -512), (443, -535), SWING, (372, -532), (330, -527)), mix=['slide']),
    dict(name='Bamrung Mueang Road', local='Phra Nakhon', mode='line',
         via=L((330, -527), (230, -520), (160, -512), (90, -503), (30, -495), (-40, -487), (-86, -478), (-116, -456), (-127, -424)), mix=['traffic', 'yard', 'rail', 'gauntlet']),
    dict(name='Khlong Lot', local='Lotus Canal', mode='line', height=CAUSEWAY, deck='bridge',
         via=L((-127, -424), (-125.5, -370), (-123, -320), (-127, -230), (-130, -150), (-132, -60)), mix=['slide', 'gauntlet', 'combo']),
    dict(name='Floating Market', local='Talat Nam', mode='line', height=CAUSEWAY, deck='bridge',
         via=L((-132, -60), (-133, 20), (-132, 100), (-130, 160), (-124, 220), (-120, 280)), mix=['trains', 'slide', 'gauntlet']),
    dict(name='Flower Market', local='Pak Khlong Talat', mode='line', height=0,
         via=L((-120, 280), (-123, 330), (-135, 410), (-155, 486), (-181, 561), (-206, 633)), mix=['slide', 'yard']),
    dict(name='Lantern Skyway', local='Chao Phraya', mode='line', height=SKY, ramp=250, deck='bridge',
         via=L((-206, 633), *arc((-307.8, 651.5), 90, 109, 225, 9), (-443, 643), (-543, 543), (-643, 443), *arc((-750, 449.8), 80, 45, 0, 5), FIN),
         mix=['slide', 'combo', 'gauntlet', 'slide']),
]


if __name__ == '__main__':
    print(len(citylib.fetch(DIR, 'osm', QUERY)))
