# Raport Wielofizycznej Weryfikacji Pre-CDR (v0.6): SOLOMON-T36

Platforma bazowa: SOLOMON-T36 (bezelektrodowy silnik magnetoplazmowy RF 3,625 MWe) na statku marsjańskim SOLOMON-15 (15,0 MWe).
Wersja angielska: [PRE_CDR_MULTIPHYSICS_EN.md](../en/PRE_CDR_MULTIPHYSICS_EN.md).
Główny dokument PDR: [PDR_SOLOMON_T36_PL.md](PDR_SOLOMON_T36_PL.md). PDR modułu energetycznego: [PDR_SOLOMON_P54_PL.md](PDR_SOLOMON_P54_PL.md).

![Zbiorczy wykres weryfikacji wielofizycznej Pre-CDR SOLOMON-T36](../assets/solomon_t36_multiphysics_precdr.png)

## 1. Zakres i dwuwarstwowa metodologia weryfikacji

Etap v0.6 (Pre-CDR) rozszerza bazowe obliczenia 1D z fazy PDR o sprzężone modele elektromagnetyczne 2D/3D, nieliniową symulację przejściową *quenchu* na krzywych kriogenicznych, sprzężoną wymianę ciepła CHT objętości skończonych oraz czasową symulację obwodów przełączających SiC. Każdy pakiet w katalogu `sim/multiphysics/` dostarcza zarówno natywne pliki wejściowe narzędzi open-source (openEMS, ElmerFEM, OpenFOAM, LTspice/ngspice), jak i w pełni reprodukowalne solvery numeryczne PDE/ODE w Pythonie uruchamiane automatycznie w `pytest` przy każdej zmianie w repozytorium.

## 2. Zestawienie wyników weryfikacji Pre-CDR

| Pakiet | Solver i pliki wejściowe | Kluczowe wyniki ilościowe | Status |
| :--- | :--- | :--- | :---: |
| WP-3 EM ekran Faradaya | `sim/multiphysics/em_icrh_faraday/solver_em_icrh.py`, `openems_icrh_faraday.py` | 24 pływające pręty Mo/W (szerokość 18 mm, szczelina 15,2 mm) przepuszczają 98,0% wirującego pola $B_\perp$ (wobec 0,0% dla pełnego cylindra), tłumią pojemnościowe pole $E$ na ściance AlN o 87,8% (z 62,1 do 7,6 kV/m) oraz potwierdzają straty wirowe w ciepłym kanale Ag-Cu na poziomie 0,48 kW | PASS |
| WP-2 Quench i wyboczenie | `sim/multiphysics/quench_buckling/solver_quench_buckling.py`, `elmer_quench_buckling.sif` | Nieliniowy model 1D PDE (NIST RRR=50) daje 80,0 K nominalnie; skrajna awaria (RRR=15 tylko miedź, opóźnienie detekcji 200 ms, $T_0 = 77\text{ K}$) osiąga 132,4 K (limit 200 K); tuleja Ti-6Al-4V (165 kN) wykazuje 28,1 MPa szczytowego naprężenia von Misesa (SF 40,9) oraz siłę wyboczeniową NASA SP-8007 równą 12,0 MN (SF 73) | PASS |
| WP-4 CHT hel 2,5 MPa | `sim/multiphysics/cht_he_aln/solver_cht_he_aln.py`, `openfoam_case/` | Sprzężona siatka 2D FVM (AlN + Si3N4) z 20 przekrojami osiowymi helu (korelacja Gnielinskiego, 260 kW, 240 kanałów) zamyka bilans energii z błędem 0,000% ($520\text{ K} \to 640{,}0\text{ K}$), wyznacza współczynnik użebrowania Si3N4 1,77x (powyżej założonego 1,65x), utrzymuje $T_{\text{AlN,max}} = 690{,}5\text{ K}$ (SF 24,2) i wyznacza naprężenie styku AlN/Si3N4 na poziomie 96,6 MPa | PASS |
| WP-3 SPICE PPU SiC | `sim/multiphysics/spice_ppu/solver_spice_ppu.py`, `llc_10kv_800v_50khz.cir`, `sic_rf_inverter_704khz_zvs.cir` | Symulacja czasowa weryfikuje regulację LLC 10 kV na 793,2 V (tętnienia 0,33%, zapas ZVS 2,75x, sprawność 97,63%) oraz pracę falownika 703,8 kHz SiC z pełnym miękkim przełączaniem ZVS ($V_{ds} = 0{,}0\text{ V}$ w chwili załączenia, kąt fazowy $+19{,}2^\circ$, sprawność falownika 96,95%, łączna sprawność PPU 94,65%, $T_j = 121{,}2^\circ\text{C}$) | PASS |

## 3. Dopracowania projektowe wynikające z analiz Pre-CDR

1. **Rozszerzenie prętów ekranu Faradaya do 18 mm:** Zwiększenie szerokości 24 wzdłużnych prętów Mo/W z 10 mm do 18 mm (54% pokrycia optycznego, szczeliny 15,2 mm) podniosło tłumienie pojemnościowego pola elektrycznego na rurze AlN z 73,2% do 87,8%, przy zachowaniu 98,0% transmisji pola magnetycznego i stratach wirowych w prętach równych 1,5 kW.
2. **Wyznaczenie naprężenia lutowanego styku AlN/Si3N4:** Model 2D CHT potwierdził bezpieczną temperaturę AlN (690,5 K, współczynnik bezpieczeństwa 24,2) i ujawnił naprężenie termiczne na styku AlN (4,5 ppm/K) z Si3N4 (3,3 ppm/K) równe 96,6 MPa. Kwalifikacja podatnego lutu aktywnego Ti-Cu-Ag na 500 cykli termicznych została wpisana jako obowiązkowy test etapu CDR.
3. **Potwierdzenie zapasu ochrony quench przy zdegradowanym stabilizatorze:** Nawet przy degradacji miedzi do RRR=15, czterokrotnym opóźnieniu detekcji (200 ms) i pominięciu pojemności cieplnej Hastelloyu oraz Kaptonu rezystor zrzutowy 2,5 Ohm ($\pm 750\text{ V}$) zatrzymuje temperaturę gorącego punktu na 132,4 K, zachowując 67,6 K zapasu poniżej granicy 200 K.

## 4. Uzupełnienie v1.1: erozja AlN, wrażliwość P54-B, quench 2D i decki zewnętrzne

Po niezależnym audycie Red-Team wersji v1.0 dodano trzy rozszerzenia fizyczne oraz kompletne, uruchamialne przypadki dla zewnętrznych solverów open-source:

1. **Rozpylanie warstwy RF i erozja AlN w cyklu 25 000 h (`sim/multiphysics/em_icrh_faraday/solver_aln_erosion.py`):** Sprzężenie pola elektrostatycznego 2D z modelem rozpylania Yamamury-Tawary / Bohdansky'ego dla jonów $\text{Ar}^+$ na spiekanym AlN dowodzi, że antena bez ekranu Faradaya ($E_{\text{AlN}} = 62{,}1\text{ kV/m}$, $E_{\text{ion}} = 272{,}6\text{ eV}$) powoduje ubytek 3,65 mm w ciągu 25 000 h (zniszczenie rury), podczas gdy 24-prętowy ekran Mo/W ($E_{\text{AlN}} = 7{,}6\text{ kV/m}$, $E_{\text{ion}} = 51{,}8\text{ eV}$) ogranicza erozję do 0,047 mm (zachowane 99,06% ścianki 5,0 mm).
2. **Wrażliwość misji na konserwatywną turbinę 1450 K Mo-TZM (`sim/python/solomon_sim/p54_mission_sensitivity.py`):** Zejście z turbiny 1800 K CMC/W-Re (`P54-A`, główny radiator 872 m2) do wyższego TRL bez chłodzenia łopatek w 1450 K Mo-TZM (`P54-B`) zwiększa powierzchnię radiatorów o 1621 m2 i masę suchą o 24,2 t ($\alpha = 7{,}89\text{ kg/kWe}$), przy czym statek `SOLOMON-15` nadal zamyka załogową misję na Marsa w 384 dni (masa HEEO 481,3 t, +12,7 t rezerwy argonu, weryfikacja `DOP853`).
3. **Szeroki quench 1D/2D (`solver_quench_buckling.py`) i pełne decki zewnętrzne:** Dodano pełnozwojowy przypadek 1D (`0,70 m`, wzrost do 100,7 K przed zrzutem) oraz dwuwymiarowy model dyfuzji międzyzwojowej przez 60 um izolacji Kapton (5 sąsiednich zwojów, szczyt 80,0 K). Uzupełniono kwadraturowe porty `AddLumpedPort` w `openems_icrh_faraday.py`, dodano `ti64_barrel.geo` (Gmsh) i `elmer_quench_transient.sif` dla ElmerFEM oraz kompletny zestaw plików `blockMeshDict`, `fvSchemes`, `fvSolution`, `thermophysicalProperties`, `0/` i `Allrun` w `openfoam_case/`.
