# Artefakty szyldu

Kopie stron, które Piotrek ogląda na liście artefaktów projektu. Po zmianie plików zaktualizuj ten sam artefakt i kopię tutaj.

| Folder | Artefakt |
| --- | --- |
| `frezowanie/` | [Frezowanie liter w desce](https://claude.ai/artifact/RuQ7S3XnXTAFbZwg7U7QKs) |
| `druk/` | [Ramki i pokrywy do druku](https://claude.ai/artifact/312ogJrii44iof55LS5gni) |
| `panel/` | [Panel sterowania szyldu](https://claude.ai/artifact/92tgsvjzzHEs2PaULeB5zQ) |

Strony `frezowanie` i `druk` mają włączone pobieranie plików (capability `downloads`). DXF leżą tam jako `.dxf.txt`, a przycisk pakuje je do ZIP z właściwymi nazwami.

`druk/` nie zawiera w repo plików STL, żeby ich nie dublować. Źródłem jest `cad/prototype/stl/` (PR #11). Uzupełnia je `build.py`, który odtwarza też rysunek, obrazy szablonów i podglądy.
