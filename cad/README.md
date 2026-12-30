# Obudowy do wklejania modułów LED

**Do próby na stole drukuj nowe [ramki O i A](prototype/README.md).** Modele z katalogu stl/800 nie mają oparcia płytek, przegród ani pokrywy.

[Deski i przekroje w PDF](Colormama-deski-A3.pdf) • [Symulacja](https://colormama.studio-colorbox.com/) • [Pozostałe rysunki DXF i szablony 1:1](../simulation/output/)

Katalogi STL noszą szerokość napisu w mm. Każdy zawiera dziewięć plików. Drukuj po jednej sztuce każdego pliku z wybranego katalogu, płaską stroną na stole. Oznaczenia liter biegną od lewej na widoku frontowym. Po przyłożeniu do tyłu deski litery widać w odbiciu lustrzanym. Model FreeCAD pokazuje drukowane części od strony styku z deską. Nie odwracaj STL w slicerze.

| Napis | Deska | C1 | O2 | L3 | O4 | R5 | M6 | A7 | M8 | A9 | Razem |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 700 | 800 × 180 | 13 | 16 | 8 | 16 | 17 | 21 | 14 | 21 | 14 | 140 |
| 800 | 900 × 190 | 15 | 18 | 10 | 18 | 18 | 24 | 16 | 24 | 16 | 159 |
| 1100 | 1200 × 220 | 20 | 26 | 13 | 26 | 27 | 35 | 23 | 35 | 23 | 228 |

Liczby dotyczą okrągłych płytek 5050, bez dodatkowej poświaty. Wartość Ø10 mm jest założeniem. Otwory Ø10,5 mm są przelotowe, bez oporowego stopnia. Płytkę ustal na płaskiej podkładce od strony lutów i przyklej punktowo na obwodzie po próbie. Wkładka 1100 ma głębszy otwór, więc przed klejeniem sprawdź dostęp do padów i wiązkę światła. Przy osadzeniu przy froncie wkładki wyprowadź przewody przed wklejeniem.

1. Wydrukuj stl/gauge.stl w docelowym materiale. Od strony półokrągłego nacięcia otwory mają Ø10,1 / 10,3 / 10,5 / 10,7 mm. Sprawdź swobodę wkładania oraz luz na klej.
2. Przetestuj jeden moduł O2 na próbce dębu. Propozycja to nieprzezroczysty PETG, dąb po szlifie 25 mm, mleczna żywica 2,5 mm równo z frontem. Dobierz pigment na próbce w zależności od kontrastu. Zamknięte wyspy trzeba ustalić podczas zalewania. Sprawdź podparcie wysp po utwardzeniu przed montażem.
3. Dla 700 i 800 obudowa ma dno 2 mm, wysokość całkowitą 7,6 mm, rant nominalnie 1,6 mm. Dla 1100 kołnierz ma 2 mm, a wkładka 10 mm ponad kołnierzem. Przy uszczelce 0,6 mm wchodzi w drewno na około 9,4 mm. Sprawdź promienie narożników wynikające z frezu i pasowanie przed frezowaniem deski.
4. Między rant a drewno daj nieprzezroczystą uszczelkę. Otwory Ø3,4 mm w uszkach są przelotowe, bez pogłębienia. Przymierz wkręty z płaskim spodem łba do wydruku. Głębokość wiercenia dobierz do długości wkrętu, grubości uszka i lokalnej grubości drewna.

## Odtworzenie

prepare.py odczytuje DXF z projektu i zapisuje profiles.json. Potrzebuje ezdxf oraz shapely. W tym samym katalogu uruchom colormama.py oraz gauge.py w FreeCADCmd. Pracuj w kopii bez otwartych dokumentów o tych samych nazwach. preview.sh tworzy rendery przez OpenSCAD i xvfb-run. drawing.py tworzy rysunki przez ezdxf, cairosvg i pdfunite. Rysunki i symulacja nie aktualizują się automatycznie po zmianie parametrów 3D.
