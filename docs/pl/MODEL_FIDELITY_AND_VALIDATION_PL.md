# Macierz wierności modeli, zakresu dojrzałości i walidacji eksperymentalnej SOLOMON-T36

**Identyfikator dokumentu:** `SOL-VV-130-PL`  
**Wersja:** 1.3.0 (Otwarty projekt referencyjny i analityczny baseline Pre-CDR)  
**Licencja:** `CC-BY-SA-4.0` (dokumentacja i wykresy), `MIT` (kod weryfikacyjny)

![Wykres zbiorczy v1.3 V&V literaturowy i degradacja neutronowa](../assets/solomon_v13_vv_and_radiation.png)

## 1. Zakres dojrzałości inżynierskiej (Pre-CDR Open Reference Design)

W standardach inżynierii systemów kosmicznych (NASA NPR 7120.5 oraz ECSS-E-ST-10) formalny lotny przegląd Critical Design Review (CDR) wymaga zamrożonej dokumentacji wykonawczej z pełnym wymiarowaniem i tolerowaniem geometrycznym (GD&T), kwalifikacji próbek materiałowych oraz pozytywnych wyników testów fizycznego modelu inżynieryjnego (EM).

Repozytorium `SOLOMON-T36` stanowi **analityczny otwarty projekt referencyjny i baseline Pre-CDR** (poziom dojrzałości Phase A / wczesna Phase B). Dla `SOLOMON-T36` ani dla stanowiska `SOLOMON-T36-LAB` nie zebrano jeszcze pomiarów w fizycznej komorze próżniowej. Pakiet [CDR_PACKAGE_V1_PL.md](CDR_PACKAGE_V1_PL.md) definiuje kompletną strukturę interfejsów (`IF-01` do `IF-07`), analizę rodzajów i skutków uszkodzeń (FMEA), plan testów kwalifikacyjnych (`QT-01` do `QT-06`) oraz gotową do budowy architekturę stanowiska 3 kW, stanowiącą punkt wejścia do prototypowania sprzętowego.

## 2. Ślepa walidacja (V&V) względem opublikowanych danych eksperymentalnych

Aby zakotwiczyć modele analityczne w rzeczywistych wynikach badań próżniowych przed uruchomieniem testów stołowych, skrypt [benchmark_vx200_hdlt.py](../../sim/validation/benchmark_vx200_hdlt.py) uruchamia **niezmodyfikowane** równania Etapu 1, solvery 2D oraz solver stanowiska 3 kW bezpośrednio dla punktów pracy opublikowanych w recenzowanej literaturze dla silnika `VX-200` (Ad Astra Rocket Company, `200 kW` argon) oraz silników helikonowych `1 do 6 kW`. Żadne stałe wewnętrzne modelu nie były dostrajane pod ten benchmark.

| Metryka benchmarku | Recenzowane źródło eksperymentalne | Wartość / pasmo zmierzone | Predykcja SOLOMON | Różnica wzgl. środka | Interpretacja fizyczna rozbieżności |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Sprawność RF-do-strugi `VX-200` (`4900 s`, `200 kW` Ar) | Longmier i in., *J. Propul. Power* 27(4), 2011 | `72 +/- 9 %` (`63 do 81 %`) | `74.35 %` | `+3.3%` (`0.27 sigma`) | Ślepa predykcja Etapu 1 mieści się wewnątrz niepewności pomiarowej 1-sigma. |
| Ciąg `VX-200` (`4900 s`, `200 kW` Ar) | Longmier i in., *J. Propul. Power* 27(4), 2011 | `5.7 do 5.8 N` (`+/- 12.5%`) | `6.19 N` | `+7.6%` | Niewielka nadwyżka odpowiada niemodelowanym stratom wymiany ładunku (CEX). |
| Tryb wysokiego ciągu `VX-200` `T/P` (`1660 s` Ar) | Longmier i in., *J. Propul. Power* 27(4), 2011 | `51 mN/kW` | `56.05 mN/kW` | `+9.9%` | Przy niskim Isp model 0D pomija niepełne wykorzystanie gazu neutralnego i CEX. |
| Optymalny podział mocy `ICH:Helikon` (`1660 s`) | Longmier i in., *J. Propul. Power* 27(4), 2011 | `~0.70 : 1` | `0.65 : 1` | `-7.3%` | Oddolny podział mocy jonizacji i grzania odtwarza pomiar z dokładnością 8%. |
| Sprawność dywergencji dyszy magnetycznej `VX-200` | Olsen i in., *IEEE TPS* 43(1), 2015; Longmier 2011 | `93 do 96 %` (baza `93%`) | `95.33 %` (2D ROM), `92.0 %` (Etap 1) | `+0.9%` | Solver 2D mieści się w paśmie pomiarowym; Etap 1 zachowuje konserwatywne `92%`. |
| Sprawność sprzężenia RF ICRH `VX-200` | Longmier i in., *J. Propul. Power* 27(4), 2011 | `85 do 89 %` | `88.0 %` (Etap 1), `94.9 %` (2D Stix) | `+1.1%` (Etap 1), `+9.1%` (2D Stix) | Wyidealizowany model 2D Stixa pomija straty krawędziowe 3D i przepusty, co uzasadnia zachowanie `88%`. |
| Skalowanie helikonów Ar `1 do 6 kW` (`3 kW` lab) | Takahashi, *Rev. Mod. Plasma Phys.* 2019; *Sci. Rep.* 2021 | `6 do 20 %` (`10 do 25 mN/kW`) | `8.54 %` (`12.0 mN/kW`, `1451 s`) | Konserwatywne dolne-środkowe pasmo | Predykcja stanowiska 3 kW unika zawyżania osiągów w komorze uczelnianej. |

## 3. Audyt degradacji neutronowej na 25 000 h pracy NEP (AlN, REBCO i SiC PPU)

Ceramiki o wysokim przewodnictwie fononowym (w tym spiekany AlN) wykazują silny spadek przewodności cieplnej już przy małych dawkach uszkodzeń radiacyjnych od prędkich neutronów (`0.001 do 0.1 dpa`, Snead, Zinkle i White, *J. Nucl. Mater.* 340, 2005, s. 187 do 202; Yano i Akiyoshi, *J. Nucl. Mater.*). Moduł [solver_aln_neutron_degradation.py](../../sim/multiphysics/cht_he_aln/solver_aln_neutron_degradation.py) sprzęga strumień ucieczki prędkich neutronów z reaktora `SOLOMON-P54` (`53.6 MWth`, `1.07e18 n/s`, 25% ucieczki) dla `25 000 h` pracy (`9.0e7 s`, `2.85 FPY`) z modelem oporu cieplnego Sneada w temperaturze `700 K` (`k_0 = 120 W/(m*K)` aż do progu nasycenia `-85%`, czyli `k_sat = 18.0 W/(m*K)`).

| Reżim ekranowania na statku (25 000 h) | Fluencja prędkich n (`E > 0.1 MeV`) | Dawka AlN `[dpa]` | `k_AlN` `[W/(m*K)]` | Spadek `dT` `[K]` | Naprężenie `sigma_th` `[MPa]` | Zapas `SF` | `T_max` wew. `[K]` | Przetrwanie (`AlN / REBCO / SiC PPU`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Stan początkowy BOL (zablokowany Etap 4) | `0.00` | `0.00` | `120.0` | `11.5` | `10.9` | `29.3x` | `712` | `PASS / PASS / PASS` |
| Przedział PPU w głównym stożku cienia (`35 m`, tłumienie `1e-5`) | `6.23e16 n/m^2` | `6.23e-9` | `120.0` | `11.5` | `10.9` | `29.3x` | `712` | `PASS / PASS / PASS` |
| Zatoka silników z tylną osłoną (`25 m`, tłumienie `3e-4`) | `3.67e18 n/m^2` | `3.67e-7` | `119.9` | `11.5` | `10.9` | `29.3x` | `712` | `PASS / PASS / FAIL (SiC PPU)` |
| Brak osłony z bliskiej odległości (`10 m`, tłumienie `1.0`) | `7.64e22 n/m^2` | `7.64e-3` | `20.6` | `67.3` | `63.7` | `5.0x` | `768` | `PASS / FAIL / FAIL` |
| Granica skrajnego nasycenia (`0.5 dpa`) | `5.00e24 n/m^2` | `0.50` | `18.0` | `76.9` | `72.9` | `4.4x` | `777` | `PASS / FAIL / FAIL` |

**Kluczowy wniosek architektoniczny dla napędu NEP:** Dzięki zablokowanemu aktywnemu chłodzeniu helem `2.5 MPa` (`277 kW/m^2` przez ściankę `5 mm`) spiekany AlN utrzymuje zapas wytrzymałości na zginanie `4.4x` oraz maksymalną temperaturę wewnętrzną `777 K` (`773 K` poniżej progu sublimacji próżniowej `1550 K`) nawet przy skrajnym nasyceniu radiacyjnym `-85%` (`18.0 W/(m*K)`). **Dominującym ograniczeniem radiacyjnym** zespołu napędowego jest elektronika mocy **SiC MOSFET PPU** (limit uszkodzeń przemieszczeniowych `1.0e17 n/m^2 = 1.0e13 n/cm^2`), co wymusza umieszczenie zatok falowników PPU wewnątrz głównego stożka cienia osłony reaktora (`d >= 35 m`, tłumienie `<= 1.6e-5`, spełnione przez osłonę W+LiH `1.0e-5`) i prowadzenie magistrali DC do silników rufowych.

## 4. Macierz wierności modeli i otwartych niewiadomych inżynierskich

Tabela poniżej oddziela fizykę liczoną z pierwszych zasad od modeli zredukowanych oraz zjawisk wymagających pełnych symulacji 3D lub weryfikacji eksperymentalnej.

| Podsystem / zjawisko | Obecna wierność modelu w repozytorium | Status weryfikacji | Znane ograniczenia i otwarte niewiadome | Planowana ścieżka rozwiązania |
| :--- | :--- | :--- | :--- | :--- |
| Magnetostatyka `B(r, z)`, siły i indukcyjności wzajemne | Dokładne pętle 2D Biot-Savarta i Neumanna | Zweryfikowane (`0.00 kN` suma sił) | Pomija zaburzenia od elementów ferromagnetycznych konstrukcji | Pomijalne dla Ti-6Al-4V / Al; weryfikacja 3D w ElmerFEM |
| Kwencz taśmy REBCO 40 K i napięcie rozładowania | 1D/2D sprzężony model adiabatyczny + dane NIST Cu/Kapton | Zweryfikowane (`100.7 K` 1D, `80.0 K` 2D, `+/-750 V`) | Przyjęto czas detekcji `100 ms`; brak prądów ekranujących AC między zwojami | Uruchomienie `elmer_quench_transient.sif` 3D i testy cewki |
| Jonizacja helikonowa i bilans mocy RF | Globalny bilans energii i pędu 0D/1D (`e_cost = 62 eV`) | Zakotwiczone w `VX-200` (`+3.3%` dla `4900 s`, `+9.9%` dla `1660 s`) | Pomija radialne zubożenie gazu neutralnego, skoki modów E-H-W i CEX w komorze | Symulacje 2D/3D PIC-DSMC oraz pomiary sondą Langmuira na `SOLOMON-T36-LAB` |
| Absorpcja fal ICRH na plaży magnetycznej | 2D `(r, z)` sprzężony tensor Stixa `(E_r, E_theta)` z tłumieniem jonowym | Zweryfikowane (`R_p = 3.41 Ohm`, błąd Poyntinga `2.26%`) | Wyidealizowany model 2D pomija końcówki 3D anteny, brzegową warstwę sheath i efekty nieliniowe | Uruchomienie decku `openems_icrh_faraday.py` 3D i pomiary VNA/plazmowe |
| Odrywanie strugi w dyszy magnetycznej | 2D osiowosymetryczna dwupłynowa demagnetyzacja Alfvena-Macha | Zakotwiczone w `VX-200` (`95.3%` vs `93 do 96 %`) | Pomija turbulencje dryfowo-falowe 3D, anomalny transport poprzeczny elektronów i chłodzenie | Hybrydowe PIC / 3D MHD oraz mapowanie 3-osiową sondą B-dot w laboratorium |
| CHT tulei AlN, erozja RF i degradacja neutronowa | 2D CHT + sputtering Yamamury + opór fononowy Sneada | Zweryfikowane (`712 K` BOL, `777 K` nasycenie, `0.047 mm` erozji) | Pomija wielocyklowe zmęczenie lutów `AlN-Ti` i wielokrotne szoki termiczne 10 ms | Uruchomienie `openfoam_case/` 3D oraz badania próbek lutowanych |
| Elektronika SiC PPU, LLC i falownik 13.56 MHz Class-DE | Zdarzeniowe ODE RK4 ZVS oraz uruchamialne netlisty SPICE | Zweryfikowane (`0.0 V` ZVS, `96.4%` lab, `94.2%` lot) | Na pierwotnej stronie `10 kV` LLC w `SOLOMON-T36` 4 szeregowe SiC `3.3 kV` pracują przy `75.8%` `V_DS` (powyżej limitu ciężkojonowego NASA/ESA SEB `<= 50%`, co w locie wymaga 6 do 8 stopni lub struktur RHBD SiC; rozwiązane bezpośrednio szyną `600 V` / `1700 V` `35.3%` w `SOLOMON-T200-EM`). Pomija też pasożyty PCB, skoki modu `100 us` i EMC. | Projekt płytki KiCad, pomiary NanoVNA 10 W oraz testy HIL pełnej mocy |
| Trajektorie 3D na Marsa i domknięcie misji | Całkowanie `DOP853` dla okien JPL 2033 do 2039 | Zweryfikowane (`364 d` baza, `384 d` wariant P54-B 1450 K) | Ciągłe łuki ciągu z uproszczonymi budżetami spiral HEEO/HEMO | Pełna weryfikacja wielociałowa spiral niskiego ciągu w GMAT / Copernicus |
