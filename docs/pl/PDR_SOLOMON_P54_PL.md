# Towarzyszący Projekt Wstępny (PDR): Moduł Energetyczny SOLOMON-P54 (53,6 MWth / 15,0 MWe)

Platforma: jądrowo-elektryczny statek marsjański SOLOMON-15 (szyna 15,0 MWe netto zasilająca cztery aktywne silniki SOLOMON-T36 o łącznym poborze 14,50 MWe oraz 0,50 MWe systemów pokładowych).
Skrypt weryfikacyjny: `sim/python/solomon_sim/p54_reactor_brayton.py`.
Wersja angielska dokumentu: [PDR_SOLOMON_P54_EN.md](../en/PDR_SOLOMON_P54_EN.md).
Główny dokument PDR silnika: [PDR_SOLOMON_T36_PL.md](PDR_SOLOMON_T36_PL.md).

## 1. Zakres i granice otwartej nauki

Niniejszy dokument towarzyszący definiuje zamknięty termodynamicznie projekt koncepcyjny modułu energetycznego SOLOMON-P54 współpracującego z klastrem napędowym SOLOMON-T36. Wszystkie obliczenia opierają się wyłącznie na otwartych równaniach termodynamiki, publicznie dostępnej literaturze NASA dotyczącej reaktorów kosmicznych (SP-100, Prometheus/JIMO, DRA 5.0) oraz jawnych granicach temperaturowych kompozytów ceramicznych (CMC) i stopów ogniotrwałych. Dokument nie zawiera zastrzeżonych specyfikacji wytwarzania ani wzbogacania paliwa jądrowego.

## 2. Termodynamika zamkniętego obiegu Braytona na mieszaninie He-Xe

SOLOMON-P54 wykorzystuje reaktor prędki chłodzony gazem o mocy cieplnej 53,6 MWth sprzężony z czterema równoległymi zamkniętymi obiegami Braytona z regeneracją (3,75 MWe netto na blok). Czynnikiem roboczym jest jednoatomowa mieszanina helu i ksenonu o masie molowej $M = 40\text{ g/mol}$ ($\gamma = 5/3$, $c_p = 519,65\text{ J/(kg}\cdot\text{K)}$), łącząca wysoką przewodność cieplną ze zwartą konstrukcją turbomaszyny.

Weryfikacja termodynamiczna w skrypcie `p54_reactor_brayton.py` wykazała ścisłe sprzężenie Carnota między temperaturą na wlocie do turbiny $T_3$, sprawnością netto $\eta_{\text{net}} \ge 28\%$ oraz efektywną temperaturą radiatora $T_{\text{rad,eff}} = 850\text{ K}$. Ponieważ praca sprężarki pochłania około dwie trzecie pracy turbiny w zamkniętym obiegu gazowym, jednoczesne uzyskanie $\eta_{\text{net}} = 28\%$ oraz radiatora 850 K wymaga stosunku $T_3 / T_1 \ge 2,30$, niskiego sprężu $PR = 1,70$ oraz rekuperatora o wysokiej skuteczności ($\varepsilon_{\text{rec}} = 0,95$).

| Parametr | P54-A (Wariant bazowy statku) | P54-B (Analiza wrażliwości 1450 K) |
| :--- | :---: | :---: |
| Technologia turbiny | Chłodzony błonowo SiC/SiC CMC lub W-Re | Niechłodzony stop Mo-TZM lub ODS |
| Moc cieplna rdzenia $P_{\text{th}}$ | 53,6 MWth | 53,6 MWth |
| Wlot sprężarki $T_1$ | 765 K | 580 K |
| Wylot sprężarki $T_2$ | 968 K ($PR = 1,70$, $\eta_c = 89\%$) | 755 K ($PR = 1,80$, $\eta_c = 88\%$) |
| Wlot reaktora $T_6$ (za rekuperatorem) | 1474 K ($\varepsilon_{\text{rec}} = 95\%$) | 1163 K ($\varepsilon_{\text{rec}} = 94\%$) |
| Wlot turbiny $T_3$ | 1800 K | 1450 K |
| Wylot turbiny $T_4$ | 1501 K ($\Delta P/P = 3,5\%$, $\eta_t = 92,5\%$) | 1189 K ($\Delta P/P = 4,0\%$, $\eta_t = 91,5\%$) |
| Wlot chłodnicy gazu $T_5$ | 995 K | 781 K |
| Wydatek He-Xe na blok (4 aktywne obiegi) | 79,2 kg/s | 89,9 kg/s |
| Moc elektryczna netto $P_e$ ($\eta_{\text{net}}$) | 15,14 MWe (28,2%) | 15,35 MWe (28,6%) |
| Ciepło odrzucane do radiatora $Q_{\text{rej}}$ | 38,46 MWth | 38,25 MWth |
| Efektywna temperatura radiatora $T_{\text{rad,eff}}$ | 852 K | 653 K |
| Wymagana powierzchnia radiatora głównego | 859 m2 (budżet 872 m2) | 2479 m2 (+1607 m2 narzutu) |

### Kluczowy wniosek termodynamiczny przed etapem CDR

Wariant P54-A zamyka bilans cieplny wewnątrz zablokowanej powierzchni radiatorów statku SOLOMON-15 (859 m2 wobec 872 m2 zaplanowanych w Etapie 5) i dostarcza 15,14 MWe mocy elektrycznej netto. Osiągnięcie $T_3 = 1800\text{ K}$ wymaga ogniotrwałych elementów paliwowych UN/W-Re oraz stopni turbinowych z kompozytu SiC/SiC CMC chłodzonych upustem He-Xe ze sprężarki ($T_2 = 968\text{ K}$). Jeżeli kwalifikacja materiałowa CDR ograniczy temperaturę wylotową reaktora do 1450 K (P54-B), utrzymanie 28% sprawności obiegu Braytona obniża $T_{\text{rad,eff}}$ do 653 K i zwiększa powierzchnię radiatora głównego do 2479 m2 (+17 t masy radiatorów). Głównym wariantem rezerwowym dla niższej temperatury rdzenia pozostaje izotermiczny obieg Rankine'a na parach potasu ($T_{\text{par}} = 1480\text{ K}$, $T_{\text{skrap}} = 870\text{ K}$).

## 3. Bilans wypalenia paliwa i osłona radiacyjna

- **Zapas wypalenia rdzenia:** Przy ciągłej mocy 53,6 MWth produkcja energii cieplnej przez pięć lat pracy z pełną mocą (pięć autonomicznych 364-dniowych misji na Marsa) wynosi 97 887 MWd. Przyjmując 0,95 MWd na gram rozszczepionego U-235, całkowite zużycie U-235 wynosi 103,0 kg. Dla koncepcyjnego wsadu 3,40 t metalu ciężkiego w postaci azotku uranu HALEU 19,75% (671,5 kg początkowego U-235) pięć lat pełnej mocy odpowiada wypaleniu 3,03% metalu ciężkiego, co mieści się bezpiecznie poniżej limitu 8% dla prętów paliwowych reaktorów prędkich.
- **Stożkowa osłona cieniowa W/LiH:** Umieszczona bezpośrednio przed zbiornikiem ciśnieniowym reaktora wielowarstwowa osłona z 22 cm wolframu (tłumienie promieniowania gamma) oraz 75 cm wodorku litu (moderacja i wychwyt neutronów prędkich) osłania habitat sześcioosobowej załogi oddalony o 70 m kratownicą węglową. Tłumienie geometryczne ($1/70^2$) połączone z osłabieniem wykładniczym ($1,9 \times 10^{-5}$ z uwzględnieniem współczynnika rozproszenia na kratownicy 1,5x) ogranicza dawkę od reaktora w habitacie do 20,3 mSv/rok, znacznie poniżej limitu zawodowego 50 mSv/rok.

## 4. Budżet masy i integracja ze statkiem SOLOMON-15

Wszystkie wartości masowe modułu SOLOMON-P54 zachowują ścisłą zgodność z bilansem Etapu 5 (`sim/stage5_integration_crossaudit.ps1` oraz `sim/python/solomon_sim/stage5_mission.py`).

| Podsystem | Masa [t] | Uwagi |
| :--- | :---: | :--- |
| Rdzeń reaktora prędkiego HALEU, zbiornik i bębny sterujące | 12,0 | Rdzeń 53,6 MWth, 3,40 t metalu ciężkiego, chłodzenie gazowe |
| Stożkowa osłona cieniowa W/LiH | 10,1 | Dobrana na dawkę 20,3 mSv/rok w odległości 70 m |
| Cztery turbogeneratory He-Xe Braytona i rekuperatory | 13,0 | 4 bloki po 3,75 MWe netto, 79,2 kg/s He-Xe na obieg |
| Dystrybucja 10 kV DC PMAD, prostowniki i rozdzielnice | 7,0 | Szyna wysokiego napięcia z izolacją zwarć dla 5 PPU |
| **Suma modułu energetycznego SOLOMON-P54** | **42,1** | Bez radiatorów 3-pętlowych statku (20,4 t) i kratownicy 70 m (6,0 t) |
