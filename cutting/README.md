# Obróbka frontu Colormama

Wybierz folder według szerokości **napisu**, następnie jeden DXF. Skala 1:1, milimetry, płaszczyzna XY, widok od frontu. Umowny punkt (0,0) jest lewym dolnym rogiem deski. Odstęp z obu stron to 50 mm. Przy naturalnej krawędzi wyznacz bazę na rzeczywistym materiale. Nie rozciągaj konturów do obrysu deski.

| Napis | Deska | Środek napisu X, Y |
|---|---|---|
| 700 | 800 × 180 | 400, 90 |
| 800 | 900 × 190 | 450, 95 |
| 1100 | 1200 × 220 | 600, 110 |

Każdy DXF to geometria gotowego otworu na jednej warstwie CUT. Zawiera 9 konturów zewnętrznych oraz 8 wysp. Brak ramki deski, wymiarowania, otworów uszek i gniazd LED. Obrysy zewnętrzne biegną zgodnie z ruchem wskazówek zegara, wewnętrzne przeciwnie. W CAM sprawdź stronę kompensacji na podglądzie usuwanego materiału.

| Plik | Przeznaczenie | Zmiana |
|---|---|---|
| CNC-D3 | Frez Ø3 mm | Wyokrąglenie trudno dostępnych narożników promieniem 1,65 mm |
| CNC-D4 | Frez Ø4 mm | Analogicznie, promień 2,15 mm |
| laser | Laser lub wzorzec do pilnika | Oryginalny kontur wektorowy bez korekty szerokości szczeliny |
| pilnik-A4 | Wzornik 1:1, 9 stron, od frontu | Druk w 100%, sprawdź podziałkę 100 mm |

## Ustawienie CAM

- Wycinaj tylko wnętrza kresek. Użyj kieszeni z wyspami albo obróbki konturów od strony odpadu. Włącz kompensację promienia rzeczywistego narzędzia **raz**, w CAM. Plik nie zawiera toru osi frezu. Przy konturowaniu zewnętrzny obrys litery obrabiaj od środka, a wyspę od zewnątrz.
- Zamknięte środki to po jednym w O2, O4, M6, A7, M8, A9 i dwa w R5. Przy cięciu na wylot uwolnią się. Zaplanuj w CAM mostki do mocowanego odpadu lub pozostaw cienkie dno do ostatniej operacji. Przy kieszeni usuwającej cały odpad zapewnij osobne mocowanie wysp. Przed uwolnieniem zaznacz stronę i orientację każdego środka, przygotuj szablon do ponownego ustawienia w żywicy. Mostki, wejścia i głębokości zależą od mocowania i maszyny.
- Przed pracą na dębie 25 mm potwierdź roboczy zasięg narzędzia, średnicę chwytu i kolizje oprawki w CAM. Dla lasera wykonaj test przecięcia próbki tej samej grubości i zmierz szczelinę. Przy braku pełnego, czystego przecięcia rozważ laser do wykonania szablonu. Plik laserowy nie potwierdza możliwości przecięcia tej deski.
- Warianty CNC pozostawiają lokalnie do około 1,39 mm (Ø3) lub 1,81 mm (Ø4) względem ostrego pierwowzoru. To maksymalna różnica konturów przy ostrym narożniku. Nie odejmuj tej wartości od całej litery. Brak podcięć poza logo. Zachowano obrys bazowy jako granicę ręcznych poprawek.
- Dla 700/800 frezowanie nie zasłania kwadratów LED 5 × 5 mm w rzucie. Dla 1100 czerwone zaznaczenia na mapach wskazują przecięcie z nominalnym modelem wkładki. Cyfry 3 lub 4 oznaczają średnice frezów. Wykończ te miejsca do czarnej linii przed zalaniem i sprawdź fizycznie również pozostałe krawędzie. Zielone kółka wskazują poprawki estetyczne. Mapa pomija śladowe różnice poniżej 0,015 mm² na obszar.

## Odtworzenie i kontrola

Z katalogu głównego repo uruchom `python3 cutting/generate.py` z ezdxf, Shapely 2.1 lub nowszym, CairoSVG i pdfunite. Źródłem jest warstwa LETTER z simulation/output. Każdy obszar napisu zmniejszamy o promień frezu powiększony o 0,15 mm, po czym rozszerzamy o tę samą odległość. To zapas promienia w narożnikach. W DXF zachowano łuki przez parametr bulge zamkniętych LWPOLYLINE. Po eksporcie skrypt odczytuje geometrię, kontroluje kontury i wyspy, symuluje ponowne przejście okręgu frezu oraz porównuje pozycje LED i profil wkładki. Weryfikacja dotyczy geometrii 2D. Nie wykonano próby na maszynie.
