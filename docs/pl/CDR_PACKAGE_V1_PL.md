# SOLOMON-T36 Otwarty Pakiet Krytycznego Przeglądu Projektu (CDR v1.0)

**Identyfikator dokumentu:** `SOL-CDR-V1-PL`  
**Wersja angielska:** [CDR_PACKAGE_V1_EN.md](../en/CDR_PACKAGE_V1_EN.md)  
**Konfiguracja bazowa:** `SOLOMON-T36` (silnik lotny 3,625 MWe) oraz `SOLOMON-T36-LAB` (stanowisko uczelniane 3,0 kW)  
**Licencja sprzętowa:** CERN Open Hardware Licence Version 2 - Permissive (`CERN-OHL-P v2`)  
**Licencja dokumentacji:** Creative Commons Attribution-ShareAlike 4.0 International (`CC-BY-SA-4.0`)

---

## 1. Streszczenie wykonawcze i granica otwartej nauki

Niniejszy pakiet Krytycznego Przeglądu Projektu (CDR) konsoliduje zamrożoną bazę inżynierską bezelektrodowego silnika magnetoplazmowego o zmiennym impulsie właściwym `SOLOMON-T36` oraz dostarcza kompletny, możliwy do zbudowania uczelniany demonstrator laboratoryjny o mocy od 1 do 5 kW (nominalnie 3,0 kW, `SOLOMON-T36-LAB`). Każda wartość liczbowa w tym dokumencie pochodzi bezpośrednio z wykonywalnych, weryfikowanych w CI skryptów fizycznych w `sim/`, solverów wielofizycznych Pre-CDR w `sim/multiphysics/` oraz bezkolizyjnych parametrycznych złożeń B-Rep CAD w `cad/`.

Architektura lotna pozostaje zamrożona dla marsjańskiej misji na ciekłym argonie (`SOLOMON-15`, statek transferowy z napędem jądrowo-elektrycznym He-Xe Brayton o mocy 15,0 MWe z czterema aktywnymi silnikami `SOLOMON-T36` pobierającymi 14,50 MWe oraz jednym silnikiem rezerwowym w gorącej gotowości, masa sucha 162,4 t, 278 t ciekłego argonu, masa startowa HEEO 440,4 t, misja powrotna 364 dni na 1-Solową wysoką orbitę eliptyczną Marsa HEMO z 11,5 t niewykorzystanej rezerwy argonu). Wszystkie materiały i mechanizmy fizyczne pozostają w granicach technologii zademonstrowanych do 2026 roku: szybkie rozszczepienie HALEU, taśmy nadprzewodzące 2G HTS REBCO w temperaturze 40 K, spiekana ceramika AlN i Si3N4 chłodzona helem 2,5 MPa oraz energoelektronika SiC MOSFET 3,3 kV / 1700 V.

### Zakres dojrzałości inżynierskiej (analityczny baseline Pre-CDR)

W formalnych przeglądach lotnych (NASA NPR 7120.5 oraz ECSS-E-ST-10) zamknięcie przeglądu CDR wymaga zamrożonej dokumentacji wykonawczej GD&T oraz wyników prób modelu inżynieryjnego (EM). Ponieważ dla `SOLOMON-T36` i `SOLOMON-T36-LAB` nie zebrano jeszcze pomiarów w komorze próżniowej, niniejszy dokument stanowi **analityczny otwarty projekt referencyjny i baseline Pre-CDR** (dojrzałość Phase A / wczesna Phase B). Szczegółowa macierz wierności modeli, ślepe benchmarki V&V względem danych z literatury (`VX-200` i silniki helikonowe) oraz lista otwartych niewiadomych znajdują się w dokumencie [MODEL_FIDELITY_AND_VALIDATION_PL.md](MODEL_FIDELITY_AND_VALIDATION_PL.md).

### Zakres otwartej nauki i kontroli eksportu

Zgodnie z `CONTRIBUTING.md` oraz licencją `CERN-OHL-P v2`, wszystkie rysunki, modele CAD i dokumenty interfejsów w tym pakiecie stanowią otwartą inżynierię podstawową na poziomie gabarytów głównych, interfejsów podsystemów oraz walidacji bezwymiarowej. Pakiet celowo wyklucza warsztatowe rysunki wykonawcze sprzętu lotnego, zastrzeżone receptury lutowania piecowego, schematy awioniki odpornej na promieniowanie oraz zastrzeżone specyfikacje paliwa jądrowego.

---

## 2. Dokument Kontroli Interfejsów wersji lotnej (ICD: `SOL-CDR-ICD-001`)

![SOLOMON-T36 Otwarty rysunek gabarytowy i kontroli interfejsów CDR](../assets/cdr_sheet1_solomon_t36_envelope.png)

### 2.1 Główna bryła gabarytowa i usprawnienia z etapu Pre-CDR

Wszystkie 26 osiowosymetrycznych komponentów wersji lotnej w pliku `cad/exports/solomon_t36_assembly.step` zostało zweryfikowanych pod kątem braku kolizji przez `cad/verify_cad_geometry.py`. Wersja bazowa CDR v1.0 zatwierdza cztery usprawnienia wynikające z wielofizycznej weryfikacji Pre-CDR v0.6 (`docs/pl/PRE_CDR_MULTIPHYSICS_PL.md`):

1. **Stopniowany ciepły rdzeń kriostatu 380 K:** Średnice wewnętrzne zostały stopniowane osiowo na 390 mm (Helicon), 290 mm (gardziel magnetyczna), 430 mm (ICRH) i 610 mm (dysza wylotowa), zapewniając co najmniej 15 mm promieniowego luzu próżniowego i izolacji MLI wokół wszystkich czterech cewek HTS 40 K.
2. **24-prętowy ekran Faradaya Mo/W:** Szerokość pręta wynosi 18 mm przy szczelinach osiowych 15,2 mm (54% przesłonięcia optycznego) na promieniu $R = 126\text{ do }128\text{ mm}$, co zapewnia 98,0% transmisji wirującego pola $B_\perp$ przy 704 kHz przy tłumieniu pojemnościowego pola elektrycznego RF na ściance AlN o 87,8%.
3. **Srebrzona miedziana wkładka RF ciepłego rdzenia:** Wkładka o grubości 0,5 mm ze srebrzonej miedzi OFHC wewnątrz rdzenia ICRH ($R = 214{,}5\text{ do }215{,}0\text{ mm}$) obniża straty wirowe RF przy 704 kHz z 2,77 kW (goły stop Ti-6Al-4V) do 0,48 kW w dwuwymiarowym modelu wielofizycznym EM (0,30 kW w modelu analitycznym).
4. **Tuleja ściskana Ti-6Al-4V w temperaturze 40 K:** Umieszczona między cewkami C2 i C3 ($z = 1110\text{ do }1240\text{ mm}$, ID 456 mm, OD 468 mm, ścianka 6 mm) przenosi osiowe obciążenie Lorentza 147,7 kN przy maksymalnym naprężeniu zredukowanym von Misesa 28,1 MPa (współczynnik bezpieczeństwa 40,9 wobec granicy plastyczności 1150 MPa w 40 K; obciążenie wyboczeniowe NASA SP-8007 wynosi 12,0 MN, współczynnik bezpieczeństwa 73).

### 2.2 Macierz Kontroli Interfejsów Statek-Silnik (na jedną jednostkę aktywną)

| ID Interfejsu | Podsystem | Specyfikacja mechaniczna / przepływowa / elektryczna | Nominalny punkt pracy | Margines bezpieczeństwa / redundancja |
| :--- | :--- | :--- | :--- | :--- |
| `IF-01` | Szyna zasilania HV DC | Szyna główna 10 kV DC do modułowego przetwornika 50 kHz LLC DC-DC (4 szeregowe 3,3 kV SiC po stronie pierwotnej, wyjście 800 V, tętnienia 0,33%) zasilającego falowniki RF 703,8 kHz 1700 V SiC ZVS oraz stopień Helicon 2,0 MHz | Moc wejściowa 3,625 MWe (362,5 A przy 10 kV); łączna sprawność PPU 94,65%; temperatura złącza SiC $T_j = 121{,}2^\circ\text{C}$ | Moduły falownikowe SiC `N+2` z przełączaniem na gorąco; zapas napięciowy 2,1x przy 800 V; załączanie ZVS przy $V_{ds} = 0\text{ V}$ |
| `IF-02` | Obieg chłodzenia helem AlN | Hel pod ciśnieniem 2,5 MPa zasilający 240 osiowych mikrokanałów Si3N4 ($3{,}5 \times 4{,}0\text{ mm}$, spajanych z wkładką AlN 5 mm) spięty z pętlą radiatorów 580 K | 0,42 kg/s helu na silnik (obciążenie projektowe 260 kW); wlot 520 K, wylot 640 K; moc dmuchawy 11,2 kWe | $T_{\text{AlN,max}} = 690{,}5\text{ K}$ (próg sublimacji 1550 K); SF na zginanie 24,2; kwalifikacja lutu 500 cykli |
| `IF-03` | Obieg chłodzenia PPU i rdzenia | Pętla chłodziwa 375 K chłodząca płyty SiC, układ dopasowania RF oraz ciepły rdzeń kriostatu 380 K | 0,35 MWth na silnik (1,40 MWth łącznie dla statku na 835 m2 radiatorów) | Podwójne pompy obiegowe; straty wirowe RF na rdzeniu ograniczone do 0,48 kW |
| `IF-04` | Zasilanie ciekłym argonem | Izolowany próżniowo kolektor ciekłego argonu 87 K zasilający parownik kriogeniczny oraz wtryskiwacz wirowy W-25Re ($z = -120\text{ do }150\text{ mm}$) | 2,51 g/s (4500 s lot do Marsa, 110,7 N); 2,07 g/s (5000 s powrót, 101,5 N); 5,04 g/s (3000 s wysoki ciąg, 148,4 N) | Dwugniazdowe kriogeniczne elektrozawory zatrzaskowe; pomiar masowy Coriolisa |
| `IF-05` | Mocowanie przegubowe (gimbal) | Czteropunktowy pierścień czopowy Ti-6Al-4V w środku ciężkości silnika ($z = 1180\text{ mm}$, $R = 460\text{ do }495\text{ mm}$) z dwuosiowym wektorowaniem ciągu $\pm 5^\circ$ | Przenosi masę jednostki 2159 kg (z 10% marginesem masy silnika) oraz ciąg ciągły do 148,4 N | Kwalifikacja na obciążenia startowe 8,4 g osiowo i 4,0 g poprzecznie (SF > 2,0) |
| `IF-06` | Ochrona przed quenchem i blokady | Szeregowy obwód HTS 600 A w 40 K ($L_{\text{tot}} = 3{,}08\text{ H}$, energia 0,55 MJ) z zewnętrznym rezystorem zrzutowym 2,5 Ohm uziemionym w punkcie środkowym | Napięcie szczytowe $\pm 750\text{ V}$ do masy; stała czasu $\tau = 1{,}23\text{ s}$; czas detekcji i otwarcia 50 ms | Punkt gorący NIST 1D 80,0 K nominalnie; 132,4 K przy najgorszej awarii 200 ms samej miedzi (limit 200 K) |
| `IF-07` | Magistrala kriogeniczna 40 K / 120 K | Dwustopniowe kriochłodziarki pulsacyjne połączone elastycznymi plecionkami OFHC Cu z zimną masą 40 K i ekranem Al-6061 120 K | Obciążenie cieplne 7,51 W przy 40 K (margines 4,0x); 87,6 W przy 120 K (margines 1,7x) | Redundancja `N+1` zimnych głowic kriochłodziarek na moduł silnika |

### 2.3 Zestawienie uzwojeń cewek HTS (na jedną jednostkę silnika)

| Cewka | Środek osiowy $z_c$ [mm] | ID / OD uzwojenia [mm] | Zwoje (600 A 2-in-hand REBCO) | Pole osiowe $B_z$ [T] | Siła osiowa Lorentza $F_z$ [kN] | Maks. obciążenie $I/I_c$ (40 K) | Masa przewodnika [kg] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| C1 (Helicon) | 350 | 440 / 480 | 425 | 0,635 | +41,8 | 19% | 29,4 |
| C2 (Gardziel) | 950 | 360 / 470 | 2333 | 3,629 | +147,7 | 33% | 145,4 |
| C3 (Plaża ICRH) | 1520 | 460 / 520 | 1533 | 1,831 | -138,6 | 22% | 112,8 |
| C4 (Dysza) | 2120 | 680 / 730 | 433 | 0,640 | -50,9 | 22% | 45,8 |
| **Suma / Układ** | **Kriostat 2280 mm** | **OD zewn. 920 mm** | **Szeregowo, $L = 3{,}08\text{ H}$** | **Lustro = 1,98** | **Suma = 0,00 kN** | **Maks. 33%** | **333,4 kg (623 kg z kriost.)** |

---

## 3. Analiza Przyczyn i Skutków Wad (FMEA) oraz redundancja

Komora napędowa statku `SOLOMON-15` eliminuje pojedyncze punkty utraty misji dzięki klastrowi 4 silników aktywnych plus 1 silnika w gorącej rezerwie, modułowym kartom PPU `N+2` oraz odizolowanym obwodom chłodzenia i ochrony quench dla każdej jednostki.

| ID | Rodzaj uszkodzenia | Skutek lokalny | Skutek dla misji | Waga | Prawd. | Metoda detekcji i opóźnienie | Automatyczne zabezpieczenie i mitygacja |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `FM-01` | Lokalna strefa normalna w cewce HTS REBCO (quench) | Szybkie nagrzewanie Joule'a wewnątrz uzwojenia 40 K | Utrata 1 silnika bez ochrony; bezpieczny zrzut energii przy ochronie | Wysoka | Niskie | Mostek napięciowy z przewodami współnawijanymi ($\Delta V > 100\text{ mV}$ przez 20 ms) oraz siatki Bragga | Otwarcie wyłącznika DC IGBT w 50 ms; zrzut 0,55 MJ na rezystor 2,5 Ohm ($\pm 750\text{ V}$, punkt gorący 132,4 K w najgorszym przypadku); uruchomienie silnika rezerwowego nr 5 |
| `FM-02` | Wyciek helu 2,5 MPa z mikrokanałów Si3N4/AlN do próżni | Spadek ciśnienia chłodzenia ceramiki i pogorszenie próżni w komorze RF | Wymuszone wyłączenie uszkodzonego silnika | Wysoka | Niskie | Przetwornik ciśnienia ($dp/dt$) oraz różnicowe przepływomierze masowe (< 100 ms) | Zbicie mocy RF w 10 ms; zamknięcie zaworów odcinających helu; przejęcie ciągu przez silnik rezerwowy nr 5 |
| `FM-03` | Pęknięcie zmęczeniowe lutu Ti-Cu-Ag na styku AlN/Si3N4 | Lokalne rozwarstwienie pod naprężeniem CTE 96,6 MPa (wynik WP-4 Pre-CDR) | Wzrost lokalnej temperatury AlN lub mikrowyciek helu | Średnia | Średnie | Rozproszony pirometr optyczny IR na obudowie ceramiki + detektor helu | Obowiązkowy test kwalifikacyjny 500 cykli (`QT-01`), ocena podatnej przekładki Cu-Mo-Cu oraz kontrolowana szybkość narastania mocy 20 K/min |
| `FM-04` | Zwarcie pojedynczego półmostka 1700 V SiC MOSFET w falowniku 704 kHz | Przeciążenie prądowe w danym sub-module RF PPU | Chwilowy spadek mocy RF o 8 do 12% na jednym silniku | Średnia | Średnie | Detekcja desaturacji sterownika bramki (< 2 us) + cewka Rogowskiego na szynie DC | Odcięcie uszkodzonego modułu półprzewodnikowym stycznikiem DC; dostrojenie próżniowego kondensatora L-match; załączenie modułu rezerwowego SiC `N+2` |
| `FM-05` | Łuk próżniowy RF lub multipactor na antenie ICRH lub ekranie Faradaya | Skok mocy odbitej RF ($VSWR > 3$) i lokalna erozja taśm | Chwilowe zgaśnięcie plazmy | Średnia | Średnie | Sprzęgacz kierunkowy mocy odbitej (< 5 us) + optyczna fotodioda łuku | Zablokowanie bramek SiC na 50 ms w celu wygaszenia łuku; łagodny restart RF w 500 ms; 24-prętowy ekran Mo/W obniża pole $E$ przy plazmie o 87,8% |
| `FM-06` | Zablokowanie kriozaworu ciekłego argonu (zamknięty lub otwarty) | Odcięcie dopływu gazu lub niekontrolowany upust zimnego argonu | Utrata 1 silnika lub strata rezerwy paliwa | Wysoka | Niskie | Rozbieżność przepływomierza Coriolisa i ciśnienia komory (< 200 ms) | Szeregowy dwugniazdowy elektrozawór zatrzaskowy przed zaworem proporcjonalnym odcina wyciek; silnik rezerwowy nr 5 przejmuje ciąg |
| `FM-07` | Awaria zimnej głowicy kriochłodziarki pulsacyjnej 40 K | Stopniowy wzrost temperatury magistrali cewek HTS powyżej 42 K | Spadek marginesu prądu krytycznego $I_c$ | Średnia | Niskie | Termometry diodowe Cernox na wszystkich 4 karkasach cewek | Przełączenie magistrali na rezerwową głowicę kriochłodziarki `N+1`; margines wydajności 4,0x utrzymuje cewki poniżej 40 K |
| `FM-08` | Zablokowanie siłownika przegubu wektorowania ciągu (gimbal) | Unieruchomienie silnika pod kątem odchyłki $\le 5^\circ$ | Nieskompensowany moment przechylający lub odchylający | Średnia | Niskie | Zwrotny sygnał rezolwera + błąd prędkości kątowej IMU statku | Kompensacja wektora ciągu trzema pozostałymi silnikami aktywnymi lub wyłączenie zablokowanej jednostki i załączenie silnika nr 5 |

---

## 4. Plan Testów Kwalifikacyjnych i Odbiorczych (QTP / ATP)

Przed podjęciem produkcji pełnowymiarowego egzemplarza lotnego każdy krytyczny podsystem musi przejść sześć ilościowych bramek kwalifikacyjnych.

| ID Testu | Obiekt testowy | Środowisko testowe i profil obciążeń | Ilościowe kryteria zaliczenia | Powiązanie z Pre-CDR / Etapami |
| :--- | :--- | :--- | :--- | :--- |
| `QT-01` | Próbka oraz pełny sektor spajanego kanału helowego AlN/Si3N4 | 500 cykli termicznych od 300 K do 700 K przy ciśnieniu wewnętrznym helu 2,5 MPa oraz strumieniu ciepła $277\text{ kW/m}^2$ | Brak delaminacji w emisji akustycznej; nieszczelność helowa $< 1{,}0 \times 10^{-8}\text{ Pa}\cdot\text{m}^3/\text{s}$; badanie ultradźwiękowe C-scan > 98% powierzchni spoiny | Zamyka ryzyko 96,6 MPa naprężeń CTE z WP-4 (`solver_cht_he_aln.py`) |
| `QT-02` | Zimna masa 4 cewek HTS 40 K (C1 do C4 + tuleja Ti-6Al-4V) | Kriostat próżniowy 40 K; zasilenie prądem 660 A (110% prądu kwalifikacyjnego); wymuszony quench grzałką na cewce C2 przy 600 A | Napięcie zrzutu w granicach $\pm 750\text{ V}$ do masy; punkt gorący < 165 K; brak odkształceń plastycznych tulei Ti (< 0,05%); brak degradacji $I_c$ po 10 zrzutach | Zweryfikowane przez Etap 2 i WP-2 (`solver_quench_buckling.py`) |
| `QT-03` | Antena 2-fazowa ICRH, 24-prętowy ekran Mo/W oraz rdzeń Ag/Cu | Wysoka próżnia ($< 10^{-4}\text{ Pa}$); próba wysokonapięciowa RF 15 kV RMS przy 704 kHz i 2,0 MHz; pomiar transmisji analizatorem VNA | Brak przebić i multipactora przez 10 godzin; zmierzona transmisja $B_\perp \ge 95\%$ przez ekran Faradaya; kalorymetryczne straty wirowe rdzenia $\le 0{,}60\text{ kW}$ | Zweryfikowane przez Etap 3 i WP-3 (`solver_em_icrh.py`) |
| `QT-04` | Strukturalny model kwalifikacyjny silnika na 4-punktowym przegubie Ti | Wstrząsarka elektrodynamiczna 3-osiowa: 8,4 g osiowo, 4,0 g poprzecznie quasi-statycznie + wibracje losowe 5 do 2000 Hz (14,1 gRMS) | Pierwsza częstotliwość drgań własnych > 35 Hz; brak pęknięć ceramiki; przesunięcie osiowości cewek < 0,25 mm | Zweryfikowane przez budżety strukturalne Etapu 2 i 5 |
| `QT-05` | Modułowy układ PPU SiC 3,625 MWe (LLC 10 kV + mostek RF 704 kHz ZVS) | Płyta próżniowo-termiczna o temperaturze wlotu chłodziwa 375 K; 100-godzinna próba przy 3,625 MWe na obciążeniu zastępczym 50 Ohm + test przełączenia `N+2` | Łączna sprawność $\ge 94{,}0\%$; tętnienia szyny 800 V poniżej 1,0%; temperatura złącza SiC $\le 125^\circ\text{C}$; czas przełączenia modułu < 20 ms | Zweryfikowane przez SPICE WP-3 (`solver_spice_ppu.py`) |
| `QT-06` | Przeskalowany silnik plazmowy `SOLOMON-T36-LAB` 3 kW | Uczelniana komora próżniowa (pompowanie $4000\text{ L/s}$, $p_{\text{bg}} < 0{,}05\text{ Pa}$); odpalenia 1 do 5 kW na argonie z diagnostyką Langmuira, B-dot i wagą ciągu | Zweryfikowany współczynnik lustra $1{,}95 \pm 0{,}05$; zmierzony ciąg $36 \pm 5\text{ mN}$ przy 3,0 kW i 85 sccm Ar; potwierdzenie odrywania plazmy sondą B-dot 3-osiową | Zweryfikowane przez `sim/testbed/solver_lab_3kw.py` |

---

## 5. Uczelniane Stanowisko Laboratoryjne 3 kW (`SOLOMON-T36-LAB`, 1 do 5 kW)

Aby umożliwić natychmiastową, niskokosztową walidację eksperymentalną górnej gardzieli magnetycznej, monotonicznej plaży magnetycznej oraz odrywania strumienia w otwartej dyszy magnetycznej `SOLOMON-T36` w standardowych uczelnianych laboratoriach napędu elektrycznego, pakiet CDR v1.0 udostępnia otwarty projekt demonstratora o mocy nominalnej 3,0 kW (zakres regulacji od 1 do 5 kW).

![SOLOMON-T36-LAB Złożenie stanowiska 3 kW i profil pola magnetycznego](../assets/cdr_sheet2_lab_3kw_testbed.png)

### 5.1 Pomost bezwymiarowego skalowania wobec wersji lotnej

| Parametr inżynierski | Baza lotna `SOLOMON-T36` | Stanowisko 3 kW `SOLOMON-T36-LAB` | Fizyczny cel walidacji eksperymentalnej |
| :--- | :---: | :---: | :--- |
| Moc wejściowa RF plazmy | 3,625 MWe (Helicon + ICRH) | 3,0 kW nominalnie (1 do 5 kW Helicon) | Demonstracja wysokogęstej jonizacji argonu w modzie Helicon i dopasowania RF |
| Współczynnik lustra magnetycznego ($B_{\text{choke}} / B_{\text{beach}}$) | 1,98 (3,63 T / 1,83 T) | 1,95 (221,5 mT / 113,5 mT) | Odtworzenie dokładnej topologii gardzieli i plaży magnetycznej |
| Gradient pola za gardzielą | Monotoniczny spadek (`True`) | Monotoniczny spadek (`True`) | Walidacja płynnego przyspieszania ambipolarnego bez pułapkowania jonów |
| Promieniowy odstęp plazmy od ścianki w gardzieli | 33,6 mm (w rurze AlN ID 160 mm) | 20,3 mm (w rurze kwarcowej/AlN ID 60 mm) | Eliminacja rozpylania ścianki i recyklingu neutrali w gardzieli magnetycznej |
| Częstotliwość Helicon i długość dopasowanej anteny | 2,0 MHz / 140 mm | 13,56 MHz ISM / 120 mm | Weryfikacja dyspersji fali Helicon $m = +1$ na standardowym paśmie ISM |
| Sprawność półprzewodnikowego stopnia RF SiC | 96,95% (703,8 kHz ZVS) | 94,8% (13,56 MHz Class-DE) | Walidacja wysokosprawnego napędu SiC MOSFET na zmiennym obciążeniu plazmowym |
| Wydatek argonu i mierzony ciąg | 2,51 g/s Ar -> 110,7 N (4500 s) | 2,53 mg/s (85 sccm) Ar -> 36,0 mN (1452 s) | Wyraźny sygnał ciągu > 30 mN na standardowej wadze wahadłowej |

### 5.2 Harmonogram uzwojeń cewek miedzianych i bilans cieplny

Wszystkie trzy solenoidy (`L1_Helicon`, `L2_Choke`, `L3_Beach`) są nawinięte na niemagnetycznej tulei karkasowej z kompozytu G10-FR4 (ID 82 mm, OD 88 mm) drutem nawojowym OFHC Cu 10 AWG ($6{,}0\text{ mm}^2$) klasy termicznej H (200 C) przekładanym miedzianymi płytami chłodzącymi.

| ID Cewki | Środek osiowy $z_c$ [mm] | Długość uzwojenia [mm] | ID / OD [mm] | Zwoje / Prąd | Napięcie DC / Moc | Masa miedzi [kg] | Pole osiowe $B_z$ [mT] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `L1_Helicon` | 95 | 110 | 96 / 144 | 110 zw. @ 16 A | 2,2 V / 0,04 kW | 2,2 | 42,8 |
| `L2_Choke` | 225 | 80 | 90 / 190 | 325 zw. @ 80 A | 38,1 V / 3,05 kW | 7,7 | 221,5 |
| `L3_Beach` | 355 | 100 | 104 / 176 | 195 zw. @ 60 A | 17,2 V / 1,03 kW | 4,6 | 113,5 |
| **Razem** | **3 cewki** | **460 mm od kołnierza do wylotu** | **Osłona Al 220 mm** | **3 zasilacze programowalne** | **4,11 kW DC** | **14,5 kg** | **Lustro = 1,95** |

Standardowy chłodniczy agregat laboratoryjny o mocy 5 kW i przepływie 6,0 L/min (0,10 kg/s) odprowadza całe 4,11 kW strat cewek przy wzroście temperatury wody o 9,8 K. Rura wyładowcza ze szkła kwarcowego o średnicy wewnętrznej 60 mm i zewnętrznej 66 mm (z opcją zamiany na spiekany AlN do pracy ciągłej przy 5 kW) pracuje przy średnim strumieniu ciepła $11{,}4\text{ kW/m}^2$ i osiąga maksymalną temperaturę ścianki 380 K (znacznie poniżej limitu 600 K).

### 5.3 Audyt pompowania komory próżniowej i diagnostyka strugi

Przepływ argonu 85 sccm (2,53 mg/s) generuje obciążenie gazowe $0{,}1436\text{ Pa}\cdot\text{m}^3/\text{s}$. Przy montażu na kołnierzu ISO-K 250 / DN250 komory z typowym uczelnianym zestawem pomp kriogenicznych lub turbomolekularnych o prędkości 4000 L/s ($4{,}0\text{ m}^3/\text{s}$) równowagowe ciśnienie tła stabilizuje się na poziomie 0,0359 Pa ($2{,}69 \times 10^{-4}\text{ Torr}$). Dla energii wylotowej jonów argonu 42 eV średnia droga swobodna wymiany ładunku $\text{Ar}^+$-Ar (CEX) wynosi 0,29 m, co zapewnia bezkolizyjną strefę strugi za wylotem dyszy ($z = 460\text{ mm}$) dla czterech podstawowych przyrządów diagnostycznych:

1. **Sonda Langmuira z kompensacją RF:** Skanowanie promieniowe i osiowe za płaszczyzną wylotową ($z = 460\text{ do }700\text{ mm}$) w celu mapowania gęstości plazmy $n_e$, temperatury elektronów $T_e$ (cel 8 do 12 eV) oraz ambipolarnego spadku potencjału wzdłuż plaży magnetycznej.
2. **Trójosiowa sonda indukcyjna B-dot:** Pomiar prądów diamagnetycznych w plazmie oraz zaburzenia pola magnetycznego $\Delta \vec{B}$ za wylotem w celu potwierdzenia nadalfvenowskiego odrywania strumienia od linii pola.
3. **Waga ciągu z odwróconym wahadłem (zerowe przemieszczenie):** Pomiar ciągu osiowego w zakresie mocy RF od 1 do 5 kW (36,0 mN nominalnie przy 3,0 kW) z kalibracją submiliniutonową grzebieniem elektrostatycznym lub odważnikami.
4. **Optyczna spektroskopia emisyjna (OES):** Monitorowanie stosunku linii Ar I (811,5 nm) i Ar II (488,0 nm) w celu potwierdzenia skoku do mody niebieskiego rdzenia Helicon oraz weryfikacji braku linii miedzi i krzemu z erozji ścianki.

### 5.4 Wykaz materiałów (BOM), pliki CAD i blokady bezpieczeństwa

- **Kompletny 13-pozycyjny BOM uczelniany (szacowany koszt 21 450 USD):** [BOM_SOLOMON_LAB_3KW.csv](../testbed/BOM_SOLOMON_LAB_3KW.csv)
- **Procedura operacyjna laboratorium (SOP):** [SOP_SOLOMON_LAB_3KW.md](../testbed/SOP_SOLOMON_LAB_3KW.md)
- **Parametryczny obszar CAD 3D oraz pliki STEP/STL:** [cad/testbed/README.md](../../cad/testbed/README.md) (`solomon_lab_3kw_full.step`, `solomon_lab_3kw_cutaway.step` oraz szczelne siatki STL)
- **Wykonywalne solvery fizyki, SPICE RF i obróbki diagnostyki:** [sim/testbed/solver_lab_3kw.py](../../sim/testbed/solver_lab_3kw.py), [sim/testbed/lab_electronics_spice.py](../../sim/testbed/lab_electronics_spice.py), [sim/testbed/lab_13p56mhz_class_de.cir](../../sim/testbed/lab_13p56mhz_class_de.cir) oraz [sim/testbed/diagnostics/lab_diagnostics_pipeline.py](../../sim/testbed/diagnostics/lab_diagnostics_pipeline.py)

Obowiązkowe blokady bezpieczeństwa przed załączeniem zasilaczy RF i magnesów:

1. Zamknięcie anteny Nagoya-III 13,56 MHz, skrzynki dopasowania L-match z kondensatorami próżniowymi oraz przepustu koncentrycznego w uziemionej aluminiowej klatce Faradaya z wyłącznikami krańcowymi drzwi.
2. Sprzężenie wszystkich trzech zasilaczy DC cewek oraz generatora RF 3 kW z czujnikiem przepływu wody chłodzącej ($\ge 4{,}5\text{ L/min}$) oraz termoparami typu K na karkasach cewek (wyłączenie przy 110 C).
3. Sprzężenie zezwolenia na emisję RF z próżniomierzem Pirani/Penninga ($p < 0{,}2\text{ Pa}$) oraz zabezpieczeniem mocy odbitej na sprzęgaczu kierunkowym ($P_{\text{ref}} > 300\text{ W}$).
4. Zastosowanie czujnika niedoboru tlenu w pomieszczeniu laboratoryjnym przy pracy z butlami sprężonego argonu w zamkniętych komorach badawczych.
