# Colormama — przekazanie projektu

Projekt Piotra i współpracownika. Zaczynaj od tego pliku oraz [instrukcji cięcia](cutting/README.md). Repo jest prywatne. [Publiczna symulacja](https://colormama.studio-colorbox.com/) pokazuje trzy warianty. Rozmawiamy po polsku, nazwy w kodzie i commity po angielsku.

## Co robimy

Szyld na stoisko z biżuterią, oglądany w półświetle. Satynowy jasny dąb z naturalną krawędzią. Frezowane na wylot litery COLORMAMA z mleczną żywicą na równi z frontem. Kolorowe światło ma rysować kolejne kreski. Z tyłu oddzielnie demontowane moduły, ESP32, zasilacz i jeden przewód wychodzący z szyldu. Tylna poświata jest opcjonalna. Wersja warsztatowa to napis bez jaszczurki. Oryginał z jaszczurką jest w archiwalnym podglądzie.

| Napis | Deska po szlifie | Pchełki | Mocowanie | Min. przerwa między obudowami |
| --- | --- | ---: | --- | ---: |
| 700 mm | 800 × 180 × 25 mm | 140 | nakładane | 1,32 mm |
| 800 mm | 900 × 190 × 25 mm | 159 | nakładane | 2,65 mm |
| 1100 mm | 1200 × 220 × 25 mm | 228 | wsuwane | 6,64 mm |

800 mm to rekomendacja robocza. Ostateczny wybór rozmiaru do potwierdzenia z Piotrem przed cięciem. 25 mm dębu i 2,5 mm żywicy po szlifie to propozycje do próby. Światło rozproszone w symulatorze jest poglądowe. Podstawą projektu są okrągłe moduły WS2812B 5050, w tym rozważany BTF-LIGHTING B088K6C7TJ. Nie ma potwierdzonego pomiaru partii. Nie wykorzystuj do zakupów liczby 243 z wczesnej symulacji taśmy 144 LED/m.

## Geometria i pliki

- [Rysunek A3](cad/Colormama-deski-A3.pdf) i [rekonstrukcja logo](vector/Colormama-600mm.svg). Numeracja C1 O2 L3 O4 R5 M6 A7 M8 A9 od lewej z przodu. Wszystkie wymiary w mm. Początek DXF i CSV to lewy dolny narożnik nominalnej deski od frontu, X w prawo, Y do góry. Nie centruj automatycznie po imporcie.
- [Cięcie frontu](cutting/) zawiera osobne pliki CNC Ø3, CNC Ø4 i laser dla każdej szerokości. Piotr akceptuje ręczne wyostrzenie pilnikiem. [Szablony montażowe](simulation/output/) A4 pokazują tył, a mapy pilnika pokazują przód. Wielowarstwowe pliki montażowe zawierają także elementy wydruków i PCB. Do CAM użyj wyłącznie odpowiedniego pliku cięcia.
- [Modele](cad/README.md) mają po dwa uszka Ø3,4 mm (średnica otworu). Gniazda przelotowe Ø10,5 mm pod płytkę około Ø10 mm. Najpierw próbnik [gauge.stl](cad/stl/gauge.stl). Wersje 700/800 mają rant 1,6 mm, obudowę 7,6 mm, ciemną uszczelkę. Wersja 1100 ma wkładkę 10 mm od kołnierza, nominalny luz 0,3 mm na bok. Sprawdź kolizje narożników na mapie. Zrób próbę fizyczną przed produkcją.
- [Symulacja](simulation/README.md) i pliki CSV podają kolejność diod lokalnie w każdej literze. Ostateczną kolejność DIN → DOUT zapisz po montażu. Dane CAD powstają z warstw montażowych. Jeśli zmieniasz bazowy znak lub skalę, sprawdź ponownie wycięcia, wyspy, gniazda, uszka, CSV, szablony i zgodność z modelem FreeCAD. Nie skaluj gotowego STL, bo zmienią się otwory.
- [Źródła strony](simulation/template.html), [wersja do publikacji](web/public/index.html). Zmiany w repo nie wdrażają się automatycznie. Jeśli zmieniasz tylko produkcyjne DXF, pozostaw bazowe modele i stronę bez zmian. Współpracuj przez issue i oddzielną gałąź od develop, podaj numer w commicie. Nie publikuj plików ani nie zmieniaj dostępu bez zgody Piotra.

## Co pozostaje do sprawdzenia

1. Potwierdzić rozmiar, rzeczywiste narzędzie i materiał. Wyciąć próbę A oraz O. Sprawdzić mostki, ostre narożniki, osadzenie środka i dopasowanie obudowy.
2. Przymierzyć PCB z lutami. Na próbce sprawdzić pigment, widoczność punktów, przenikanie światła, szlif i trwałość wysp. Żywica potrzebuje podparcia podczas zalewania. Konstrukcja mocowania środków nie jest zatwierdzona.
3. Po pomiarze poboru prądu opracować zasilanie i zabezpieczenia, prowadzenie przewodów, odprowadzanie ciepła oraz obudowę elektroniki. Projekt nie zawiera gotowego schematu ani firmware ESP32. Nie dobierać zasilacza na podstawie dawnego obrysu w wizualizacji.
