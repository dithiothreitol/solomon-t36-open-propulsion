# SOLOMON-T36 Open Propulsion (Wersja polska)

Strona główna po angielsku: [README.md](README.md). Pełny dokument projektu wstępnego PDR po polsku: [docs/pl/PDR_SOLOMON_T36_PL.md](docs/pl/PDR_SOLOMON_T36_PL.md).

## Opis projektu

SOLOMON-T36 to otwarty projekt wstępny (PDR) bezelektrodowego silnika magnetoplazmowego RF o mocy elektrycznej 3,625 MWe ze zmiennym impulsem właściwym. Konstrukcja łączy źródło plazmy Helicon, dwufazową sekcję grzania cyklotronowego jonów (ICRH) oraz nadprzewodzącą dyszę magnetyczną na taśmach HTS REBCO pracującą w temperaturze 40 K. Pięć takich modułów (cztery aktywne i jeden zapasowy o łącznym poborze 14,50 MWe) stanowi klaster napędowy załogowego statku międzyplanetarnego SOLOMON-15 o mocy 15,0 MWe zasilanego z reaktora rozszczepieniowego.

Założeniem projektu jest opracowanie napędu o pracy ciągłej i zmiennym ciągu, który pozostaje w granicach fizyki, materiałów i technologii dostępnych w 2026 roku. Wszystkie obliczenia zostały oparte na publicznie dostępnych danych materiałowych dla nadprzewodników REBCO, półprzewodników SiC, ceramiki AlN, chłodzenia sprężonym helem 2,5 MPa oraz reaktorów prędkich HALEU z zamkniętym obiegiem Braytona.

## Ilustracje techniczne

![Przekrój osiowy silnika SOLOMON-T36 i profil pola magnetycznego](docs/assets/solomon_t36_cross_section.png)

![Architektura statku SOLOMON-15 i zweryfikowana 364-dniowa misja na Marsa](docs/assets/solomon_15_mars_mission.png)

Obie grafiki zostały wygenerowane bezpośrednio z równań Biot-Savarta i symulacji orbitalnej przez skrypt `docs/assets/generate_diagrams.ps1`.

## Weryfikacja automatyczna

Wszystkie parametry projektu są sprawdzane przez sześć niezależnych skryptów numerycznych w katalogu `sim/`. Skrypty uruchamiają się automatycznie przez GitHub Actions przy każdej zmianie w repozytorium i kończą się błędem, jeśli dowolny bilans energii, ochrony przed zanikiem nadprzewodnictwa (*quench*), chłodzenia lub zapasu paliwa na Marsa zostanie naruszony.

Uruchomienie pełnego pakietu testów lokalnie w systemie Windows:

```powershell
powershell -ExecutionPolicy Bypass -File sim/run_all_gates.ps1
```

W systemach Linux oraz macOS pakiet uruchamia się poleceniem `pwsh sim/run_all_gates.ps1`.

## Struktura i współtworzenie

Dalsze prace prowadzące od etapu PDR (v0.1) do szczegółowego projektu CDR (v1.0) zostały podzielone na pięć pakietów roboczych (WP-1 do WP-5) obejmujących modelowanie plazmy, cewki nadprzewodzące, anteny RF i falowniki SiC, modele 3D CAD i analizy cieplne oraz mechanikę orbitalną. Szczegółowe zasady znajdują się w plikach [CONTRIBUTING.md](CONTRIBUTING.md) oraz [ROADMAP.md](ROADMAP.md).
