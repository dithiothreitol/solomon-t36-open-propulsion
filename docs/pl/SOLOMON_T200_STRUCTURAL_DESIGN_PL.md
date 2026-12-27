# SOLOMON-T200-EM: Szczegółowy model 3D CAD i projekt konstrukcyjny

**Identyfikator dokumentu:** `SOL-T200-STR-PL`  
**Wersja:** 1.5.0 (Otwarty projekt konstrukcyjny na licencji `CERN-OHL-P v2`)  
**Wersja angielska:** [SOLOMON_T200_STRUCTURAL_DESIGN_EN.md](../en/SOLOMON_T200_STRUCTURAL_DESIGN_EN.md)  
**Licencja sprzętowa:** `CERN-OHL-P v2`  
**Licencja dokumentacji:** `CC-BY-SA-4.0`

![Bezpośredni render 3D przekroju B-Rep silnika SOLOMON-T200-EM](../assets/solomon_t200_em_3d_cutaway.png)

## 1. Architektura mechaniczna i pakiet plików 3D CAD

Niniejszy dokument zawiera kompletny projekt mechaniczny i wytrzymałościowy dla gotowego do budowy, modularnego silnika `200 kWe` `SOLOMON-T200-EM` ([SOLOMON_T200_TRL_DESIGN_PL.md](SOLOMON_T200_TRL_DESIGN_PL.md)). Każda ścieżka obciążeń, połączenie śrubowe, rozpórka kriogeniczna oraz położenie środka masy zostały zweryfikowane obliczeniowo w [solver_t200_structural.py](../../sim/trl_flight_200kw/solver_t200_structural.py) i zamodelowane jako rzeczywiste bryły OpenCASCADE B-Rep w [cad/t200/](../../cad/t200/README.md).

- **Złożenia 3D B-Rep:** `cad/t200/exports/solomon_t200_em_full.step` (`2,20 MB`), `solomon_t200_em_cutaway.step` (`2,29 MB`), szczelne siatki `STL` oraz bezserwerowy interaktywny podgląd WebGL `cad/t200/viewer_t200_3d.html` z włączaniem warstw.
- **Lista materiałowo-technologiczna (BOM):** 22-pozycyjny wykaz części w [BOM_SOLOMON_T200_EM.csv](../t200/BOM_SOLOMON_T200_EM.csv) o łącznej masie `300,0 kg` (`1,50 kg/kWe`).
- **Granica otwartej nauki:** Zgodnie z `CONTRIBUTING.md`, pakiet obejmuje geometrię referencyjną, zweryfikowane ścieżki obciążeń, dobór śrub i procesy technologiczne, natomiast szczegółowe łańcuchy tolerancji GD&T pod konkretne obrabiarki oraz receptury pieców próżniowych pozostają po stronie wykonawcy prototypu.

![Arkusz 1 Rysunek złożeniowy ISO silnika SOLOMON-T200-EM](../assets/t200_sheet1_assembly_cross_section.png)

## 2. Właściwości masowe, środek masy i tensor bezwładności

Oddolna integracja wszystkich 14 podzespołów mechanicznych wyznacza dokładne parametry interfejsowe dla statku:

- **Masa całkowita modułu:** `300,0 kg` (`1,50 kg/kWe`, w tym `33,5 kg` przedziału PPU SiC 600 V oraz `22,5 kg` dla `3x` lotnych kriochłodziarek `Air Liquide LPTC-NG`).
- **Zimna masa kriogeniczna `45 K`:** `128,0 kg` (`4x` uzwojenia REBCO + karkasy z kołnierzami Ti-6Al-4V + tuleje ściskane + `12x M10` pręty ściągające A286).
- **Osiowy środek masy (`z_CoM`):** `634,1 mm` od bazy czołowej (`z = 0`), zgrany z płaszczyzną 4-punktowego pierścienia gimbala (`z_gimbal = 635,0 mm`) z dokładnością **`0,9 mm`**.
- **Główne momenty bezwładności (względem CoM):** `I_xx = I_yy = 46,2 kg*m^2`, `I_zz = 13,1 kg*m^2`.

## 3. Zweryfikowane przypadki obciążeń i współczynniki bezpieczeństwa

![Arkusz 2 Detale węzłów konstrukcyjnych SOLOMON-T200-EM](../assets/t200_sheet2_structural_details.png)

Wszystkie węzły konstrukcyjne zostały sprawdzone dla obciążeń startowych NASA GEVS (`8,4 g` osiowo, `4,0 g` poprzecznie, współczynnik plastyczności `1,25`, zniszczenia `1,40`), próżni naziemnej (`1,0 bar` ciśnienia zewnętrznego), skurczu kriogenicznego `300 K -> 45 K`, przyciągania międzycewkowego Lorentza `69,2 kN` oraz próby ciśnieniowej płaszcza chłodzącego `1,2 MPa` (`1,5x MEOP`):

| Podzespół konstrukcyjny | Przypadek obliczeniowy | Wyliczone naprężenie / wynik | Wartość dopuszczalna | Zapas bezpieczeństwa |
| :--- | :--- | :--- | :--- | :---: |
| 4-punktowe czopy gimbala Ti-6Al-4V (`4x` Ø22 mm) | Start `8,4 g` osiowo + `4,0 g` poprzecznie (nierównomierność `1,15x`) | Ścinanie `16,1 MPa`; docisk `34,8 MPa` | `508 MPa` na ścinanie (`Ti-6Al-4V`) | **`31,5x`** |
| Zewnętrzny kriostat Ti-6Al-4V (`OD 590 mm`, `t = 5 mm`) | Zginanie i ściskanie startowe (NASA SP-8007) | Naprężenie osiowe `3,7 MPa` | Wyboczenie NASA SP-8007 | **`212,9x`** |
| Zewnętrzny kriostat próżniowy | Test próżniowy na Ziemi (`101,3 kPa` ciśnienia zewnętrznego) | Ciśnienie zewnętrzne `0,101 MPa` | Wyboczenie zewnętrzne `0,93 MPa` | **`9,2x`** |
| `6x` rozpórki G10-FR4 V-truss (`OD 28 / ID 23 mm`, `42 deg`) | Obciążenie startowe zimnej masy `128 kg`, drgania i przewodzenie `45 K` | `52,9 MPa`; `f_ax = 114,6 Hz`, `f_lat = 73,0 Hz`; `Q_45K = 0,26 W` | Wyboczenie Eulera; `f_1 > 55 Hz`; `Q <= 0,50 W` | **`6,4x` wyboczenie** |
| Tuleja ściskana `45 K` (`M2-M3`, `8 mm` Ti-6Al-4V) | Przyciąganie Lorentza `69,2 kN` na pełnych kołnierzach bobin | Ściskanie `7,7 MPa` | Wyboczenie NASA SP-8007 | **`338x`** |
| `12x M10` pręty ściągające A286 zimnej masy | Naciąg ciepły `10,0 kN` + skurcz różnicowy `300 K -> 45 K` | Naciąg zimny `14,5 kN/pręt` (`250 MPa`) | `690 MPa` granica plastyczności (`A286`) | **`2,76x`** |
| `24x M10` śruby kołnierzy próżniowych A286 | Docisk uszczelki metalicznej Helicoflex (`R = 296 mm`) | Łączny docisk `480 kN` vs wymagane `335 kN` | `690 MPa` śruby; `>= 1,30x` docisk | **`2,00x` śruby / `1,43x` uszczelka** |
| Płaszcz chłodzący `0,8 MPa` Si3N4/Mo | Próba ciśnieniowa `1,2 MPa` (`1,5x MEOP`, ASME / NASA-STD-5019) | Naprężenie obwodowe `25,5 MPa` | `450 MPa` wytrzymałość Si3N4 | **`17,6x`** |

## 4. Kluczowe usprawnienia mechaniczne wprowadzone po audycie

1. **Karkasy cewek z pełnymi kołnierzami i prętami A286:** Wszystkie cztery uzwojenia REBCO (`M1` do `M4`) spoczywają w frezowanych karkasach Ti-6Al-4V z kołnierzami `8 do 10 mm`. Tuleja `M2-M3` (`8 mm`) przenosi `69,2 kN` na pełnej powierzchni kołnierzy, a większy skurcz prętów A286 względem tytanu podczas chłodzenia samoczynnie zwiększa docisk pakietu w `45 K`.
2. **Odseparowane elektrycznie fazy anteny ICRH:** Faza A (`0 / 180 deg`, `r = 93,0 do 97,5 mm`) i Faza B (`90 / 270 deg`, `r = 99,0 do 103,5 mm`) są fizycznie rozdzielone promieniowo (`1,5 mm` przerwy) i osiowo (`15 mm` przesunięcia pierścieni), eliminując zwarcie międzyfazowe i wyprowadzając zasilanie przez dwa osobne przepusty koncentryczne RF.
3. **Szczelne przejścia stożkowe:** Zarówno spiekana tuleja AlN (`4 mm`), jak i stopniowany ciepły rdzeń kriostatu posiadają ciągłe przejścia stożkowe między sekcjami Helicon, gardzieli, ICRH i dyszy.
4. **Rurowe rozpórki G10-FR4 o wysokim $D/t$:** Zastosowanie sześciu rur kompozytowych `OD 28 / ID 23 mm` pod kątem `42 deg` wynosi pierwszą częstość poprzeczną zimnej masy do `73,0 Hz` (bezpiecznie ponad pasmem drgań rakiety nośnej `15 do 35 Hz`), daje zapas `6,4x` na wyboczenie przy `8,4 g / 4,0 g` oraz ogranicza dopływ ciepła w `45 K` do `0,26 W` dzięki odprowadzeniu pośredniemu do ekranu `140 K`.
