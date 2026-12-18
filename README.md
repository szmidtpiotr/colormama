# Colormama

[Interaktywna wizualizacja szyldu](https://colormama.studio-colorbox.com/) · [Film](https://colormama.studio-colorbox.com/film.mp4) · [Logo SVG](vector/Colormama-600mm.svg)

![Porównanie obu wariantów](visualization/Porownanie.jpg)

## Pliki

- [Aktualna wersja offline](visualization/Colormama-LED.html) działa po pobraniu i otwarciu w przeglądarce. Tryb „Pod pleckami” pokazuje kolejność zapalania diod. [Pierwsza wersja](visualization/Colormama.html) podświetla całe litery. Oba filmy są w [visualization](visualization/).
- [vector](vector/) zawiera dostarczony JPEG, rekonstrukcję napisu bez jaszczurki w SVG, PDF i DXF oraz generator i podgląd. Wymiar 600 × 62,73 mm. Przed frezowaniem trzeba sprawdzić promienie narzędzia i podparcie wysp.
- [src](src/) zawiera edytowalne szablony obu wersji. [assets](assets/) zawiera [logo marki](https://colormama.pl/) i teksturę [Wood Table 001 z Poly Haven](https://polyhaven.com/a/wood_table_001) przed i po przygotowaniu do symulacji. [previews](previews/) zawiera ujęcia kontrolne.
- [web](web/) to kopia strony i konfiguracji z serwera. Konto NPM i klucze TLS pozostają poza repozytorium.

## Koncepcja

Dąb satynowy z naturalną krawędzią, szerokość 700 mm, grubość 25 mm. Wysokość 166 mm dla napisu lub 300 mm z jaszczurką. Znak ma szerokość 600 mm. Mleczna żywica 2–3 mm na równi z frontem. Zdejmowane plecki, wydzielona obudowa zasilacza i ESP32, jeden przewód zasilający i opcjonalne podświetlenie tła.

Symulacja zakłada 144 LED/m i 243 punkty na napis bez jaszczurki. To przybliżenie. Trzeba jeszcze dobrać taśmę, rozwiązać łuki i skrzyżowania, przetestować rozpraszanie światła i dobrać zasilanie. Nie powstały jeszcze firmware ESP32, schemat elektryczny ani ścieżki narzędzia CNC. Wizualizacja odtwarza oryginalny PNG. Późniejsza rekonstrukcja wektorowa jest osobnym materiałem.

## Odtworzenie

Z katalogu głównego uruchom `python3 tools/build.py`. Skrypt składa HTML, kopiuje film i porównanie oraz aktualizuje skrót skryptu w Caddyfile. Działa lokalnie, bez publikacji.
Dodatkowe narzędzia wymagają pakietów z requirements.txt, Chromium dla Playwright i FFmpeg.

```bash
(cd vector && python3 vector.py)
python3 tools/render_led.py movie | ffmpeg -f image2pipe -framerate 12 -vcodec mjpeg -i - -c:v libx264 -preset ultrafast -pix_fmt yuv420p -crf 16 -movflags +faststart podglad.mp4
python3 web/check.py
```

Ostatnie polecenie sprawdza działającą stronę. Serwer `.63:/opt/colormama/` obsługuje tylko ruch z Nginx Proxy Managera na .4 do portu 8097. Publiczna domena używa HTTPS (host 124). Compose wymaga lokalnego obrazu caddy:alpine. Na pulpicie kopia materiałów znajduje się w `.170:/home/piotrszmidt/Desktop/Colormama/`.

[Symulacja montażu i szablony liter 70, 80 i 110 cm](simulation/)

[Modele do druku, próbnik gniazd i rysunki desek A3](cad/)
