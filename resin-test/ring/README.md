# Test rozmycia na pierścieniu 8 LED

[HobbyLab 417](https://hobbylab.studio-colorbox.com/hub/#/part/417) opisuje 8 × WS2812B 5050, 5 V. Przed drukiem podstawy sprawdź średnicę i położenie lutów. Karta magazynowa nie zawiera wymiarów.

![Widok zestawu](Podglad.png)

1. Wydrukuj Forma-3x48.stl płasko, dnem na stole. Ma 166 × 68 × 5,5 mm. Krążki Ø48 mm u podstawy, grubość 1,5 / 2,5 / 3,5 mm. Objętość kolejno 2,72 / 4,55 / 6,38 ml. Głębokości odpowiadają wielokrotnościom warstwy 0,1 mm. Sprawdź szczelność i możliwość rozformowania na próbce. Stosuj rozdzielacz zgodny z wydrukiem i żywicą. Do wszystkich trzech zagłębień użyj jednej mieszanki, na poziomej powierzchni. Po utwardzeniu według karty produktu wyjmij krążki i zmierz ich grubość.
2. Wydrukuj podstawę i obie komory z nieprzezroczystego materiału. Światło komory ma Ø44 mm. Model przewiduje wycentrowany moduł o średnicy do 40 mm. Linie centrowania mają średnice 20, 24, 28, 32, 36 i 40 mm. Dopasuj położenie lutów do rowka 10 × 3,5 mm. Zabezpiecz płytkę przed przesuwaniem. Pierścień pozostaje suchy i jest wspólny dla wszystkich prób.
3. Nałóż komorę i połóż na niej krążek tą samą stroną do góry. Odległość od płaszczyzny podparcia płytki do spodu próbki wynosi 15,5 lub 29,5 mm. Odejmij rzeczywistą wysokość górnej powierzchni LED nad podstawą. Przy założonych 3 mm otrzymasz 12,5 i 26,5 mm.
4. Najpierw porównaj trzy grubości przy jednym dystansie, potem powtórz na drugim. Sprawdź jedną diodę, punkt w ruchu, co drugą diodę i pełną biel. Wybierz próbkę, która maskuje pojedyncze punkty na bieli, ale pozwala dostrzec ruch. Zapisz dawkę pigmentu i wynik. Przy zdjęciach zablokuj ekspozycję i balans bieli. To test porównawczy. W literach geometria kanału i odstępy LED będą inne.

## Opcjonalny program ESP32

Projekt PlatformIO w katalogu `firmware` obsługuje 8 pikseli WS2812B (GRB). Dla XIAO ESP32-S3 wybierz środowisko `seeed_xiao_esp32s3` z wyjściem **D1 (GPIO2)**. Środowisko `esp32dev` używa GPIO18.

Po odłączeniu USB połącz 5V z 5V pierścienia i GND z GND. Sygnał z D1 poprowadź przez konwerter 74AHCT125 zasilany z 5 V ze wspólną masą i rezystor 330 Ω przy DIN. DOUT pozostaw wolne. Do testu użyj jednego zasilania z USB. Program ogranicza każdy kanał do 32/255.

[Wyprowadzenia XIAO](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) · [Połączenia NeoPixel](https://learn.adafruit.com/adafruit-neopixel-uberguide/best-practices)

Po starcie tryby 1–5 zmieniają się co 4,8 s. Sterowanie z monitora portu szeregowego 115200.

| Klawisz | Efekt |
|---|---|
| ? | Pin, liczba pikseli, tryb i czas pracy |
| 0 | Powtarzanie trybów 1–5 |
| 1 | Pierwsza LED |
| 2 | Biegnący punkt co 300 ms |
| 3 | Co druga LED |
| 4 | Biały pierścień |
| 5 | Naprzemiennie czerwona i niebieska |
| 6 | Wyłączenie |
| a do h | Wybrany pojedynczy adres od 0 do 7 |

Źródło CAD to ring.py uruchamiane przez FreeCADCmd. Podgląd preview.py wymaga aktywnego dodatku FreeCAD MCP.

[Zestaw P303 po pomiarach – wkłady i forma pierścieniowa](p303/)
