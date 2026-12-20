# SOLOMON-T36 Open Propulsion (Wersja polska)

Strona główna po angielsku: [README.md](README.md). Pełny dokument PDR silnika po polsku: [docs/pl/PDR_SOLOMON_T36_PL.md](docs/pl/PDR_SOLOMON_T36_PL.md). Towarzyszący PDR modułu energetycznego SOLOMON-P54: [docs/pl/PDR_SOLOMON_P54_PL.md](docs/pl/PDR_SOLOMON_P54_PL.md). Raport wielofizyczny Pre-CDR (v0.6): [docs/pl/PRE_CDR_MULTIPHYSICS_PL.md](docs/pl/PRE_CDR_MULTIPHYSICS_PL.md). Modele 3D CAD (STEP i STL): [cad/README.md](cad/README.md).

## Opis projektu

SOLOMON-T36 to otwarty projekt wstępny (PDR) bezelektrodowego silnika magnetoplazmowego RF o mocy elektrycznej 3,625 MWe ze zmiennym impulsem właściwym. Konstrukcja łączy źródło plazmy Helicon, dwufazową sekcję grzania cyklotronowego jonów (ICRH) oraz nadprzewodzącą dyszę magnetyczną na taśmach HTS REBCO pracującą w temperaturze 40 K. Pięć takich modułów (cztery aktywne i jeden zapasowy o łącznym poborze 14,50 MWe) stanowi klaster napędowy załogowego statku międzyplanetarnego SOLOMON-15 o mocy 15,0 MWe zasilanego z reaktora rozszczepieniowego.

Założeniem projektu jest opracowanie napędu o pracy ciągłej i zmiennym ciągu, który pozostaje w granicach fizyki, materiałów i technologii dostępnych w 2026 roku. Wszystkie obliczenia zostały oparte na publicznie dostępnych danych materiałowych dla nadprzewodników REBCO, półprzewodników SiC, ceramiki AlN, chłodzenia sprężonym helem 2,5 MPa oraz reaktorów prędkich HALEU z zamkniętym obiegiem Braytona.

## Ilustracje techniczne, model 3D CAD i weryfikacja Pre-CDR

![Zbiorczy wykres weryfikacji wielofizycznej Pre-CDR SOLOMON-T36](docs/assets/solomon_t36_multiphysics_precdr.png)

![Parametryczny przekrój 3D CAD silnika SOLOMON-T36](docs/assets/solomon_t36_3d_cutaway.png)

![Przekrój osiowy silnika SOLOMON-T36 i profil pola magnetycznego](docs/assets/solomon_t36_cross_section.png)

![Architektura statku SOLOMON-15 i zweryfikowana 364-dniowa misja na Marsa](docs/assets/solomon_15_mars_mission.png)

Przekrój 3D pochodzi bezpośrednio z parametrycznej geometrii CAD (`cad/solomon_t36_cadquery.py` i `cad/render_3d_cutaway.py`), a rysunki techniczne są generowane z równań Biot-Savarta i symulacji orbitalnej przez skrypt `docs/assets/generate_diagrams.ps1`.

## Weryfikacja automatyczna (PowerShell i Python)

Wszystkie parametry projektu są sprawdzane zarówno przez sześć skryptów PowerShell w katalogu `sim/`, jak i przez pełny port w języku Python (`sim/python/solomon_sim/`) obejmujący testy `pytest`, audyt kolizji 3D CAD, termodynamikę reaktora `SOLOMON-P54` oraz optymalizator 3D efemeryd JPL dla okien marsjańskich 2033 do 2039. Oba pakiety uruchamiają się automatycznie w GitHub Actions przy każdej zmianie.

Uruchomienie testów lokalnie w systemie Windows:

```powershell
powershell -ExecutionPolicy Bypass -File sim/run_all_gates.ps1
pytest -v
```

W systemach Linux oraz macOS pakiet uruchamia się poleceniem `pwsh sim/run_all_gates.ps1`.

## Struktura i współtworzenie

Dalsze prace prowadzące od etapu PDR (v0.1) do szczegółowego projektu CDR (v1.0) zostały podzielone na pięć pakietów roboczych (WP-1 do WP-5) obejmujących modelowanie plazmy, cewki nadprzewodzące, anteny RF i falowniki SiC, modele 3D CAD i analizy cieplne oraz mechanikę orbitalną. Szczegółowe zasady znajdują się w plikach [CONTRIBUTING.md](CONTRIBUTING.md) oraz [ROADMAP.md](ROADMAP.md).
