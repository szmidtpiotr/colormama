# P303 – tunel światła i forma pierścieniowa

![Dwa wkłady](Porownanie.png)

Rysunek porównuje dwa sposoby montażu jednego pierścienia. Z lewej wspólny tunel jak w literze O, z prawej odseparowane sektory. Wymienia się sam wkład. Nowa podstawa i komory P303 współpracują z odlewami pierścieniowymi. Nie mieszaj ich z wcześniejszym zestawem do pełnych krążków.

## Co wydrukować

1. Na próbę dla napisu 70 lub 80 cm wybierz z folderu stl pliki Forma-P303, Baza-P303, Komora-26_5, Rdzen-26_5 i Sektory-26_5. Do symulacji mniejszej odległości od diod dla napisu 110 cm dodaj komplet Komora, Rdzen i Sektory z oznaczeniem 12_5. Wszystko po jednej sztuce. Drukuj w orientacji STL. Przegrody i rdzenie leżą powierzchnią od strony żywicy na stole. Kolory na podglądzie są umowne. Zalecany materiał obudów to nieprzezroczysty matowy filament.
2. Ustaw formę na poziomej powierzchni. Wymiary 142 × 60 × 5,5 mm. Grubości 1,5 / 2,5 / 3,5 mm, objętości 1,60 / 2,67 / 3,76 ml. Suma około 8,02 ml bez strat. Podstawa odlewu Ø39/13,2 mm, pochylenie boków 3°. Sprawdź szczelność, zgodność rozdzielacza i demontaż na próbie. Wypełnij trzy komory tą samą mieszanką. Zmierz grubości po wyjęciu. Do testu używaj utwardzonego krążka, elektronikę trzymaj osobno.
3. Nałóż PCB Ø30/15 mm na kołnierz Ø14,4 mm. Ułóż luty nad rowkiem 10 × 3,6 mm. Płytka ma leżeć płasko. Sprawdź rozkład lutów i ewentualne wystające elementy. Wsuń trzpień wkładu w środek podstawy. Załóż komorę tej samej wysokości. Przy ośmiu sektorach obróć wkład tak, aby ścianki trafiły w połowie między diodami. Nie wciskaj na siłę.
4. Połóż próbkę na rancie. Zaczynaj od pełnego środka i pierścienia 2,5 mm. Zobacz biegnący punkt oraz biel. Wymień rdzeń na sektory bez zmiany odlewu, ustawień ani dystansu. Potem porównaj grubości. Program ESP32 w katalogu wyżej obsługuje te tryby.

## Granice odwzorowania

Przy zmierzonej wysokości PCB z diodami 3 mm dolna powierzchnia żywicy leży 12,5 lub 26,5 mm nad diodami. Otwór Ø36 i środek Ø12 tworzą wspólny tunel szerokości 12 mm. Środki LED na Ø24, co 45° dają 9,18 mm między sąsiadami w linii prostej. W szyldzie minimalny rozstaw wynosi 12 mm. Test porównuje żywicę i sposób separacji. Potwierdź wynik na literze przed zalaniem całej deski.

Każda przegroda ma 1,2 mm grubości. Zaczyna się 0,3 mm nad płaszczyzną LED. Pozostawiono luz do ściany komory i ciągłą żywicę, więc rozmycie pomiędzy sektorami jest nadal możliwe. Model zakłada osiem równomiernie rozłożonych diod 5 × 5 mm i wycentrowaną płytkę. Zmierzone w CAD odstępy nie obejmują tolerancji wykonania. Modele generuje p303.py w FreeCADCmd. Podgląd w działającym FreeCAD z dodatkiem MCP tworzy preview.py.
