# Symulacja montażu Colormama

Otwórz [Colormama-symulacja.html](output/Colormama-symulacja.html) po pobraniu. Strona działa offline. [Film porównawczy](output/Colormama-porownanie.mp4) pokazuje wszystkie wersje w tej samej skali.

| Napis | Deska | Moduły | Najmniejszy odstęp między obudowami |
|---|---|---:|---:|
| 110 cm | 120 × 22 × 2,5 cm | 228 | 6,64 mm |
| 70 cm | 80 × 18 × 2,5 cm | 140 | 1,32 mm |
| 80 cm | 90 × 19 × 2,5 cm | 159 | 2,65 mm |

Wersja 110 cm zachowuje środki wcześniejszych gniazd. Wkładka ma luz boczny 0,3 mm. Mniejsze napisy mają komory za deską. Wewnętrzny brzeg rantu odsunięto o 2,4 mm od zewnętrznego konturu każdej litery, zewnętrzny o 4 mm. Zamknięte wyspy pozostają drewniane. Wspólna komora wewnątrz jednej litery może rozmyć rysowanie sąsiednich kresek. Rant powinien być nieprzezroczysty i dociskać ciemną uszczelkę. Próba na O i M pozwoli sprawdzić szczelność i kontrast.

Model zakłada płytki Ø10 mm z diodami 5050, gniazda Ø10,5 mm, minimalny rozstaw 12 mm. Przed produkcją zmierz zakupiony moduł z lutami. Dwa uszka na literę mają po 13 mm średnicy i otwór 3,4 mm. Symulacja sprawdza rzuty 2D i nie uwzględnia kabli, łbów wkrętów, odkształcenia druku, wysp po frezowaniu ani rozpraszania w rzeczywistej żywicy. Docelowy kształt naturalnej krawędzi trzeba sprawdzić na konkretnej desce.

## Pliki montażowe

PDF przedstawia tył, 9 stron A4 na wariant. Drukuj w 100% i sprawdź odcinek 100 mm. DXF i CSV mają osie od lewego dolnego rogu deski widzianej od frontu, w mm. Przy pracy od tyłu odbij X względem środka deski tylko raz. Numery diod są lokalne dla litery, w kolejności symulacji.

W DXF warstwa BOARD to nominalny prostokąt deski, LETTER to logo, FLANGE to obrys kołnierza z uszkami, CHAMBER to wnętrze komory, INSERT to wkładka dużej wersji, SOCKET to gniazda, MOUNT to otwory w uszkach. To rysunki koncepcyjne. Nie frezuj wszystkich warstw w drewnie.

## Odtworzenie

Z tego katalogu w osobnym środowisku z numpy, ezdxf, shapely, opencv-contrib-python-headless, cairosvg, Playwright z Chromium, pdfunite i FFmpeg uruchom kolejno poniższe polecenia. Generator położeń może zwrócić inne wyniki w zależności od wersji bibliotek.

```sh
python3 refine.py
python3 verify.py
python3 pack.py
python3 templates.py
python3 test.py
python3 movie.py
```
