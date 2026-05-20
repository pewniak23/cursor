# Film: piłkarz trafia w poprzeczkę

Krótki, fotorealistyczny klip (~5,4 s, 1920×1080) — kopnięcie, lot piłki, uderzenie w poprzeczkę, reakcja zawodnika.

## Pliki

| Plik | Opis |
|------|------|
| `football_crossbar_hit.mp4` | Gotowy film z dźwiękiem (tłum stadionu, kopnięcie, brzęk poprzeczki) |
| `assets/frame*.png` | Klatki kluczowe (AI, fotorealistyczne) |
| `scripts/build_crossbar_video.py` | Skrypt montażu (FFmpeg: zoom, przejścia, wstrząs kamery, audio) |

## Odtworzenie / przebudowa

```bash
python3 scripts/build_crossbar_video.py
```

Wymaga: `ffmpeg`, obrazy w `assets/` (lub w `/opt/cursor/artifacts/assets/` w środowisku agenta).
