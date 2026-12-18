# Colormama

[Interaktywna wizualizacja szyldu](https://colormama.studio-colorbox.com/) · [Film](https://colormama.studio-colorbox.com/film.mp4) · [Logo SVG](vector/Colormama-600mm.svg)

**[Ustalenia dla współpracownika i jego agenta](AGENTS.md)** · **[DXF do cięcia i mapy pilnika](cutting/README.md)**

## Aktualna konstrukcja

Napis bez jaszczurki, jasny dąb 25 mm i mleczna żywica 2,5 mm do próby. Okrągłe moduły adresowalne w osobnych drukowanych obudowach. Roboczy wariant 800 mm ma 159 LED i deskę 900 × 190 mm. Dostępne są również warianty 700 i 1100 mm.

- [Aktualna symulacja offline](simulation/output/Colormama-symulacja.html) i [film](simulation/output/Colormama-porownanie.mp4).
- [Rekonstrukcja logo](vector/), [modele i rysunki desek](cad/), [rozmieszczenie LED i szablony](simulation/).
- [Pierwsze wizualizacje z jaszczurką i taśmami](visualization/), [źródła archiwalne](src/) i [podglądy](previews/). Tekstura [Wood Table 001](https://polyhaven.com/a/wood_table_001), logo [Colormama](https://colormama.pl/).
- [Pliki strony i konfiguracja](web/). Dane logowania i klucze TLS pozostają poza repozytorium.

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
