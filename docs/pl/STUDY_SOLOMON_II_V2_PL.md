# SOLOMON-II (v2.0): Studium modernizacji rdzenia energetycznego do fuzji jądrowej

**Identyfikator dokumentu:** `SOL-STUDY-V2-PL`  
**Wersja angielska:** [STUDY_SOLOMON_II_V2_EN.md](../en/STUDY_SOLOMON_II_V2_EN.md)  
**Odniesienie bazowe:** Zamrożona baza 2026 `SOLOMON-15` / `SOLOMON-P54` (rozszczepienie HALEU 15,0 MWe) oraz `SOLOMON-T36` CDR v1.0 ([CDR_PACKAGE_V1_PL.md](CDR_PACKAGE_V1_PL.md))  
**Wykonywalny solver:** [sim/future_v2/solver_solomon_ii_fusion.py](../../sim/future_v2/solver_solomon_ii_fusion.py)  
**Status dojrzałości:** Warunkowe studium architektoniczne (TRL 2 do 3; uwarunkowane ziemską demonstracją $Q_{\text{eng}} > 1$)

---

## 1. Zakres i granice zamrożonej bazy inżynierskiej

Niniejsze studium wyznacza ilościowe bramki wejścia oraz ścieżkę integracji statku kosmicznego dla przyszłej wymiany prędkiego rdzenia rozszczepieniowego `SOLOMON-P54` (15,0 MWe) na kompaktowe źródło fuzyjne typu impulsowego FRC (Field-Reversed Configuration) lub Direct Fusion Drive (DFD), przy pełnym zachowaniu zakwalifikowanej w CDR v1.0 dyszy magnetycznej 40 K HTS REBCO silnika `SOLOMON-T36`, wkładki ceramicznej AlN chłodzonej helem 2,5 MPa, modułowej szyny 10 kV DC (`IF-01`) oraz marsjańskiej architektury misji na ciekłym argonie.

Zgodnie z ograniczeniami fizycznymi tego repozytorium niniejszy dokument nie zakłada istnienia inżynierskiego zysku netto z fuzji ($Q_{\text{eng}} > 1$) w 2026 roku. Zamrożoną bazą lotną pozostaje statek rozszczepieniowy `SOLOMON-15` na paliwie HALEU ($\alpha = 6{,}34\text{ kg/kWe}$, masa sucha 162,4 t, 278 t ciekłego argonu, masa startowa HEEO 440,4 t, 364-dniowa misja powrotna na 1-Solową orbitę HEMO Marsa). Studium `SOLOMON-II` określa dokładne progi liczbowe, które przyszły reaktor fuzyjny musi udowodnić eksperymentalnie na Ziemi, zanim przyniesie zweryfikowaną przewagę systemową nad `SOLOMON-P54`.

![SOLOMON-II v2.0 Wykres porównawczy warunkowego studium rdzenia fuzyjnego](../assets/solomon_ii_v2_trade_study.png)

---

## 2. Bramka inżynierskiego zysku netto ($Q_{\text{eng}}$ wobec $Q_{\text{sci}}$)

W napędach kosmicznych sam naukowy zysk plazmowy ($Q_{\text{sci}} = P_{\text{fus}} / P_{\text{in,plasma}}$) nie wystarcza do zwymiarowania statku. Ponieważ elektrownia kosmiczna pracuje w zamkniętym obiegu cieplnym, każdy wat mocy recyrkulowanej do układu zapłonowego ($P_{\text{driver}} = P_{\text{gross}} / Q_{\text{eng}}$) powiększa powierzchnię i masę radiatorów. Z pierwszej zasady termodynamiki dla zamkniętej granicy układu stosunek odrzucanego ciepła odpadowego do mocy elektrycznej netto wynosi:

$$\frac{P_{\text{waste}}}{P_{\text{net}}} = \frac{P_{\text{fus,eff}} - P_{\text{net}}}{P_{\text{net}}} = \frac{1}{\eta_{\text{net}}} - 1$$

Uwzględniając realistyczny podział energii (w tym promieniowanie hamowania i synchrotronowe obciążające pierwszą ścianę ze sprawnością obiegu cieplnego $\eta_{\text{th}}$, a nie ze sprawnością bezpośredniej konwersji indukcyjnej $\eta_{\text{DEC}}$), solver `solver_solomon_ii_fusion.py` porównuje trzy konfiguracje kompaktowej fuzji:

| Kandydat fuzyjny | Cykl paliwowy | Podział bezp. / ciepl. | $\eta_{\text{DEC}}$ / $\eta_{\text{th}}$ / $\eta_{\text{drv}}$ | $Q_{\text{sci}}$ dla $Q_{\text{eng}} = 1$ | $Q_{\text{sci}}$ dla $Q_{\text{eng}} = 3$ | Punkt studium ($Q_{\text{sci}} \to Q_{\text{eng}}$) | Sprawność $\eta_{\text{net}}$ | Ciepło odp. [MWth/MWe] | Radiator 850 K [m2/MWe] |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Impulsowy FRC (Indukcyjny DEC) | D-3He (5% D-D n) | 75% / 25% | 0,70 / 0,32 / 0,80 | 0,91 | 5,04 | 8,0 -> 4,43 | 53,6% | 0,86 | 19,5 |
| Direct Fusion Drive (SOL+DEC) | D-3He (5% D-D n) | 70% / 30% | 0,65 / 0,30 / 0,75 | 1,25 | 6,15 | 9,5 -> 4,37 | 47,3% | 1,11 | 25,2 |
| Impulsowy FRC (Płaszcz cieplny) | D-T (80% 14,1 MeV n) | 18% / 82% | 0,65 / 0,35 / 0,80 | 1,37 | 7,07 | 12,0 -> 4,73 | 35,4% | 1,83 | 41,3 |
| **Zamrożone rozszczepienie 2026 (`SOLOMON-P54`)** | **Rozszczepienie HALEU** | **0% / 100%** | **nd. / 0,28 / nd.** | **nd.** | **nd.** | **Zademonstrowane** | **28,0%** | **2,57** | **58,1** |

Główne wnioski z analizy bilansu energetycznego:

1. **Próg parytetu radiatorów:** Impulsowy FRC D-3He z bezpośrednią konwersją indukcyjną o sprawności 70% zrównuje jednostkowe ciepło odpadowe modułu `SOLOMON-P54` (2,57 MWth/MWe przy 28% sprawności Braytona) po przekroczeniu $Q_{\text{eng}} \ge 1{,}38$.
2. **Praktyczna bramka napędowa:** Praca w przedziale $Q_{\text{eng}}$ od 1,0 do 2,5 powoduje gwałtowny wzrost masy układu zasilania impulsowego i ciepła odpadowego. Wyraźna redukcja głównego radiatora 850 K (z 58,1 m2/MWe do 19,5 m2/MWe) wymaga $Q_{\text{eng}} \ge 3{,}0$ ($Q_{\text{sci}} \ge 5{,}04$ dla D-3He FRC).
3. **Kara termiczna cyklu D-T:** Ponieważ 80% energii fuzji D-T unoszą neutrony 14,1 MeV wymagające cyklu cieplnego ($\eta_{\text{th}} \approx 35\%$), rdzeń D-T potrzebuje ponad dwukrotnie większej powierzchni radiatorów na MWe (41,3 m2/MWe) niż rdzeń D-3He FRC zdominowany przez cząstki naładowane (19,5 m2/MWe).

---

## 3. Analiza osłony neutronowej cewek 40 K HTS REBCO

Zachowanie cewek nadprzewodzących 40 K HTS REBCO silnika `SOLOMON-T36` narzuca dwa ścisłe limity jądrowe w okresie 2,0 lat pracy przy pełnej mocy (FPY, około trzech pełnych misji marsjańskich):

1. **Limit fluencji neutronów prędkich ($E > 0{,}1\text{ MeV}$):** Musi pozostać poniżej $3{,}0 \times 10^{22}\text{ n/m}^2$, aby uniknąć degradacji gęstości prądu krytycznego $J_c$ taśmy 2G REBCO.
2. **Obciążenie cieplne jądrowe na poziomie 40 K:** Musi pozostać poniżej 10,0 W na pakiet cewek o masie 333,4 kg, aby zmieścić się w rezerwie wydajności kriochłodziarek pulsacyjnych z pakietu CDR v1.0 (`IF-07`).

Przy użyciu wolumetrycznego grzania kerma ($q_{\text{nuc}} = \Phi E_n \Sigma_a / \rho$ dla $\Sigma_a / \rho = 4{,}0 / 8900\text{ m}^2/\text{kg}$ w pakiecie REBCO/Cu) oraz kompozytowej osłony wolframowo-węglikowo-litowej W/B4C/LiH ($\rho = 6800\text{ kg/m}^3$), solver `solver_solomon_ii_fusion.py` zestawia cztery geometrie osłony:

| Konfiguracja | Udział i energia neutronów | Moc fuzji [MW] | Geometria osłony | Grubość W/B4C/LiH [cm] | Masa osłony [t] | Fluencja 2-FPY [n/m2] | Ciepło jądrowe 40 K [W] | Status |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| D-3He FRC 15 MWe -> Osłona cieniowa T36 | 5%, 2,45 MeV | 31,5 | Tarcza cieniowa (wysięgnik 5,0 m) | 39 | 16,3 | $8{,}20 \times 10^{21}$ | 7,64 | PASS |
| D-3He FRC 30 MWe -> Osłona cieniowa T36 | 5%, 2,45 MeV | 63,0 | Tarcza cieniowa (wysięgnik 5,0 m) | 45 | 18,8 | $8{,}09 \times 10^{21}$ | 7,54 | PASS |
| D-3He DFD 30 MWe -> HTS wokół komory | 5%, 2,45 MeV | 72,0 | Cylinder 4-pi (promień 1,25 m) | 70 | 65,8 | $7{,}82 \times 10^{21}$ | 7,28 | PASS |
| D-T FRC 30 MWe -> HTS wokół komory | 80%, 14,1 MeV | 86,0 | Cylinder 4-pi (promień 1,25 m) | 139 | 175,7 | $1{,}45 \times 10^{21}$ | 7,78 | PASS |

Wynik ten daje jednoznaczne rozstrzygnięcie architektoniczne: owinięcie cewek 40 K HTS bezpośrednio wokół komory fuzyjnej D-T o mocy 30 MWe wymaga 175,7 t pełnej osłony 4-pi (więcej niż cała masa sucha statku `SOLOMON-15`), a nawet w cyklu D-3He DFD pełna osłona waży 65,8 t. Natomiast odseparowanie impulsowego rdzenia D-3He FRC z ciepłymi cewkami kompresyjnymi w odległości 5,0 m przed rufowym klastrem `SOLOMON-T36` za tarczą cieniową W/B4C/LiH o promieniu 1,40 m utrzymuje grzanie jądrowe w 40 K poniżej 7,7 W przy masie osłony zaledwie 16,3 t (15 MWe) do 18,8 t (30 MWe), oszczędzając od 47 t do 157 t masy.

---

## 4. Modułowa wymiana na szynie `IF-01` i bilans misji marsjańskiej (`DOP853`)

Ponieważ silnik `SOLOMON-T36` pobiera całe zasilanie główne przez zamrożoną szynę okrętową `IF-01` 10 kV DC (3,625 MWe na aktywną jednostkę), zastąpienie modułu `SOLOMON-P54` warunkowym rdzeniem D-3He FRC nie wymaga żadnych zmian w zakwalifikowanej komorze plazmowej `SOLOMON-T36`, cewkach 40 K REBCO, wkładce AlN chłodzonej helem 2,5 MPa ani falownikach SiC PPU.

Wszystkie trzy warianty misji utrzymują niezmienioną masę habitatu 6-osobowej załogi, ładunku i zbiorników z Etapu 5 (67,3 t), nakładają ten sam 20% margines okrętowy na cały układ zasilania i napędu (wraz z obliczoną masą osłony cieniowej W/B4C/LiH i radiatorów 10,65 kg/m2), zachowują 1-Solową orbitę HEMO Marsa (8,0 t argonu na operacje orbitalne, 40 dni pobytu), używają wyłącznie ciekłego argonu i są weryfikowane adaptacyjnym integratorem 8. rzędu `DOP853`:

| Wariant misji | Moc el. netto | Klaster `SOLOMON-T36` | System $\alpha$ [kg/kWe] | Masa sucha [t] | Ciekły argon [t] | Masa HEEO [t] | $I_{sp}$ przelotu (Tam / Powr.) | Czas misji na Marsa (Tam + Pobyt + Powr.) | Rezerwa argonu [t] | Radiatory łącznie [m2] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **SOLOMON-15 (Baza 2026)** | **15,0 MWe** | **4 aktywne + 1 zapas** | **6,34** | **162,4** | **278** | **440,4** | **4500 / 5000 s** | **176 + 40 + 148 = 364 d** | **+11,5** | **1915** |
| SOLOMON-II Tier 2A (Drop-In) | 15,0 MWe | 4 aktywne + 1 zapas | 4,91 | 140,3 | 262 | 402,3 | 4500 / 5000 s | 164 + 40 + 138 = 342 d | +13,1 | 1336 |
| SOLOMON-II Tier 2B (Modułowy 2x) | 30,0 MWe | 8 aktywnych + 2 zapas | 4,12 | 194,8 | 378 | 572,8 | 5000 / 5000 s | 132 + 40 + 116 = 288 d | +15,2 | 2672 |

Zysk systemowy względem zamrożonej bazy rozszczepieniowej HALEU z 2026 roku:

- **Tier 2A (wymiana rdzenia 15 MWe w układzie drop-in):** Redukuje całkowitą powierzchnię radiatorów statku o 30,2% (z 1915 m2 do 1336 m2), obniża masę suchą o 22,1 t, zmniejsza masę startową na HEEO o 38,1 t (z 440,4 t do 402,3 t) oraz skraca misję marsjańską o 22 dni (z 364 do 342 dni) bez ponownej kwalifikacji silników.
- **Tier 2B (modułowe skalowanie do 30 MWe z 8+2 silnikami `SOLOMON-T36`):** Praca obu etapów w zamrożonym punkcie CDR 5000 s (łączny ciąg 812,0 N) skraca misję powrotną o 76 dni (z 364 dni do 288 dni, czyli 9,5 miesiąca łącznie z 40-dniowym pobytem na HEMO) z niewykorzystaną rezerwą +15,2 t argonu.

---

## 5. Obowiązkowe ziemskie bramki wejścia przed PDR `SOLOMON-II`

Żadne zobowiązanie do realizacji projektu lotnego `SOLOMON-II` nie jest uzasadnione, dopóki ziemskie eksperymenty fuzyjne nie spełnią wszystkich sześciu ilościowych bramek wejścia:

| ID Bramki | Wymagana demonstracja naziemna | Próg ilościowy | Status bieżący (2026) |
| :--- | :--- | :--- | :--- |
| `G1` | Utrzymany inżynierski zysk elektryczny netto | $Q_{\text{eng}} \ge 3{,}0$ ($Q_{\text{sci}} \ge 5{,}04$ dla D-3He FRC) w wielominutowej pracy | Niespełniona (TRL 2 do 3) |
| `G2` | Wysokosprawna bezpośrednia konwersja indukcyjna | $\eta_{\text{DEC}} \ge 65\%$ oddające stabilizowane 10 kV DC do szyny obciążenia | Niespełniona (TRL 3) |
| `G3` | Niska masa jednostkowa rdzenia i układów zasilania | Łączne $\alpha_{\text{sys}} < 4{,}5\text{ kg/kWe}$ (rdzeń + DEC + osłona + radiatory + 20% marginesu) | Niespełniona (TRL 2) |
| `G4` | Trwałość komory impulsowej przy wysokiej powtarzalności | $> 10^8$ impulsów ($> 1000\text{ h}$ pracy ciągłej) bez erozji pierwszej ściany i łączników | Niespełniona (TRL 3) |
| `G5` | Przemysłowe źródło helu-3 lub cykl katalizowany D-D | Wielokilogramowe dostawy 3He lub zamknięta hodowla 3He w cyklu katalizowanym D-D | Niespełniona (TRL 2) |
| `G6` | Weryfikacja osłony cieniowej cewek 40 K HTS REBCO | Tarcza cieniowa W/B4C/LiH $\le 20\text{ t}$ utrzymująca $< 10\text{ W}$ grzania w 40 K | Zamknięta analitycznie |

Do czasu eksperymentalnego spełnienia bramek `G1` do `G5` na Ziemi jedyną wykonalną bazą lotną tego repozytorium pozostaje zamrożony układ rozszczepieniowy `SOLOMON-P54` (HALEU) wraz z klastrem silników `SOLOMON-T36` CDR v1.0.
