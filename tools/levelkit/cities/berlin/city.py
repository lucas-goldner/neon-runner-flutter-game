"""BERLIN: Straße des 17. Juni -> Brandenburg Gate -> Unter den Linden ->
Museum Island -> Stadtbahn -> Alexanderplatz.

All coordinates are taken from the OpenStreetMap extract. Models: parts.py.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import balls
import citylib
import parts as m


def berlin_height(tags, area, u, x, z):
    """Berlin's 22 m eaves line ("Traufhöhe"); courtyards and kiosks lower."""
    return 19 + u * 7 if area > 260 else (11 + u * 8 if area > 110 else 5 + u * 5)


CITY = dict(
    roller=balls.ROLLER['berlin'], swinger=balls.SWINGER['berlin'],
    id='berlin', name='Berlin', country='Germany',
    subtitle='Brandenburger Tor → Museumsinsel → Alexanderplatz',
    blurb='Sprint through the Gate, ride the pink pipes over Unter den Linden and light up the TV tower.',
    origin=(52.51577, 13.36980), bbox=(52.5125, 13.3655, 52.5265, 13.4215),
    accent='#FFD400', palette=['#FFD400', '#FF2E9A', '#19E3FF', '#8A4DFF', '#A6FF3D', '#FF5A1F'],
    legs=[
        dict(name='Straße des 17. Juni', mix=['slide'], via=[(52.51577, 13.36980), (52.51622, 13.37692)], prefer=['Straße des 17. Juni'], shield='B2'),
        # straight through the central passage of the gate, across the plaza
        dict(name='Pariser Platz', mix=['yard', 'slide'], mode='line', via=[(52.51622, 13.37692), (52.51628, 13.37770), (52.516419, 13.379838), (52.516547, 13.381757)]),
        # imagined skyway carried by Berlin's pink overground pipes
        dict(name='Rosa Röhren', mix=['trains', 'slide', 'rail'], mode='line', height=8, deck='steel', shield='B5',
             via=[(52.516547, 13.381757), (52.517097, 13.390245)]),
        dict(name='Unter den Linden', mix=['traffic', 'combo', 'slide'], mode='line', height=0, ramp=112, shield='B5',
             via=[(52.517097, 13.390245), (52.517601, 13.398173)]),
        dict(name='Lustgarten', mix=['slide'], via=[(52.51760, 13.39817), (52.51857, 13.40183)], prefer=['Schloßbrücke', 'Schloßplatz'], height=0),
        dict(name='Liebknechtbrücke', mix=['slide'], via=[(52.51857, 13.40183), (52.51919, 13.40324)], prefer=['Schloßplatz', 'Karl-Liebknecht-Straße'], height=8, deck='bridge', ramp=112),
        dict(name='Karl-Liebknecht-Straße', mix=['yard', 'slide', 'combo'], via=[(52.51919, 13.40324), (52.52246, 13.40960)], prefer=['Karl-Liebknecht-Straße'], height=8, deck='concrete', shield='B2'),
        dict(name='Stadtbahn', mix=['trains', 'rail'], mode='rail', via=[(52.522429, 13.409658), (52.520030, 13.413512)], prefer=['Berliner Stadtbahn'], height=8, deck='brick_arch', shield='S7'),
        # over Grunerstraße, then a wide left-hander back towards the tower
        dict(name='Alexanderplatz', mix=['slide'], mode='line', height=10, deck='concrete', ramp=90,
             via=[(52.52003, 13.41351), (52.51998, 13.41385), (52.52017, 13.41460), (52.52043, 13.41505), (52.52068, 13.41517),
                  (52.52090, 13.41508), (52.521050, 13.414794), (52.521144, 13.414439), (52.521165, 13.414159), (52.521155, 13.413849)]),
    ],
    finale=dict(name='Fernsehturm', callout='FERNSEHTURM IGNITED!', hud_title='BERLIN IGNITED',
                colors=['#FF2E9A', '#FFD400', '#19E3FF', '#8A4DFF', '#A6FF3D', '#FF5A1F']),
    landmarks=[
        # the first five show up on the level card
        dict(id='gate', name='Brandenburger Tor', along=(52.51628, 13.37770), parts=m.brandenburg_gate()),
        dict(id='reichstag', name='Reichstag', at=(52.51859, 13.37610), yaw=-90, parts=m.reichstag()),
        dict(id='dom', name='Berliner Dom', at=(52.51910, 13.40108), yaw=-60, parts=m.dom()),
        dict(id='fernsehturm', name='Fernsehturm', at=(52.52082, 13.40942), scale=.54, parts=m.fernsehturm()),
        dict(id='weltzeituhr', name='Weltzeituhr', at=(52.52116, 13.41330), scale=2.4, parts=m.world_clock()),
        # street dressing: balloon chain ("Lichtgrenze") and lit lime trees
        dict(id='balloons_a', name='Lichterkette', label=False, keep_buildings=True, along=166, parts=m.light_balloons(288)),
        dict(id='balloons_b', name='Lichterkette', label=False, keep_buildings=True, along=457, parts=m.light_balloons(80)),
        dict(id='limes_a', name='Lindenallee', label=False, keep_buildings=True, along=722, parts=m.lime_avenue(112)),
        dict(id='limes_b', name='Lindenallee', label=False, keep_buildings=True, along=1092, parts=m.lime_avenue(528, step=24, x=13.4, posters=False)),
        dict(id='limes_c', name='Lindenallee', label=False, keep_buildings=True, along=1644, parts=m.lime_avenue(496)),
        dict(id='wall', name='Mauerkunst', along=(52.51614, 13.37560), parts=m.wall_art()),
        dict(id='pipes', name='Rosa Röhren', along=1117, on_deck=True, parts=m.pink_pipes(420, 8.0)),
        dict(id='bear', name='Techno-Bär', along=(52.51701, 13.38883), yaw=195, offset=(-22, 0), scale=1.7, parts=m.techno_bear()),
        dict(id='hedwig', name='Hedwigskathedrale', at=(52.51574, 13.39489), yaw=-147, parts=m.hedwig()),
        dict(id='wache', name='Neue Wache', at=(52.51789, 13.39554), yaw=6, parts=m.neue_wache()),
        dict(id='schlossbruecke', name='Schloßbrücke', along=(52.51762, 13.39854), parts=m.schloss_bridge()),
        dict(id='altes_museum', name='Altes Museum', at=(52.51908, 13.39916), yaw=32, parts=m.altes_museum()),
        dict(id='schloss', name='Berliner Schloss', at=(52.51680, 13.40070), yaw=-54, keep_buildings=True, parts=m.schloss_dome()),
        dict(id='marienkirche', name='Marienkirche', at=(52.52055, 13.40722), yaw=-86, parts=m.marienkirche()),
        dict(id='rathaus', name='Rotes Rathaus', at=(52.51828, 13.40855), yaw=-141, parts=m.rotes_rathaus()),
        dict(id='bahnhof', name='Bahnhof Alexanderplatz', along=(52.52149, 13.41124), on_deck=True, parts=m.station_hall()),
        dict(id='haus_des_lehrers', name='Haus des Lehrers', at=(52.52123, 13.41634), yaw=-53, parts=m.haus_mosaic()),
    ],
    vehicles=[
        dict(type='Zweitakter', size=[1.6, 1.45, 3.7], weight=3, parts=m.zweitakter()),
        dict(type='Taxi', size=[1.9, 1.7, 4.75], weight=3, parts=m.taxi()),
        dict(type='Doppeldecker', size=[2.5, 3.95, 10.1], weight=2, parts=m.doppeldecker()),
        dict(type='Soundwagen', size=[2.5, 4.0, 8.7], weight=1, parts=m.soundwagen()),
        dict(type='Imbisswagen', size=[2.2, 3.6, 5.4], weight=1, parts=m.imbisswagen()),
    ],
    carriage=dict(type='U-Bahn', length=13, height=3.2, parts=m.ubahn(13.0, 3.2)),
    signs=['TECHNO', 'CURRYWURST', 'SPÄTI', 'KREUZBERG', 'DÖNER', 'NEUKÖLLN', 'BASS', 'KIEZ', 'TANZEN!', 'WEDDING',
           '24 STUNDEN', 'ICK LIEB DIR', 'NACHTSCHICHT', 'DIS JEHT', 'MOABIT', 'GRÜNE WELLE'],
    road_signs=[
        dict(at=(52.51598, 13.37330), title='MITTE', sub=['↑ Brandenburger Tor', '← Reichstag'], shield='B2'),
        dict(at=(52.51650, 13.38080), title='UNTER DEN LINDEN', sub=['↑ Museumsinsel', '→ Friedrichstraße'], shield='B5'),
        dict(at=(52.51732, 13.39390), title='MUSEUMSINSEL', sub=['↑ Berliner Dom', '→ Bebelplatz'], shield='B5'),
        dict(at=(52.51790, 13.40010), title='ALEXANDERPLATZ', sub=['↑ Fernsehturm', '→ Nikolaiviertel'], shield='B2'),
    ],
    theme=dict(deck='brick_arch', facade=dict(tower='#8E9FB4', mid='#B7A78F', low='#A8917A'), window='#FFD28A', tree='#4C8A55',
               sign_spacing=10, ped_rails=True),
    # open lawns in real life: Platz der Republik and the Lustgarten (cathedral, museum); the
    # circles in between open the view from the start across to the Reichstag
    tree_clear=[((52.51860, 13.37350), 110), ((52.51885, 13.39890), 75),
                ((52.51628, 13.37083), 55), ((52.51651, 13.37187), 70), ((52.51673, 13.37371), 75), ((52.51682, 13.37511), 75),
                ((52.51778, 13.37445), 68)],
    skip_buildings=[25777561, 120608711, 120608720],  # memorial precinct beside the start
    default_height=berlin_height, seed=941, max_buildings=2000, skyline_min=22,
)
if __name__ == '__main__':
    citylib.run(CITY, __file__)
