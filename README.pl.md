# SOLOMON-T36 Open Propulsion (Wersja polska)

[![Physics Gates](https://github.com/dithiothreitol/solomon-t36-open-propulsion/actions/workflows/physics-verification.yml/badge.svg)](https://github.com/dithiothreitol/solomon-t36-open-propulsion/actions/workflows/physics-verification.yml)
[![Design Maturity](https://img.shields.io/badge/Maturity-Pre--CDR%20Open%20Reference%20(v1.5)-blue)](docs/pl/MODEL_FIDELITY_AND_VALIDATION_PL.md)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dithiothreitol/solomon-t36-open-propulsion/blob/main/sim/python/notebooks/solomon_t36_verification.ipynb)
[![Interactive 3D CAD](https://img.shields.io/badge/3D%20CAD%20Viewer-Live%20WebGL-0ea5e9)](https://dithiothreitol.github.io/solomon-t36-open-propulsion/)

Strona główna po angielsku: [README.md](README.md). Gotowy do budowy moduł lotny `SOLOMON-T200-EM` 200 kWe na bazie TRL 2026 (v1.4): [docs/pl/SOLOMON_T200_TRL_DESIGN_PL.md](docs/pl/SOLOMON_T200_TRL_DESIGN_PL.md). Szczegółowy projekt konstrukcyjny i model 3D CAD `SOLOMON-T200-EM` (v1.5): [docs/pl/SOLOMON_T200_STRUCTURAL_DESIGN_PL.md](docs/pl/SOLOMON_T200_STRUCTURAL_DESIGN_PL.md), [BOM 22-pozycyjny](docs/t200/BOM_SOLOMON_T200_EM.csv), [przeglądarka 3D WebGL na żywo](https://dithiothreitol.github.io/solomon-t36-open-propulsion/) oraz [katalog 3D CAD](cad/t200/README.md). Macierz wierności modeli, zakresu dojrzałości i walidacji V&V (v1.3): [docs/pl/MODEL_FIDELITY_AND_VALIDATION_PL.md](docs/pl/MODEL_FIDELITY_AND_VALIDATION_PL.md). Otwarty Pakiet Referencyjny (v1.0) i stanowisko uczelniane 3 kW: [docs/pl/CDR_PACKAGE_V1_PL.md](docs/pl/CDR_PACKAGE_V1_PL.md). Warunkowe studium modernizacji fuzyjnej (`SOLOMON-II` v2.0): [docs/pl/STUDY_SOLOMON_II_V2_PL.md](docs/pl/STUDY_SOLOMON_II_V2_PL.md). Raport wielofizyczny Pre-CDR (v0.6 do v1.2): [docs/pl/PRE_CDR_MULTIPHYSICS_PL.md](docs/pl/PRE_CDR_MULTIPHYSICS_PL.md). Pełny dokument PDR silnika po polsku: [docs/pl/PDR_SOLOMON_T36_PL.md](docs/pl/PDR_SOLOMON_T36_PL.md). Towarzyszący PDR modułu energetycznego SOLOMON-P54: [docs/pl/PDR_SOLOMON_P54_PL.md](docs/pl/PDR_SOLOMON_P54_PL.md). Modele 3D CAD (STEP i STL): [T200-EM 200 kWe](cad/t200/README.md), [silnik lotny T36](cad/README.md) oraz [stanowisko 3 kW](cad/testbed/README.md).

## Opis projektu

SOLOMON-T36 to otwarty projekt wstępny (PDR) bezelektrodowego silnika magnetoplazmowego RF o mocy elektrycznej 3,625 MWe ze zmiennym impulsem właściwym. Konstrukcja łączy źródło plazmy Helicon, dwufazową sekcję grzania cyklotronowego jonów (ICRH) oraz nadprzewodzącą dyszę magnetyczną na taśmach HTS REBCO pracującą w temperaturze 40 K. Pięć takich modułów (cztery aktywne i jeden zapasowy o łącznym poborze 14,50 MWe) stanowi klaster napędowy załogowego statku międzyplanetarnego SOLOMON-15 o mocy 15,0 MWe zasilanego z reaktora rozszczepieniowego.

Założeniem projektu jest opracowanie napędu o pracy ciągłej i zmiennym ciągu, który pozostaje w granicach fizyki, materiałów i technologii dostępnych w 2026 roku. Wszystkie obliczenia zostały oparte na publicznie dostępnych danych materiałowych dla nadprzewodników REBCO, półprzewodników SiC, ceramiki AlN, chłodzenia sprężonym helem 2,5 MPa oraz reaktorów prędkich HALEU z zamkniętym obiegiem Braytona.

## Pakiet CDR (v1.0), projekt konstrukcyjny T200-EM (v1.5) i modele 3D CAD

![SOLOMON-T200-EM Szczegółowy przekrój 3D CAD B-Rep](docs/assets/solomon_t200_em_3d_cutaway.png)

![SOLOMON-T200-EM Arkusz 1 Złożenie konstrukcyjne i ścieżki obciążeń](docs/assets/t200_sheet1_assembly_cross_section.png)

![SOLOMON-T200-EM Arkusz 2 Szczegóły połączeń, zawieszenia G10-FR4 i marginesy SF](docs/assets/t200_sheet2_structural_details.png)

![SOLOMON-T200-EM Gotowy do budowy silnik lotny 200 kWe na bazie TRL 2026](docs/assets/solomon_t200_buildable_design.png)

![SOLOMON-T36 v1.3 Walidacja literaturowa VX-200 i audyt degradacji neutronowej AlN](docs/assets/solomon_v13_vv_and_radiation.png)

![SOLOMON-T36 Otwarty rysunek gabarytowy i kontroli interfejsów CDR](docs/assets/cdr_sheet1_solomon_t36_envelope.png)

![SOLOMON-T36-LAB Złożenie stanowiska 3 kW i profil pola magnetycznego](docs/assets/cdr_sheet2_lab_3kw_testbed.png)

![SOLOMON-II v2.0 Wykres porównawczy warunkowego studium rdzenia fuzyjnego](docs/assets/solomon_ii_v2_trade_study.png)

![SOLOMON-T36 v1.2 Zbiorczy wykres fizyki plazmy 2D oraz elektroniki i diagnostyki stanowiska 3 kW](docs/assets/solomon_v12_plasma_and_lab.png)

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

Wszystkie etapy planu rozwoju od PDR (v0.1), przez Pre-CDR (v0.6), otwarty pakiet referencyjny v1.0 ze stanowiskiem 3 kW (`SOLOMON-T36-LAB`, [BOM CSV](docs/testbed/BOM_SOLOMON_LAB_3KW.csv), [SOP](docs/testbed/SOP_SOLOMON_LAB_3KW.md)), rozszerzenia fizyczne v1.1, v1.2 i v1.3 (erozja AlN 25 000 h, wrażliwość turbiny 1450 K `P54-B`, quench 2D, 2D odrywanie w dyszy magnetycznej, 2D tensor Stixa ICRH, elektronika Class-DE 13,56 MHz, potok diagnostyczny, ślepa walidacja literaturowa VX-200 i degradacja neutronowa AlN), gotowy do budowy moduł `SOLOMON-T200-EM` 200 kWe oparty na TRL 5 do 9 (v1.4), jego szczegółowy projekt konstrukcyjny i model 3D CAD B-Rep wraz z arkuszami ISO i przeglądarką WebGL (v1.5), aż po warunkowe studium fuzji `SOLOMON-II` v2.0 zostały udokumentowane i zweryfikowane w CI (32 testy `pytest`, 28 bramek `solomon-verify --all` oraz 6 bramek PowerShell). Szczegóły znajdują się w plikach [CONTRIBUTING.md](CONTRIBUTING.md) oraz [ROADMAP.md](ROADMAP.md).
