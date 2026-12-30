# Ramki próbne O i A (napis 80 cm)

Zestaw do próby na stole, bez deski. Zastępuje modele `cad/stl/800/O2.stl` i `A7.stl`. Pozostałych liter jeszcze nie drukuj.

![Zestaw](Zestaw.png)

## Co wydrukować

Wymiary gniazd wybrano na wydrukowanych próbnikach z PETG. W ramce A z gniazdami 9,7 × 1,8 mm płytki #1797 siedziały równo z tyłem albo krzywo, więc na [próbniku głębokości](stl/Probnik-glebokosc.stl) (`gauge_depth.py`) wybrano 9,8 × 2,8 mm. Rozmiar złącza sprawdził pierwszy [próbnik](stl/Probnik.stl) (`gauge.py`). Złącze #411 wchodzi w 10,2 mm z luzem, więc w pokrywach jest 10,1 mm. Zmienia się je w `frames.py` (`SOCKET`, `POCKET`, `PLUG`).

| Część | O | A | Materiał |
| --- | --- | --- | --- |
| Ramka na diody | [O2-Ramka](stl/O2-Ramka.stl) | [A7-Ramka](stl/A7-Ramka.stl) | nieprzezroczysty, najlepiej ciemny |
| Pokrywa | [O2-Pokrywa](stl/O2-Pokrywa.stl) | [A7-Pokrywa](stl/A7-Pokrywa.stl) | nieprzezroczysty |
| Atrapa deski | [O2-Atrapa](stl/O2-Atrapa.stl) | [A7-Atrapa](stl/A7-Atrapa.stl) | nieprzezroczysty, jasny jak drewno |
| Mleczna płytka | [O2-Mleczna](stl/O2-Mleczna.stl) | [A7-Mleczna](stl/A7-Mleczna.stl) | biały lub naturalny |

Każda część po jednej sztuce, bez podpór, w położeniu z pliku. Warstwa 0,2 mm. Nie odwracaj i nie skaluj. Największa ma 91,6 × 120,6 mm.

## Składanie

1. Wciśnij płytki od tyłu ramki. Dioda patrzy w stronę deski, płytka opiera się na czterech ząbkach. Obróć ją tak, żeby strzałka na ramce szła od Din do Dout. Kropka oznacza pierwszą diodę. Przyklej punktowo na brzegu dopiero po teście.
2. Lutuj od tyłu według arkusza 1:1: [O2](O2-lutowanie-A4.pdf), [A7](A7-lutowanie-A4.pdf). Wszystkie litery i układ całego napisu: [COLORMAMA](COLORMAMA-lutowanie-A4.pdf). To samo do oglądania na ekranie: [uklad-diod.html](uklad-diod.html), kopia [artefaktu](https://claude.ai/artifact/1EhPjGX3i4NMdusTaGV9dQ); tworzy ją `python layout_page.py layout_page.html uklad-diod.html`. Oba rzędy pól (Din i Dout) są odsłonięte, a między gniazdami jest kanalik na trzy przewody. Pola pobiel przed włożeniem płytki, żeby krócej grzać przy plastiku. Kolejność diod jest nowa i pochodzi z [order-800.csv](order-800.csv), a nie z `simulation/output/800-LED.csv`.
3. Wsuń od zewnątrz pokrywy złącze XH 3-pin (sekcja „Złącza między literami”). W O drugie złącze to wyjście do następnej litery.
4. Złóż pokrywę, ramkę, ciemną uszczelkę 0,6 mm i atrapę. Skręć dwiema śrubami M3 × 25 z nakrętkami. Mleczną płytkę połóż na stopniu od frontu.

## Złącza między literami

Litery łączy się szeregowo prostymi złączami z pinami (#411 z magazynu, 3 piny, kształt i rozmiar JST XH, 9,92 × 5,9 mm). Każda ma w pokrywie wejście, a C1, O2, O4, M6 i M8 także wyjście. L3, R5, A7 i A9 kończą swoje wyjścia sterownika, więc drugiego gniazda nie mają. Przy gniazdach są napisy IN (wejście) i OUT (wyjście). Między literami idzie kabel z wtykiem na obu końcach, plus do plusa. Litery rozłącza się od tyłu, bez zdejmowania ramek z deski.

1. Gniazdo w pokrywie ma 10,1 × 6,09 mm, trochę ciaśniejsze niż sprawdzone na próbniku 10,2 × 6,19 mm.
2. Wytnij nożykiem cienką błonkę na dnie gniazda. Skróć piny do ok. 2 mm, przylutuj przewody i przełóż je przez otwór 8 × 3 mm do środka pokrywy. Wycięcia w ściance złącza ustaw po stronie wytłoczonej kreski. Pin przy znaku plus to 5 V, środkowy to dane, ostatni to GND.
3. Dosuń złącze do dna i zalej otwór z przewodami od środka klejem. Przy wyciąganiu wtyku trzyma je tylko klej.
4. Plus i minus złącza wyjściowego połącz wprost z pinami wejścia, a dane z OUT ostatniej diody. Prąd następnych liter nie płynie wtedy przez płytki diod.

Cały napis to 14 złączy z pinami, 14 wtyków i 42 zaciski: 4 kable od sterownika i 5 kabli między literami. Według karty JST styk wytrzymuje 3 A przy przewodzie AWG 22 (0,33 mm²). Najdłuższa grupa COL to 43 diody, czyli do ok. 2,6 A przy 60 mA na diodę. Złącza wystają ok. 8 mm za pokrywę, a z zagiętym przewodem napis potrzebuje ok. 30 mm od tyłu deski do ściany.

## Wymiary

- Ramka ma 8,2 mm, pokrywa 7 mm. Razem 15,2 mm za deską, plus uszczelka.
- Od diody do mlecznej płytki jest ok. 26,9 mm przy desce 25 mm.
- Obrys i otwory na wkręty są takie same jak w starych modelach, więc odstępy między literami się nie zmieniają.
- Kanał światła powtarza kształt wycięcia z zapasem 0,8 mm na stronę. Drewno między kreskami i zamknięte środki mają pełne oparcie w ramce.
- Gniazda mają Ø9,8 mm i 2,8 mm głębokości (wybrane na próbniku), a pierwsze 0,4 mm wlotu jest o 0,6 mm szersze. Płytki przyklej od tyłu kropką kleju.
- Pola lutownicze leżą ok. 1,6 mm poniżej tyłu ramki, na dnie kanalików. Między sąsiednimi płytkami przewód ma 6–12 mm. Nad nimi pokrywa zostawia 5 mm.
- Położenie pól odczytano ze zdjęcia #1797 w HobbyLab Hub.
- Płytka ma w pomiarze od 8,9 do 9,12 mm między ścięciami, po skosie ok. 9,5 mm. Grubość PCB 1,2 mm to założenie.

Atrapa ma cienkie żebra trzymające zamknięty środek litery. Leżą przy ramce, między diodami, i mogą dać lekki cień, którego w desce nie będzie.

## DXF do sklejki 12 mm, frez Ø4 mm (aktualne)

[COLORMAMA-sklejka-fi4-FRONT.dxf](cnc/sklejka/COLORMAMA-sklejka-fi4-FRONT.dxf): frezowanie od frontu, napis czytelny, X0 Y0 to środek napisu. Napis 799 × 84 mm, równy rant ok. 60 mm, całość 920 × 205 mm.

1. `LITERY` bez `SRODKI`: kieszeń 9 mm.
2. `NA_WYLOT`: kieszeń od 9 mm na wylot. Pomija mostki 6 × 3 mm, które przy tylnej stronie trzymają 8 środków.
3. `OBRYS`: na wylot, na zewnątrz linii, na końcu.

`NIE_FREZOWAC` to opis i punkt zerowy. Żywica 2–3 mm od frontu, po związaniu mostki odcina się od tyłu. Otwory na wkręty 3 × 25 wierć od tyłu przez uszka ramek, Ø2 na 8 mm. Wkręt wchodzi na 9,8 mm, dłuższych nie używaj.

`python3 cnc_front.py` tworzy plik, `python3 check_front.py stl cnc/sklejka/podglad.png rysunek-sklejka.json` sprawdza go i tworzy podgląd oraz dane strony frezowania.

[Model pasowania](pasowanie/index.html) pokazuje tę sklejkę z nałożonymi wydrukowanymi literami, `python3 fit_page.py V7_DIR V5_DIR` tworzy jego dane i mierzy pasowanie (otwierać przez `python3 -m http.server`).

Pliki `TYL` w tym folderze (`cnc_plywood.py`, `check_plywood.py`) są do frezowania od tyłu i nie pasują do tego sposobu zalewania.

![Podgląd](cnc/sklejka/podglad.png)

## DXF do deski 25 mm (poprzednia wersja)

Litery na wylot w desce 25 mm, zgodne z ramkami. Milimetry, skala 1:1, X0 Y0 to środek napisu.

- [FRONT](cnc/COLORMAMA-800-FRONT.dxf): frezowanie od frontu, napis czytelny. Bez otworów na wkręty.
- [TYL](cnc/COLORMAMA-800-TYL.dxf): frezowanie od tyłu, napis w lustrze, z otworami pilotującymi. Użyj jednego z plików, nie obu.

Warstwy: `LITERY` (frez wewnątrz linii), `SRODKI` (frez na zewnątrz linii, kawałek zachowaj), `WKRETY` (Ø2, głębokość 10 mm, tylko w TYL), `NIE_FREZOWAC` (obrys deski, punkt zerowy, opis). Kontury są gotowym kształtem bez korekty promienia, korektę włącz raz w CAM. Narożniki są przygotowane pod frez do Ø4 mm. Większy zostawi w nich więcej drewna.

`python3 cnc.py` tworzy pliki, `python3 check_cnc.py stl` porównuje je z ramkami do druku. Nie frezuj deski przed udaną próbą ramek.

![Podgląd](cnc/podglad.png)

## Odtworzenie

```sh
pip install cadquery ezdxf shapely trimesh manifold3d cairosvg
python3 frames.py        # STL, z --step także STEP
python3 check.py         # luzy, szczelność siatek, kolizje, oparcie płytek
python3 wiring.py        # arkusze do lutowania
python3 partdown.py DIR  # edytowalny model 3D (Partdown), ta sama geometria co STL
python3 covers.py  # tymczasowe przesłony z przezroczystego PETG, stl/*-Przeslona.stl
python3 partdown.py DIR --board  # cały napis wycięty w desce 25 mm, żywica 2,5 mm, ramki z tyłu
sh preview.sh            # rendery, wymaga OpenSCAD i xvfb-run
```

Zestaw można oglądać i komentować w artefakcie 3D Builds. Zmiany wymiarów zrobione tam trzeba przenieść do stałych w `frames.py` i wygenerować pliki ponownie.

`frames.py` przyjmuje nazwy liter, np. `python3 frames.py M6`. Pliki STEP mają łącznie ok. 75 MB, dlatego nie ma ich w repo. Sprawdzono tylko geometrię. Nic nie było jeszcze drukowane.
