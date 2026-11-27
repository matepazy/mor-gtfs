# Mór helyi autóbusz-menetrendje GTFS-formátumban

## Letöltés

**[GTFS-adatcsomag letöltése (mor-gtfs.zip)](https://github.com/matepazy/mor-gtfs/releases/latest/download/mor-gtfs.zip)** · [Korábbi kiadások](https://github.com/matepazy/mor-gtfs/releases)

A GTFS-adatcsomag a 2025. április 28-tól érvényes móri helyi autóbusz-menetrend közösségi átirata. Az 1-es, 1A, 2-es és 3-as vonal 44 járatát és 39 fel- és leszállóhelyét tartalmazza. Az adatcsomag megőrzi az irányonkénti útvonalakat, az egy járaton belül ismételten érintett megállókat és a Zimmermann iskolát érintő betéréseket. A szolgáltatási naptár 2025. április 28-tól 2027. augusztus 31-ig tart, mindkét napot beleértve.

### MenetrendGO-változat

**[mor-gtfs-menetrendgo.zip](https://github.com/matepazy/mor-gtfs/releases/latest/download/mor-gtfs-menetrendgo.zip)** ugyanezeket a járatokat tartalmazza, de a megállók a MÁVPlusz azonosítóit és neveit használják, így a MenetrendGO a helyi buszokat az élő adatok mellé tudja illeszteni. A közös megállók (például a „Vértes Áruház (Piac)”, amely a MÁVPlusz-ban „Mór, VÉRTES Áruház”) a MÁVPlusz-azonosítót kapják, a csak helyi megállók „Mór, ” előtagot, a vasútállomás megállói pedig a MÁVPlusz „Mór” állomásához tartoznak. A megfeleltetést a `menetrendgo_stops.csv` tartalmazza.

## Licencek

| Mire vonatkozik? | Licenc |
| --- | --- |
| Projektkód és dokumentáció | [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](LICENSE) |
| Megállóhely-adatbázis (`stops.csv` és a GTFS-csomagban található `stops.txt`) | [Open Database License 1.0 (ODbL 1.0)](https://opendatacommons.org/licenses/odbl/1-0/) |

A megállóhely-adatbázis OpenStreetMap-adatokat is tartalmaz. © OpenStreetMap-közreműködők. [Forrásmegjelölés](https://www.openstreetmap.org/copyright)

## Az adatcsomag előállítása

A projekt gyökérkönyvtárában futtasd a `python build_gtfs.py` parancsot. A program a Python szabványos könyvtárát használja, és hálózati kapcsolat nélkül állítja elő a két ZIP-fájlt a `timetable.json`, a `stops.csv` és a `menetrendgo_stops.csv` alapján.

A `timetable.json` a közzétett indulási időpontokat és a megállók első induláshoz viszonyított percértékeit tartalmazza útvonalváltozatonként. A PDF köztes megállónként egyetlen időpontot közöl, ezért a GTFS-ben az érkezési és az indulási idő ott megegyezik. A vonalhálózati térkép sematikus, így az adatcsomag megállósorrendeket tartalmaz, utcaszintű nyomvonalak nélkül.

## Szolgáltatási naptár

- A jelölés nélküli járatok mindennap közlekednek. A munkanapi járatok az általános magyarországi munkarendet követik.
- Az adatcsomag a munkaszüneti napokra és az áthelyezett pihenőnapokra a hétvégi menetrendet alkalmazza. A PDF a „Hétvégén” jelölést használja, és külön ünnepnapi rendet nem ad meg.
- Az iskolai előadási napokon közlekedő járatok az országos tanévrendet és az áthelyezett munkanapokat követik. A szolgáltató által megerősített móri eltérések a `timetable.json` fájl `school_day_overrides` és `school_closure_overrides` mezőiben rögzíthetők. Ezek a mezők jelenleg üresek.
- A 2027-es naptár a törvény szerinti munkaszüneti napokat és a közzétett tanévrendet tartalmazza. A 2027-es munkanap-áthelyezések ellenőrzéséig az általános heti munkarendet követi. Az adatcsomag érvényessége a következő tanév kezdete előtt ér véget.

A naptár forrásai a [2024/25-ös](https://njt.jog.gov.hu/jogszabaly/2024-32-20-0A), a [2025/26-os](https://njt.jog.gov.hu/jogszabaly/2025-27-20-0A) és a [2026/27-es](https://njt.jog.gov.hu/jogszabaly/2026-1-20-9M) tanév rendjéről szóló rendeletek, a [2025-ös](https://njt.jog.gov.hu/jogszabaly/2024-11-20-2X) és a [2026-os](https://njt.jog.gov.hu/jogszabaly/2025-10-20-2X) munkarendről szóló rendeletek, valamint a [december 24-ét munkaszüneti nappá nyilvánító törvény](https://njt.jog.gov.hu/jogszabaly/2026-72-00-00).

## Adatforrások és ellenőrzés

- A feldolgozott PDF megegyezik a szolgáltató honlapján közzétett összvonalas menetrenddel. Mind a 666 felszállásra meghirdetett indulási időpont egyezik a megállóhelyi menetrendekkel. A megállósorrendeket a vonalhálózati térkép alapján is ellenőriztük. [Összvonalas menetrend](https://helyi.morikozlekedes.hu/letoltes/menetrend/osszvonalas-menetrend.pdf) · [Megállóhelyi menetrendek](https://helyi.morikozlekedes.hu/megallohely/) · [Vonalhálózati térkép](https://helyi.morikozlekedes.hu/vonalhalozat.html)
- A `stops.csv` megállóhelyenként feltünteti a koordináták forrását. Térképi adatok alapján becsült helyszínek a vasútállomás és az Akai úti bevásárlóközpont mindkét irányú megállója, a Hammerstein utca városközpont felé eső megállója, az autóbusz-állomás érkezési pontja és a Velegi úti lakótelep végállomása. [Vasútállomási térkép](https://helyi.morikozlekedes.hu/letoltes/terkepek/vasutallomas.pdf) · [Városközponti térkép](https://helyi.morikozlekedes.hu/letoltes/terkepek/varoskozpont.pdf) · [Megállóhelyi tájékoztató](https://helyi.morikozlekedes.hu/megallohely/) · [KTI Volánbusz GTFS](https://gtfs.kti.hu/public-gtfs/volanbusz_gtfs.zip)
- A MobilityData GTFS-ellenőrzőjének 8.0.1-es verziója nem talált hibát. Egy figyelmeztetést jelzett, mert a GTFS-ben nincs külön szerepkör a térképi adatforrás megjelölésére. Az információs jelzések az iskolai szünetekre és arra vonatkoznak, hogy ez az ellenőrzőverzió még nem ismeri az opcionális `licenses.txt` táblát. [MobilityData GTFS Validator](https://github.com/MobilityData/gtfs-validator)
