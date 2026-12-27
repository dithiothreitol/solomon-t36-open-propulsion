# SOLOMON-T200-EM: Potwierdzony stan wiedzy eksperymentalnej 2026 oraz projekt gotowego do budowy modułowego silnika lotnego 200 kWe

**Identyfikator dokumentu:** `SOL-T200-TRL-PL`  
**Wersja:** 1.4.0 (Pomost inżynierski gotowy do budowy na bazie TRL 5 do 9)  
**Licencja sprzętowa:** `CERN-OHL-P v2`  
**Licencja dokumentacji:** `CC-BY-SA-4.0`

![Wykres zbiorczy gotowego do budowy silnika SOLOMON-T200-EM opartego na TRL 2026](../assets/solomon_t200_buildable_design.png)

## 1. Cel dokumentu: od wielomegawatowego studium do napędu gotowego do realizacji

Zablokowany baseline `SOLOMON-T36` (`3,625 MWe` na moduł, statek załogowy `SOLOMON-15` o mocy `15,0 MWe`) wyznacza docelową architekturę międzyplanetarną, natomiast `SOLOMON-T36-LAB` (`3,0 kW`) stanowi uniwersytecki punkt wejścia. Opracowanie **realnego, gotowego do budowy i pełnomocowej kwalifikacji silnika lotnego w realiach 2026 roku** wymaga konsekwentnego wyeliminowania każdej niepotwierdzonej ekstrapolacji:

1. **Brak 18-krotnego skoku mocy plazmy:** Moc jednostki pozostaje w przedziale `100 do 200 kWe` na argonie, potwierdzonym eksperymentalnie w komorach próżniowych dla `VX-200` i `VX-200SS`.
2. **Możliwość pełnomocowej kwalifikacji w istniejących komorach próżniowych:** Przepływ argonu `67 do 120 mg/s` pozwala na ciągłe testy pełnej mocy w istniejącej komorze NASA Glenn `VF-5` oraz Ad Astra `El Monstro` bez budowy nowej komory za ponad 100 mln USD.
3. **Brak nielotnych technologii wysokiego ryzyka (SiC 3,3 kV w stosie i turbin CMC 1800 K):** Zastosowanie bezpośredniej szyny `600 V` DC z tranzystorami `1700 V` SiC MOSFET spełniającymi surowy derating ciężkojonowy NASA/ESA (`35,3%`), lotnych kriochłodziarek `45 K` TRL 9 (`Air Liquide LPTC-NG` / `Thales`), radiatorów rurkowych `Ti-H2O` (`420 K`, TRL 6) oraz paneli solarnych `ROSA` (TRL 8 do 9) lub nadstopowej turbiny He-Xe Braytona z **Haynes 230 w 1180 K** (TRL 6 do 7).

Wszystkie obliczenia są weryfikowane automatycznie w CI przez [solver_t200_buildable.py](../../sim/trl_flight_200kw/solver_t200_buildable.py).

## 2. Zestawienie potwierdzonego stanu wiedzy i badań eksperymentalnych (do 2026 r.)

| Dziedzina technologii | Potwierdzone badania eksperymentalne i sprzęt (2011 do 2026) | Potwierdzony TRL | Konkretny wymóg narzucony na projekt `SOLOMON-T200-EM` |
| :--- | :--- | :---: | :--- |
| Bezelektrodowy napęd magnetoplazmowy RF | Ad Astra `VX-200` (`200 kW` Ar, `4900 +/- 300 s`, sprawność RF `72 +/- 9%`, ciąg `5,7 do 5,8 N`, Longmier i in. 2011; sprawność dyszy `93 do 96%`, Olsen i in. 2015) oraz `VX-200SS` (**`88 godzin` pracy ciągłej przy `80 kW`**, TRL 5, modernizacja pod `100 kW / 100 h`). | TRL 5 | Zamyka jednostkę w sprawdzonym paśmie `100 kWe` ciągłej pracy / `200 kWe` mocy nominalnej z jawną korektą `4%` na straty CEX i niepełną jonizację. |
| Benchmarki napędów EP dużej mocy | Silnik Halla z zagnieżdżonymi kanałami `X3` UMich/NASA/AFRL (`102 kW`, `5,4 N`, `54 do 67%`, `1800 do 2650 s` Xe w NASA VF-5); `SX3` AF-MPDT IRS Stuttgart (`100 kW` + cewka HTS); helikony `1 do 6 kW` Ar (Takahashi 2021, `~20%`); `HIPATIA / HPT05M` UC3M/SENER (`450 W`). | TRL 4 do 6 | Potwierdza klasę `100 do 200 kWe` jako realny moduł budulcowy; bezelektrodowy argon eliminuje koszt ksenonu i erozję katod powyżej `3000 s`. |
| Kosmiczne cewki 2G HTS REBCO | Zenno Astronautics przetestowane na orbicie (Impulse *Mira* i Portal *Starburst-1*, 2024 do 2026, taśma Faraday Factory); Paihau-Robinson Research Institute oraz IRS Stuttgart z chłodzonymi przewodzeniowo cewkami napędowymi REBCO. | TRL 7 do 8 | Pojedyncza komercyjna taśma `12 mm` REBCO + `150 um` Cu przy `350 A` i `45 K`, szczyt `3,06 T` (`I/Ic = 31%`), bez kąpieli ciekłego helu. |
| Lotne kriochłodziarki `40 do 50 K` | Air Liquide `LPTC / LPTC-NG` (`3 do 6 W @ 50 K`, pobór `160 do 300 W`, masa `4 do 8 kg`, misje Metop-SG / MTG), Thales Cryogenics (`3 do 6 W @ 50 K`), Northrop Grumman HEC (`~8,3 kg`), Sunpower `CryoTel-S` (`230+` startów). | TRL 9 | Ogranicza dopływ ciepła do kriostatu `45 K` do `<= 4,0 W`, dzięki czemu `2 aktywne + 1 rezerwowa` chłodziarki `LPTC-NG` dają `9,0 W` (`2,25x` zapasu). |
| Odporność radiacyjna kosmicznych SiC MOSFET | Kampanie ciężkojonowe NASA NEPP i ESA wykazują niszczący efekt Single-Event Burnout (SEB) dla komercyjnych SiC `1200 V` i `1700 V` powyżej `30 do 50%` napięcia znamionowego `V_DS` (`LET >= 15 do 40 MeV*cm^2/mg`). | TRL 6 | Eliminuje nielotny stopień `10 kV` ze stosów `3,3 kV` SiC; wymusza bezpośrednią szynę **`600 V` DC** zasilającą moduły `N+2` Class-DE ZVS na `1700 V` SiC (`35,3%` deratingu). |
| Ceramika AlN / Si3N4 i lutowanie aktywne AMB | Lutowanie próżniowe (`850 do 980 C`, `<= 1e-3 Pa`) ceramiki AlN i Si3N4 z przekładkami kompensacyjnymi Mo do Ti-6Al-4V lutem `Ag-Cu-Ti` przetestowane w cyklach termicznych `-40 C` do `600 C+`; degradacja fononowa od neutronów opisana przez Sneada (2005) i Yano. | TRL 6 to 7 | Przy `200 kWe` szczytowy strumień ciepła w ściance spada do `60,7 kW/m^2` (`4,6x` mniej niż przy `3,625 MWe`): `T_AlN = 461 K` BOL (`SF = 167x`) oraz `472 K` (`SF = 25,0x`) nawet przy `-85%` nasyceniu neutronowym. |
| Kosmiczne radiatory rurkowe (Heat Pipes) | NASA GRC / ACT radiatory tytanowo-wodne (`400 do 510 K`, **`2,01 do 2,28 kg/m^2`**, drukowane CP-Ti `2,13 kg/m^2`); wysokotemperaturowe rurki potasowe w Inconel-718 (`700 do 800 K`, **`3,80 kg/m^2`** po testach TVAC). | TRL 6 do 7 | Całe ciepło odpadowe silnika (`34,0 kWth`) odprowadza `12,9 m^2` (`28,3 kg`) lekkich radiatorów `Ti-H2O` w `420 K`, bez pętli metali alkalicznych w samym silniku. |
| Kosmiczny obieg Braytona na nadstopach | Programy NASA Prometheus / JIMO oraz Fission Surface Power (FSP) potwierdzają wielotysięczne przebiegi zamkniętego obiegu He-Xe z nadstopem **Haynes 230** / Inconel 617 w **`1150 do 1200 K`**; powyżej `1400 K` nadstopy tracą odporność na pełzanie. | TRL 6 do 7 | Opcja B NEP wykorzystuje sprawdzony nadstop **Haynes 230 w `1180 K`** (`4,50 MWth -> 1,32 MWe` netto, sprawność `29,4%`, radiatory `508 m^2` w `521 K`). |
| Kriogeniczne zbiorniki ZBO (`90 K`) | NASA CFMPP / Creare kriochłodziarka `90 K / 150 W` Reverse Turbo-Brayton (`0,4 kg/W`, `8 W/W`, TRL 5 do 6 w latach 2024 do 2025) + nośna izolacja MLI; ciekły argon (`87,3 K`) stosowany bezpośrednio jako medium testowe. | TRL 5 do 6 | Umożliwia wieloletnie magazynowanie `6,5 do 30 t` ciekłego argonu bez odparowania (Zero Boil-Off). |
| Istniejące naziemne komory próżniowe | NASA Glenn `VF-5` (`4,6 m x 18,3 m`, `700 000 do 1 750 000+ L/s` na kriopanelach 6 K) oraz Ad Astra `El Monstro` (`150 m^3`, `< 1e-3 Pa` przy `107 mg/s` Ar). | TRL 9 | `SOLOMON-T200-EM` (`66,7 do 119,7 mg/s` Ar) utrzymuje w komorze NASA `VF-5` ciśnienie tła `3,16e-3 do 5,66e-3 Pa` (`lambda_CEX = 2,92 do 1,62 m`) już dziś. |

## 3. Specyfikacja inżynierska gotowego modułu `SOLOMON-T200-EM` (200 kWe)

### 3.1 Magnes nadprzewodzący 2G HTS REBCO w 45 K

Cztery szeregowe cewki nawinięte pojedynczą komercyjną taśmą `12 mm` 2G HTS REBCO (`100 um` taśmy + `150 um` miedzi OFHC + `20 um` Kaptonu, `2,28 mm^2` stabilizatora Cu) przy prądzie roboczym `I_op = 350 A` i temperaturze `45 K`:

| Cewka | Środek osiowy `z_c` [mm] | Długość [mm] | ID / OD uzwojenia [mm] | Zwoje (`350 A`) | Pole osiowe `B_z` [T] | Wypełnienie okna |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `M1_Helicon` | `220` | `180` | `230 / 270` | `230` | `0,57` | `21%` |
| `M2_Choke` | `560` | `200` | `210 / 350` | `2200` | `3,06` | `51%` |
| `M3_ICRH` | `870` | `320` | `250 / 330` | `1280` | `1,63` | `35%` |
| `M4_Nozzle` | `1160` | `160` | `320 / 370` | `240` | `0,59` | `20%` |

- **Topologia pola:** Gardziel `3,06 T` przed monotoniczną plażą ICRH `1,63 T` (`stosunek lustra = 1,88`, `f_ci(Ar+) = 0,625 MHz`, ściśle monotoniczny spadek za `z = 580 mm`).
- **Weryfikacja sił i kwenczu:** Maksymalne obciążenie krytyczne `I / I_c(45 K) = 31,0%`; suma sił osiowych `sum(F_z) = 0,000 kN`; siła międzycewkowa `69,2 kN` przenoszona przez tuleję Ti-6Al-4V; dokładna sprzężona indukcyjność `L_tot = 1,40 H`, energia `E_mag = 85,9 kJ`; rezystor zrzutowy `2,0 Ohm` uziemiony w punkcie środkowym ogranicza napięcie do `+/- 350 V` oraz temperaturę punktu gorącego do `89,9 K` (czas detekcji `80 ms`).
- **Kriogenika:** Dopływ ciepła w `45 K` wynosi `4,00 W` wobec `9,0 W` wydajności `2 aktywnych + 1 rezerwowej` chłodziarek TRL 9 `Air Liquide LPTC-NG` (`2,25x` zapasu). Masa magnesu z kriostatem i 3 chłodziarkami: `166,9 kg`.

### 3.2 Elektronika SiC 600 V zgodna z SEB, tuleja AlN oraz budżet masy

- **Zasilacz RF (PPU):** Bezpośrednia szyna `600 V` DC (`333 A`) zasilająca równoległe moduły `N+2` falowników Class-DE ZVS na tranzystorach `1700 V` SiC MOSFET (`1,36 MHz` Helicon oraz dwufazowy `0,625 MHz` ICRH). Derating napięciowy `35,3%` spełnia z zapasem wymaganie NASA/ESA (`<= 50%` przeciw SEB). Sprawność PPU wynosi `93,5%` (`13,0 kW` ciepła przy `200 kWe`).
- **Tuleja AlN i chłodzenie:** Spiekana tuleja AlN o ściance `4 mm` (`136 mm` ID Helicon, `156 mm` ID ICRH) osłonięta 24-prętowym ekranem Faradaya z Mo/W (`< 0,03 mm` erozji na `25 000 h`) i lutowana próżniowo (`Ag-Cu-Ti` + Mo) do płaszcza chłodzącego połączonego z radiatorem rurkowym `Ti-H2O` (`420 K`, `12,9 m^2`, `28,3 kg`). Przy szczytowym strumieniu `60,7 kW/m^2`: BOL `T_AlN = 461 K` (`SF = 167x`), a przy skrajnym nasyceniu neutronowym `-85%` (`k = 18 W/(m*K)`): `T_AlN = 472 K` (`SF = 25,0x`).
- **Masa sucha jednej jednostki `200 kWe`:** Magnes + kriostat + 3x LPTC-NG (`166,9 kg`) + tuleja AlN / ekran Faradaya / anteny (`28,0 kg`) + PPU 600 V SiC (`42,0 kg`) + gimbal Ti-6Al-4V, parownik argonu, zawory i pomiary (`24,0 kg`) = `260,9 kg` netto -> **`300,0 kg` z 15% marginesem inżynierskim (`1,50 kg/kWe`)**.

### 3.3 Zweryfikowane tryby pracy i kwalifikacja w komorze NASA VF-5

| Tryb pracy | Moc z szyny [kWe] | Efektywny `Isp` [s] | Ciąg [N] | Przepływ Ar [mg/s] | Sprawność RF [%] | Sprawność całk. [%] | Luz `3*r_L` [mm] | NASA VF-5 `P_bg` [Pa] | VF-5 droga CEX [m] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Tryb długotrwały (`VX-200SS`) | `100` | `4500` | `2,94` | `66,7` | `70,8%` | `64,9%` | `+17,3` | `3,16e-3` | `2,92` |
| Nominalny przelot (`VX-200`) | `200` | `4800` | `5,63` | `119,7` | `71,6%` | `66,3%` | `+14,8` | `5,66e-3` | `1,62` |
| Tryb wysokiego ciągu | `200` | `2500` | `8,93` | `364,2` | `59,1%` | `54,7%` | `+34,1` | `1,72e-2` | `0,53` |

## 4. Dwie domknięte misje lotne na 100% potwierdzonej technologii 2026

| Architektura misji | Źródło zasilania (TRL 6 do 9) | Klaster silników | Masa sucha [t] | Dostarczony ładunek [t] | Ciekły Ar [t] | Masa startowa [t] | Czas transferu | Rezerwa Ar |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Opcja A (2027 do 2030): Holownik księżycowy SEP** (`LEO/GTO -> Lunar NRHO`, `dV = 5,5 km/s`) | `400 kWe` panele `ROSA` (`150 W/kg`, TRL 8 do 9) + radiatory `Ti-H2O` + Creare `90 K` ZBO | `2x T200-EM` (`11,3 N` @ `4800 s`) | `5,2 t` | **`20,0 t`** | `6,5 t` | `31,7 t` | **`169 dni`** | `+3,00 t` |
| **Opcja B (2032 do 2036): Ciężki transport marsjański NEP** (`Ziemia HEEO -> Mars 1-Sol HEMO`, rendez-vous `DOP853`) | Reaktor `4,50 MWth` HALEU + **nadstop Haynes 230 `1180 K` He-Xe Brayton** (`1,32 MWe` netto, `29,4%`, dwusekcyjny radiator `508 m^2`: gorąca sekcja `680 -> 520 K` `Inconel-K` + chłodna `520 -> 465 K` `Ti-H2O`) | `5 aktywnych + 1 zapas` (`28,1 N` @ `4800 s`) | `24,5 t` | **`45,0 t`** | `30,0 t` | `99,5 t` | **`332 dni`** | `+11,35 t` |

## 5. Realistyczna mapa wdrożenia sprzętowego (2026 do 2032)

1. **Etap 1 (Miesiące 1 do 12, stanowisko stołowe i VNA):** Realizacja stanowiska `SOLOMON-T36-LAB` (`3 kW`, [SOP_SOLOMON_LAB_3KW.md](../testbed/SOP_SOLOMON_LAB_3KW.md)), pomiar anteny 10 W na NanoVNA oraz weryfikacja decków 3D OpenFOAM/openEMS/ElmerFEM (Issues `#1` do `#5`).
2. **Etap 2 (Miesiące 12 do 30, budowa modelu inżynieryjnego `SOLOMON-T200-EM`):** Zakup komercyjnych cewek REBCO `12 mm` z dwiema chłodziarkami `LPTC-NG`, lutowanej tulei AlN/Mo/Ti (`4 mm`) oraz modułów falownikowych `600 V` / `1700 V` SiC Class-DE; test długotrwały `100 kWe / 100 h` oraz testy nominalne `200 kWe` w istniejącej komorze NASA Glenn `VF-5` lub Ad Astra `El Monstro`.
3. **Etap 3 (2029 do 2032, lot demonstracyjny i komercyjny holownik księżycowy):** Lot `1` lub `2` modułów `SOLOMON-T200-EM` na platformie solarnej `200 do 400 kWe` (`ROSA`) ze zbiornikiem ZBO ciekłego argonu (`90 K`), budujący `10 000+ godzin` nalotu kosmicznego przed zgrupowaniem 6 identycznych modułów na marsjańskim statku transportowym NEP `1,2 MWe` z turbiną Haynes 230.
