# Projekt wstępny (PDR): Silnik magnetoplazmowy SOLOMON-T36 (3,625 MWe)

System docelowy: klaster pięciu silników (cztery aktywne i jeden zapasowy o łącznym poborze 14,50 MWe) dla załogowego statku międzyplanetarnego SOLOMON-15 o mocy 15,0 MWe.
Architektura: bezelektrodowy trzystopniowy silnik magnetoplazmowy RF o zmiennym impulsie właściwym, złożony ze źródła plazmy Helicon, dwufazowej sekcji grzania cyklotronowego ICRH oraz nadprzewodzącej dyszy HTS REBCO pracującej w temperaturze 40 K.
Paliwo robocze: ciekły argon ($\text{Ar}$, 87 K, gęstość $1400\text{ kg/m}^3$).
Status weryfikacji: wszystkie pięć etapowych bramek obliczeniowych oraz niezależny audyt krytyczny (sześć skryptów w katalogu `sim/`) zakończyły się wynikiem pozytywnym.

## 1. Dziennik zmian i poprawek z weryfikacji

Podczas kolejnych etapów weryfikacji numerycznej oraz niezależnego audytu zidentyfikowano i usunięto osiem niezgodności projektowych:

1. Zapas izolacji na płycie zaporowej (Etap 1): W położeniu $z = 0,05\text{ m}$ rozszerzenie strumienia magnetycznego powodowało kolizję wiązki ze ścianką rury ($-8\text{ mm}$). Płytę zaporową W-25Re przesunięto do $z = 0,15\text{ m}$ wewnątrz cewki C1, uzyskując zapas radialny $+17,8\text{ mm}$.
2. Ochrona termiczna cewki C2 podczas zaniku nadprzewodnictwa (Etap 2): Pierwotne uzwojenie na prąd 300 A ($L = 7,59\text{ H}$) przekraczało adiabatyczny limit nagrzewania stabilizatora miedzianego. Uzwojenie przeprojektowano na prąd 600 A przy użyciu podwójnej taśmy REBCO 12 mm nawijanej równolegle z 200 um miedzi OFHC ($A_{\text{Cu}} = 3,36\text{ mm}^2$).
3. Sprzężona indukcyjność całego szeregu czterech cewek (Audyt 1): Uwzględnienie indukcyjności wzajemnych wszystkich czterech cewek połączonych szeregowo podnosi indukcyjność całkowitą do $L_{\text{tot}} = 3,08\text{ H}$, co przy rezystorze $1,5\text{ }\Omega$ pozostawiało zaledwie 2% zapasu termicznego. Zastosowano rezystor zrzutowy $2,5\text{ }\Omega$ z uziemionym punktem środkowym ($\pm 750\text{ V}$ względem masy, $\tau = 1,23\text{ s}$), co przywróciło zapas $1,65\times$ poniżej granicy 200 K ($T_{\text{hotspot}} < 165\text{ K}$).
4. Temperatura pracy elektroniki mocy SiC MOSFET (Etap 3): Chłodzenie falowników radiatorem pracującym w 550 K przekraczało maksymalną temperaturę złącza tranzystorów SiC ($175^\circ\text{C}$). Układ odrzutu ciepła statku rozdzielono na trzy niezależne pętle temperaturowe: 850 K dla obiegu Braytona ($872\text{ m}^2$), 580 K dla rur ceramicznych i anten ($208\text{ m}^2$) oraz 375 K dla elektroniki SiC i ciepłego otworu kriostatu ($835\text{ m}^2$).
5. Straty wirowe RF w wewnętrznej ściance kriostatu (Audyt 2): Goły stop tytanu Ti-6Al-4V na ściance otworu 380 K pochłaniał 2,77 kW mocy wirowej od anteny ICRH 0,704 MHz. Nałożenie warstwy 0,5 mm posrebrzanej miedzi OFHC obniżyło te straty do 0,30 kW.
6. Wybór sposobu chłodzenia rury ceramicznej AlN (Etap 4 i Audyt 4): Ciekły metal NaK-78 ma głębokość naskórkowania 0,42 mm przy 0,704 MHz i ekranuje pole RF. Czyste chłodzenie radiacyjne do osłony 580 K podnosi temperaturę AlN do 1631 K (powyżej progu sublimacji próżniowej 1550 K dla resursu 25 000 h), a pirolitycznego BN do 1942 K z uwagi na niską przewodność poprzeczną. Szczegółowy bilans wykazał, że ceramika pochłania realnie 215 kW (obciążenie projektowe 260 kW z 20% rezerwą), co umożliwiło obniżenie ciśnienia helu chłodzącego z 5,0 MPa do 2,5 MPa (25 bar) przy zachowaniu $T_{\text{AlN,max}} = 712\text{ K}$ i współczynnika bezpieczeństwa 29.
7. Domknięcie bilansu argonu dla lotu powrotnego z Marsa (Etap 5): Wzrost masy suchej statku wynikający z osłony *quench* i trzeciej pętli radiatorów spowodował niedobór 5,5 t argonu na etapie powrotu. Zwiększenie zapasu ciekłego argonu z 235 t do 278 t ($199\text{ m}^3$) zamknęło misję 364-dniową z rezerwą 11,5 t argonu.
8. Definicja orbity postojowej wokół Marsa (Audyt 5): Spiralne zejście na kołową niską orbitę Marsa (LMO 400 km) i ponowna ucieczka wymagałyby 40,7 t argonu. Jako orbitę bazową przyjęto standardową dla NASA DRA 5.0 wysoką orbitę eliptyczną 1-Sol HEMO (500 km na 33 800 km), dla której przechwycenie i ucieczka pochłaniają 4,0 t argonu (dwukrotny zapas w budżecie 8,0 t na operacje marsjańskie).

## 2. Architektura funkcjonalna i przepływ energii

```mermaid
flowchart LR
    BUS["Szyna statku 10 kV DC (3,625 MWe)"] --> LLC["LLC DC-DC 50 kHz (10 kV do 800 V, 97,2%)"]
    LLC --> INV_H["Falownik ZVS SiC 0,95-2,00 MHz (0,44-0,89 MW)"]
    LLC --> INV_I["Falownik ZVS SiC 0,704 MHz (2 fazy, 2,45-2,97 MW)"]
    LLC --> LOSS_PPU["Straty PPU SiC (205 kW)"] --> RAD375["Petla 375 K (Radiator elektroniki i ekran kriostatu 380 K)"]

    AR["Zbiornik Ar 87 K (278 t)"] --> VAP["Parownik regeneracyjny (1,63 kW z PPU do 400 K)"]
    VAP --> INJ["Wtrysk wirowy (8 dysz d=1,37 mm)"] --> S1["Stopien 1: Helicon (0,64 T, AlN ID 300 mm)"]

    INV_H --> S1
    S1 --> CHOKE["Gardlo magnetyczne C2 (3,63 T, lustro 1,98)"]
    CHOKE --> S2["Stopien 2: ICRH Beach (1,83 T, AlN ID 230 mm)"]
    INV_I --> S2
    S2 --> NOZ["Stopien 3: Dysza HTS REBCO (Detachment R=1,16 m)"]
    NOZ --> PLUME["Strumien plazmy Ar+ (403 eV, 110,7 N przy 4500 s)"]

    S1 --> HE25["Obieg He 2,5 MPa (mikrokanaly AlN 260 kW i anteny 229 kW)"]
    S2 --> HE25
    HE25 --> RAD580["Petla 580 K (Radiator sredniotemperaturowy)"]
    BP["Plyta W-25Re (z=0,15 m, 30-60 kW)"] --> NAK["Lokalny obieg NaK-78 (poza strefa RF)"] --> RAD580
```

## 3. Etap 1: Fizyka plazmy, profil pola $B(z)$ i tryby pracy

![Przekrój osiowy silnika SOLOMON-T36 i profil pola magnetycznego](../assets/solomon_t36_cross_section.png)

### 3.1. Profil osiowy pola magnetycznego
W układzie jednoprzebiegowego grzania ICRH maksimum indukcji magnetycznej (gardło C2, $3,63\text{ T}$) znajduje się przed strefą rezonansu jonowego ($1,83\text{ T}$), a za gardłem natężenie pola maleje ściśle monotonicznie w stronę wylotu. Z zachowania momentu magnetycznego jonu $\mu = E_\perp / B = \text{const}$ wynikają dwie konsekwencje konstrukcyjne:
- Gardło $3,63\text{ T}$ tworzy od strony źródła Helicon zwierciadło magnetyczne o stosunku $R_m = 1,98$, zapobiegając cofaniu się nagrzanych jonów $\text{Ar}^+$.
- W rozbieżnej dyszy energia cyklotronowa zamienia się w energię kinetyczną ruchu osiowego zgodnie ze wzorem:
  $$E_\parallel(z) = E_0 + E_{\perp,\text{res}} \left(1 - \frac{B(z)}{B_{\text{res}}}\right)$$
  W przekroju, w którym indukcja spada z $1,83\text{ T}$ do $0,10\text{ T}$ (promień wiązki $0,28\text{ m}$), 95% energii prostopadłej ulega zamianie na użyteczną prędkość wylotową.

### 3.2. Schemat wymiarowy modułu SOLOMON-T36 (długość 2800 mm, średnica zewn. 920 mm)

```text
  z [mm]: 150       350         950           1500            2120      2800
           |         |           |              |               |         |
  Wlot Ar -| W-25Re  |           |              |               |         |
  (2,5g/s) | +Wtrysk |           |              |               |         |
           |    +----+------+ +--+---+     +----+-------+    +--+--+      |
           |    | C1: 0,64T | |C2:   |     | C3: 1,83T  |    | C4: |      |
           |    | (HTS 40K) | |3,63T |     | (HTS 40K)  |    |0,56T|      |
           |    | +-------+ | |Choke |     | +--------+ |    +--+--+      |
           |    | |Helicon| | |      |     | |  ICRH  | |       |         |
           |    | |2,0 MHz| | |      |     | |0,704MHz| |       |         |
           | ===|=+=======+=|=+======+=====|=+========+=|=======+         |
           |AlN | ID 300 mm |\ ID 160 mm  /| ID 230 mm  |\ Otwarta dysza  v
           |5mm | Rp=110 mm | > Rp=46 mm < | Rp=65 mm   | > B -> 5,9 mT
           | ===|===========|==============|============|============+
           |    | Stopien 1 |    Gardlo    | Stopien 2  | Stopien 3  |
           |    | HELICON   |   (Lustro)   | ICRH       | DETACHMENT |
           |    | (0,44 MW) |              | (2,89 MW)  | (R=1,16 m) |
  B(z):    0,44T    0,64 T       3,63 T       1,83 T       0,56 T     0,07 T
```

### 3.3. Geometria rurki strumienia ($\Phi = 0,0242\text{ Wb}$) i odstęp od ścianki

| Przekrój osiowy | Współrzędna $z$ [m] | Indukcja $B_z$ [T] | Promień plazmy $R_p$ [mm] | Promień wew. rury AlN [mm] | Odstęp od ścianki (ponad $R_p$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Płyta zaporowa W-25Re | 0,15 | 0,443 | 132,2 | 150,0 | +17,8 mm |
| Środek Helicon (C1) | 0,35 | 0,635 | 110,0 | 150,0 | +40,0 mm |
| Szczyt gardła (C2) | 0,95 | 3,629 | 46,4 | 80,0 | +33,6 mm |
| Rezonans ICRH (C3) | 1,50 | 1,831 | 65,4 | 115,0 | +49,6 mm (+18,6 mm ponad $3 r_L$) |

### 3.4. Zestawienie trybów pracy (bilans oddolny zachowania energii)
Całkowitą sprawność ciągu $\eta_{\text{jet}}$ wyznaczono z konserwatywnych sprawności składowych ($\eta_{\text{PPU}} = 92\%$, $\eta_{\text{hel}} = 85\%$, koszt jonizacji $62\text{ eV/jon}$, ekspansja ambipolarna $18\text{ eV/jon}$, $\eta_{\text{ICRH}} = 88\%$ oraz $\eta_{\text{dysza}} = 92\%$). Błąd zachowania mocy w obliczeniach jest mniejszy niż 1 W, a współczynnik $\beta$ plazmy mieści się w przedziale 1,5% do 1,8%.

| Tryb pracy (3,625 MWe wejścia) | $I_{sp}$ [s] | $\eta_{\text{jet}}$ | $P_{\text{jet}}$ [MW] | Ciąg 1 / 4 silniki [N] | Wydatek Ar 1 / 4 [g/s] | $P_{\text{Hel}}$ / $P_{\text{ICRH}}$ [MW] | $r_L$ (zapas ponad $3 r_L$) | Promień oderwania $R_{\text{det}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Manewrowy (wysoki ciąg) | 3000 | 60,2% | 2,18 | 148,4 / 593 | 5,04 / 20,16 | 0,89 / 2,45 | 6,7 mm (+29,5 mm) | 1,00 m |
| Przelotowy (dolot Mars) | 4500 | 67,4% | 2,44 | 110,7 / 443 | 2,51 / 10,03 | 0,44 / 2,89 | 10,3 mm (+18,6 mm) | 1,16 m |
| Powrotny (wysokie $I_{sp}$) | 5000 | 68,6% | 2,49 | 101,5 / 406 | 2,07 / 8,28 | 0,36 / 2,97 | 11,5 mm (+15,0 mm) | 1,21 m |

## 4. Etap 2: Układ magnetyczny HTS REBCO (600 A) i kriostat 40 K

### 4.1. Specyfikacja cewek i rozkład sił osiowych
Wszystkie cztery solenoidy połączono szeregowo na prąd roboczy $I_{\text{op}} = 600\text{ A}$, co ogranicza liczbę przepustów prądowych kriostatu do jednej pary. Przewód składa się z dwóch równoległych taśm REBCO o szerokości 12 mm (2 razy 0,12 mm) nawijanych wspólnie z taśmą stabilizującą z miedzi OFHC o grubości 200 um oraz izolacją Kapton 60 um (łączny przekrój miedzi $A_{\text{Cu}} = 3,36\text{ mm}^2$, gęstość prądu w miedzi $J_{\text{Cu}} = 178,6\text{ A/mm}^2$).

| Cewka | $z_c$ [m] | $L$ [mm] | $R_1 / R_2$ [mm] | Zwoje $N$ | Wypełnienie | $B_{\max}$ / $B_{r,\max}$ [T] | $I_c(40\text{ K}, B_r)$ ($I/I_c$) | Siła osiowa $F_z$ [kN] | Naprężenie $\sigma_\theta$ [MPa] | Masa przewodu [kg] | $L_{\text{self}}$ [H] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| C1 (Helicon) | 0,35 | 560 | 220 / 240 | 425 | 23% | 0,81 / 0,17 | 3223 A (19%) | +41,8 | 4 | 29,4 | 0,05 |
| C2 (Gardło) | 0,95 | 320 | 180 / 235 | 2333 | 80% | 3,49 / 1,50 | 1806 A (33%) | +147,7 | 53 | 145,4 | 1,83 |
| C3 (ICRH) | 1,52 | 560 | 230 / 260 | 1533 | 55% | 1,96 / 0,46 | 2735 A (22%) | -138,6 | 25 | 112,8 | 0,71 |
| C4 (Dysza) | 2,12 | 240 | 340 / 365 | 433 | 43% | 0,71 / 0,50 | 2674 A (22%) | -50,9 | 9 | 45,8 | 0,17 |
| Suma / kontrola | N/A | N/A | N/A | 4724 | <= 80% | N/A | <= 33% | 0,00 kN | <= 53 MPa | 333,4 kg | $L_{\text{tot}} = 3,08\text{ H}$ |

### 4.2. Mechanika, ochrona *quench* i bilans cieplny kriostatu
- Równowaga sił osiowych: suma sił Lorentza na wszystkich czterech cewkach wynosi $\sum F_z = 0,00\text{ kN}$. Siłę przyciągania między cewkami C2 i C3 (148 kN) przenosi wewnętrzna tuleja ściskana w 40 K ze stopu Ti-6Al-4V o ściance 6 mm ($R = 220\text{ mm}$), pracująca przy naprężeniu ściskającym 19,9 MPa (współczynnik bezpieczeństwa 55 wobec granicy plastyczności powyżej 1100 MPa w 40 K).
- Ochrona przed zanikiem nadprzewodnictwa: pełna macierz $4 \times 4$ indukcyjności własnych i wzajemnych ($M_{23} = 0,10\text{ H}$) daje indukcyjność obwodu szeregowego $L_{\text{tot}} = 3,08\text{ H}$ oraz energię pola magnetycznego 0,55 MJ. Zewnętrzny rezystor zrzutowy $R_{\text{dump}} = 2,5\text{ }\Omega$ z uziemionym punktem środkowym ogranicza napięcie do masy do $\pm 750\text{ V}$ i zapewnia stałą czasową rozładowania $\tau = 1,23\text{ s}$. Przy czasie detekcji 50 ms całka adiabatyczna prądu wynosi:
  $$\int J_{\text{Cu}}^2\,dt = 2,12 \times 10^{16}\text{ A}^2\text{s/m}^4 < G_{\text{Cu}}(40\to 200\text{ K}) = 3,50 \times 10^{16}\text{ A}^2\text{s/m}^4$$
  Temperatura punktu gorącego pozostaje poniżej 165 K (zapas $1,65\times$).
- Ekranowanie RF otworu kriostatu: wewnętrzna ścianka ciepłego otworu próżniowego ($R = 215\text{ mm}$, temperatura 380 K) jest pokryta warstwą 0,5 mm posrebrzanej miedzi OFHC (głębokość naskórkowania 85 um przy 0,704 MHz), co ogranicza moc strat wirowych RF z 2,77 kW do 0,30 kW.
- Obciążenie cieplne kriostatu: dopływ ciepła do masy 40 K wynosi 7,51 W (promieniowanie z 120 K: 0,26 W, sześć zawiesi G10-CR: 2,02 W, binarne przepusty REBCO 600 A i złącza: 2,24 W, rezerwa: 3,00 W). Dopływ ciepła do ekranu 120 K wynosi 87,6 W (promieniowanie z otworu 380 K przez 40 warstw MLI: 17,6 W, przepusty miedziane 600 A: 52,0 W, przechwyt zawiesi: 18,0 W). Dwie niezależne dwustopniowe kriochłodziarki pulsacyjne (każda 30 W w 40 K oraz 150 W w 120 K, łączny pobór 15 kWe) zapewniają pełną redundancję N+1 z zapasem wydajności $4,0\times$ w 40 K i $1,7\times$ w 120 K.
- Masa podzespołu magnetycznego: 333 kg przewodu, 130 kg karkasów i tulei Ti-6Al-4V oraz 160 kg kriostatu i ekranów MLI dają łącznie 623 kg (osobno ujęto 120 kg na kriochłodziarki i rezystor zrzutowy).

## 5. Etap 3: Anteny RF, ekran Faradaya i modułowy zasilacz SiC MOSFET

### 5.1. Antena stopnia 1 (Helicon)
Półfalowa antena śrubowa typu Nagoya III ($R_{\text{ant}} = 168\text{ mm}$, $L_{\text{ant}} = 140\text{ mm}$) jest wykonana z drążonej, posrebrzanej rurki Cu-Cr-Zr o średnicy zewnętrznej 24 mm (głębokość naskórkowania $\delta = 60,6\text{ }\mu\text{m}$ w 500 K). W trybie przelotowym antena pracuje na częstotliwości 2,00 MHz ($\lambda_\parallel / 2 = 129\text{ mm}$), natomiast w trybie wysokiego ciągu (dwukrotnie wyższa gęstość plazmy) falownik obniża częstotliwość do 0,95 MHz dla zachowania dopasowania długości fali.

Przy rezystancji omowej anteny $0,014\text{ }\Omega$, stratach ekranowania $0,120\text{ }\Omega$ oraz rezystancji obciążenia plazmy $2,20\text{ }\Omega$ sprawność sprzężenia wynosi 94,3%. W punkcie maksymalnego obciążenia (0,89 MW) prąd skuteczny osiąga 617 A, a napięcie szczytowe 4,6 kV. Dopasowanie do szyny RF $12,5\text{ }\Omega$ realizuje układ L ($Q = 2,09$) złożony z kondensatora równoległego $13,3\text{ nF}$ oraz szeregowego $829\text{ nF}$.

### 5.2. Dwufazowa antena wirująca ICRH (0,704 MHz) i ekran Faradaya
Dla pola $B_{\text{ICRH}} = 1,831\text{ T}$ częstotliwość cyklotronowa jonów $\text{Ar}^+$ wynosi 0,704 MHz. Dwie ortogonalne cewki siodłowe zasilane w kwadraturze (przesunięcie 0 i 90 stopni, $R_{\text{ant}} = 136\text{ mm}$, $L = 560\text{ mm}$, drążona rurka Cu-Cr-Zr Ø 28 na 3 mm, $\delta = 102\text{ }\mu\text{m}$) generują lewoskrętną falę wirującą $m = +1$. Każda faza przenosi maksymalnie 1,485 MW (1,445 MW w locie przelotowym).

Między anteną a rurą ceramiczną umieszczono szczelinowy ekran Faradaya złożony z 24 wzdłużnych prętów molibdenowych na izolatorach AlN (szerokość 6 mm, szczelina 6 mm). Ekran tłumi pojemnościowe pole osiowe $E_z$, ograniczając rozpylanie ścianki ceramicznej przy stracie pola magnetycznego $R_{\text{Far}} = 0,140\text{ }\Omega$ na fazę. Przy $R_p = 2,40\text{ }\Omega$, $R_{\text{ohm}} = 0,012\text{ }\Omega$ oraz $R_{\text{ESR}} = 0,030\text{ }\Omega$ sprawność sprzężenia wynosi 93,0%. Dla pojedynczej fazy przy 1,485 MW prąd wynosi $I_{\text{RMS}} = 758\text{ A}$, reaktancja $X_L = 3,76\text{ }\Omega$ ($Q_{\text{ant}} = 1,46$), napięcie szczytowe $V_{\text{peak}} = 4,89\text{ kV}$ (poniżej granicy przebicia próżniowego 15 kV), a moc bierna 2162 kVAr. Bank dopasowania każdej fazy tworzy sześć równoległych ceramicznych kondensatorów próżniowych 25 kV / 150 A (łącznie $35,5\text{ nF}$ przy prądzie 675 A RMS) wspólnie z indukcyjnością przepustu $0,29\text{ }\mu\text{H}$.

W audycie penetracji fali dla gęstości $n_e = 3,6 \times 10^{20}\text{ m}^{-3}$ wyznaczono jonową głębokość naskórkowania $d_i = c/\omega_{pi} = 75,6\text{ mm}$, która przekracza promień plazmy $R_p = 65,4\text{ mm}$ ($d_i/R_p = 1,16$), potwierdzając pełne wnikanie fali do osi kolumny. Lokalna długość fali Alfvéna wynosi $\lambda_A = 0,47\text{ m}$ i odpowiada długości anteny 0,56 m.

### 5.3. Modułowy zasilacz RF N+2 na tranzystorach SiC MOSFET
Zasilacz PPU o mocy wejściowej 3,625 MWe (z szyny statku 10 kV DC) ma strukturę dwustopniową:
1. Stopień DC-DC (10 kV na 800 V DC): dwanaście modułów rezonansowych LLC z miękkim przełączaniem ZVS przy 50 kHz (dziesięć aktywnych i dwa w gorącej rezerwie N+2) na tranzystorach 3,3 kV SiC MOSFET, o sprawności 97,2%.
2. Stopień falowników RF (800 V DC na 0,704 MHz oraz 0,95-2,00 MHz): dziesięć równoległych modułów klasy D/E po 352 kW opartych na tranzystorach 1700 V SiC MOSFET (cztery równoległe mostki pełne na moduł, $I_{\text{leg}} = 122\text{ A}$, straty przewodzenia 1,4 kW, przełączania 3,4 kW, rdzeni i sterowania 5,5 kW), o sprawności 97,1%.

Całkowita sprawność PPU wynosi 94,35%, co generuje 205 kW ciepła odpadowego na silnik. Przy mocy strat 301 W na tranzystor i rezystancji termicznej złącze-płyta $0,12\text{ K/W}$ (podłoże AlN DBC) przyrost temperatury wynosi 36,1 K. Na płycie chłodzącej z pętli niskotemperaturowej (358 K do 378 K) temperatura złącza wynosi od $121^\circ\text{C}$ do $141^\circ\text{C}$, poniżej dopuszczalnego limitu $150^\circ\text{C}$ (katalogowo $175^\circ\text{C}$).

## 6. Etap 4: Termomechanika rury AlN, chłodzenie helem 2,5 MPa i wtrysk argonu

### 6.1. Wybór medium chłodzącego strefę RF
Przeanalizowano trzy warianty odprowadzania ciepła z rury wyładowczej pod antenami 0,704 MHz i 2,00 MHz:
- Ciekły metal NaK-78 ($\rho_e = 5,0 \times 10^{-7}\text{ }\Omega\cdot\text{m}$ w 600 K): głębokość naskórkowania wynosi 0,42 mm przy 0,704 MHz oraz 0,25 mm przy 2,00 MHz, co uniemożliwia stosowanie go w strefie RF. Obieg NaK-78 ograniczono wyłącznie do chłodzenia tylnej strony płyty zaporowej W-25Re.
- Chłodzenie radiacyjne rury ceramicznej: bilans strat silnika (892 kW różnicy $P_{\text{RF}} - P_{\text{jet}}$ po odjęciu 96 kW zamrożonej jonizacji i 212 kW rozbieżności uciekających z wiązką, 229 kW strat w antenach i ekranie Faradaya oraz 30 kW na płycie W-25Re) wskazuje na 215 kW ciepła pochłanianego przez powierzchnię $1,16\text{ m}^2$ rury ceramicznej ($q_{\text{avg}} = 185\text{ kW/m}^2$, lokalny szczyt $q_{\text{peak}} = 277\text{ kW/m}^2$). Wypromieniowanie tej mocy do osłony 580 K podnosi temperaturę AlN do 1631 K (powyżej granicy sublimacji próżniowej 1550 K dla 25 000 h pracy), a pirolitycznego BN do 1942 K z uwagi na niską przewodność poprzeczną ($2,5\text{ W/(m}\cdot\text{K)}$).
- Aktywne chłodzenie sprężonym helem 2,5 MPa w ceramicznych mikrokanałach AlN/Si3N4: hel jest elektrycznie obojętny ($\sigma_e = 0$, $\varepsilon_r = 1,001$) i w pełni przezroczysty dla fal RF. Obciążenie projektowe 260 kW (215 kW z 20% rezerwą) pozwoliło obniżyć ciśnienie robocze do 2,5 MPa (25 bar), co ułatwia uszczelnienie złączy ceramika-tytan.

### 6.2. Wytrzymałość ceramiki AlN i parametry obiegu helowego
Dla spiekanego azotku glinu AlN w temperaturze 700 K przyjęto przewodność cieplną $k = 120\text{ W/(m}\cdot\text{K)}$, moduł Younga $E = 320\text{ GPa}$, rozszerzalność $\alpha_{\text{CTE}} = 4,5 \times 10^{-6}\text{ K}^{-1}$, $\nu = 0,24$ oraz wytrzymałość na zginanie 320 MPa. Przy grubości ścianki 5 mm i szczytowym strumieniu $277\text{ kW/m}^2$ różnica temperatury na ściance wynosi 11,5 K, a naprężenie termosprężyste:
$$\sigma_{\text{th}} = \frac{E \alpha \Delta T_{\text{peak}}}{2(1-\nu)} = 10,9\text{ MPa}$$
Daje to współczynnik bezpieczeństwa 29. Straty dielektryczne RF w ściance AlN ($\tan\delta = 5 \times 10^{-4}$) wynoszą 0,5 W.

Do odbioru 260 kW przy wzroście temperatury helu od 520 K do 640 K ($\rho = 2,08\text{ kg/m}^3$, $c_p = 5193\text{ J/(kg}\cdot\text{K)}$) wymagany wydatek wynosi $0,417\text{ kg/s}$. Gaz płynie przez dwie równoległe sekcje po 120 kanałów osiowych ($3,5\text{ mm} \times 4,0\text{ mm}$, $D_h = 3,73\text{ mm}$, $L = 0,80\text{ m}$) w płaszczu ceramicznym. Prędkość przepływu wynosi $59,8\text{ m/s}$ ($Ma = 0,042$, $\text{Re} = 14859$, $h = 2781\text{ W/(m}^2\cdot\text{K)}$), co utrzymuje maksymalną temperaturę wewnętrznej ścianki AlN na poziomie 712 K. Całkowity spadek ciśnienia wynosi 41,0 kPa, a moc elektryczna dmuchawy 11,5 kWe. Równoległa gałąź helu 2,5 MPa chłodzi wnętrze drążonych anten Cu-Cr-Zr (średnica wewnętrzna 22 mm) poniżej 650 K (łączna moc pompowania helu wynosi około 12 kWe na silnik).

### 6.3. Płyta zaporowa W-25Re i układ wtrysku argonu
Tylna płyta zaporowa ze stopu W-25Re (grubość 4 mm, $z = 0,15\text{ m}$) przy maksymalnym strumieniu zwrotnym 60 kW w trybie manewrowym ($q = 1,10\text{ MW/m}^2$) chłodzona ciekłym NaK-78 w 580 K ($h = 35000\text{ W/(m}^2\cdot\text{K)}$) osiąga maksymalnie 663 K (limit roboczy powyżej 2000 K).

Odparowanie i podgrzanie maksymalnego strumienia ciekłego argonu ($5,04\text{ g/s}$ od 87 K do 400 K, entalpia $324\text{ kJ/kg}$) pochłania 1,63 kW ciepła odbieranego regeneracyjnie z płyt PPU. Gaz wpływa do komory przez osiem stycznych dysz krytycznych (ciśnienie zasilania 2 bar, $G^* = 503\text{ kg/(m}^2\cdot\text{s)}$) o średnicy gardła 1,37 mm każda.

## 7. Etap 5: Integracja mechaniczna, FMEA i weryfikacja ze statkiem

![Architektura statku SOLOMON-15 i zweryfikowana 364-dniowa misja na Marsa](../assets/solomon_15_mars_mission.png)

### 7.1. Budżet masy modułu SOLOMON-T36

| Podzespół modułu SOLOMON-T36 (3,625 MWe) | Masa [kg] | Uwagi projektowe |
| :--- | :---: | :--- |
| Cztery cewki HTS REBCO (600 A), tuleja Ti-6Al-4V i kriostat | 623 | Ochrona *quench* poniżej 165 K, siły osiowe +/- 148 kN |
| Modułowe falowniki RF SiC MOSFET (N+2, LLC i ZVS) | 490 | Sprawność 94,35%, gęstość ok. 7,4 kW/kg z płytami |
| Rama nośna CFRP/Ti, gimbal dwuosiowy (+/- 5 st.) i zamki startowe | 195 | Kwalifikacja startowa 8,4 g osiowo i 2,8 g bocznie |
| Obieg chłodzenia He 2,5 MPa (dmuchawa, wymiennik, kolektory) i NaK płyty | 175 | Pobór mocy dmuchawy ok. 12 kWe |
| Anteny RF Cu-Cr-Zr, ekran Faradaya Mo/AlN i kondensatory próżniowe | 155 | $V_{\text{peak}} = 4,89\text{ kV}$, sprawność ICRH 93,0% |
| Rura ceramiczna AlN (5 mm), płaszcz Si3N4 i płyta W-25Re | 140 | $T_{\max} = 712\text{ K}$, współczynnik bezpieczeństwa 29 |
| Dwie kriochłodziarki pulsacyjne (N+1, 40/120 K) i rezystor *quench* | 120 | Zapas wydajności 4,0x w 40 K i 1,7x w 120 K |
| Układ zasilania argonu (parownik reg., 2 zawory piezo, dysze wirowe) | 65 | Osiem dysz stycznych o średnicy 1,37 mm |
| Rezerwa inżynierska na poziomie silnika (10%) | 196 | Niezależna od 20% rezerwy statku |
| Suma dla jednego modułu SOLOMON-T36 | 2159 kg | Klaster 5 modułów (4 aktywne + 1 zapasowy): 10,80 t |

Obciążenia startowe dla rakiety klasy Starship lub New Glenn (8,4 g osiowo, czyli 177,9 kN ze współczynnikiem kwalifikacyjnym 1,4) przejmują cztery rozłączalne zamki startowe Ti-6Al-4V o średnicy 20 mm przy naprężeniu 142 MPa (współczynnik bezpieczeństwa 6,2). Podczas lotu dwa liniowe siłowniki śrubowe gimbala (nośność 5 kN) przenoszą obciążenia robocze do 120 N.

### 7.2. Analiza FMEA (główne stany awaryjne)

| Zdarzenie awaryjne | Skutek bez zabezpieczenia | Mitygacja wbudowana w projekt | Wpływ na misję na Marsa |
| :--- | :--- | :--- | :--- |
| Zanik nadprzewodnictwa (obwód C1-C4) | Przegrzanie uzwojenia, zanik pola | Detekcja poniżej 50 ms, zrzut na $R_{\text{dump}} = 2,5\text{ }\Omega$ (+/- 750 V, $T_{\max} < 165\text{ K}$), odcięcie RF w 1 ms, start 5. silnika | Brak utraty ciągu (redundancja N+1) |
| Przebicie łukowe RF | Uszkodzenie anteny lub falownika | Detekcja odbitej mocy VSWR poniżej 10 us, wygaszenie bramek SiC na 5 ms i miękki restart | Brak wpływu (automatyczny restart) |
| Uszkodzenie modułu falownika SiC | Spadek mocy o 10% | Izolacja uszkodzonego bloku, przejęcie obciążenia przez dwa moduły rezerwy N+2 | Brak utraty mocy |
| Awaria kriochłodziarki 40 K | Ogrzanie cewek powyżej $T_c$ | Druga chłodziarka przejmuje 100% obciążenia z zapasem 4,0x w 40 K | Brak degradacji |
| Rozszczelnienie obiegu He 2,5 MPa | Utrata chłodzenia rury AlN | Wykrycie spadku ciśnienia, wygaszenie modułu i przełączenie na 5. silnik zapasowy | Brak utraty ciągu (przy awarii 2 silników wydłużenie lotu o ok. 18 dni) |

### 7.3. Weryfikacja krzyżowa ze statkiem SOLOMON-15 i misją na Marsa
Wszystkie poprawki z Etapów 1 do 5 włączono do pełnego bilansu statku SOLOMON-15:
- Bilans mocy elektrycznej (15,00 MWe): 14,50 MWe na cztery aktywne silniki T36, 0,127 MWe na układy pomocnicze silników (kriochłodziarki, dmuchawy helu, zawory) oraz 0,373 MWe na habitat załogowy, ECLSS, łączność i kriochłodziarki zbiornika argonu.
- Trzypętlowy układ radiatorów (łączna powierzchnia $1915\text{ m}^2$, masa 20,4 t): pętla 850 K obiegu Braytona ($38,6\text{ MW}_{\text{th}}$, $872\text{ m}^2$), pętla 580 K silników ($2,0\text{ MW}_{\text{th}}$, $208\text{ m}^2$) oraz pętla 375 K elektroniki SiC i kriostatu ($1,4\text{ MW}_{\text{th}}$, $835\text{ m}^2$).
- Bilans masy statku: układ napędowo-energetyczny z nietkniętą 20% rezerwą wynosi 95,1 t ($\alpha = 6,34\text{ kg/kWe}$). Po dodaniu habitatu 6-osobowego (45,0 t) i zbiorników kriogenicznych argonu (22,2 t) masa sucha wynosi 162,4 t, a masa startowa na orbicie HEEO z 278 t ciekłego argonu osiąga 440,4 t.
- Wynik symulacji dwuciałowej trajektorii na Marsa (`sim/stage5_integration_crossaudit.ps1`):
  - Dolot Ziemia-Mars (176 dni, 442,8 N przy 4500 s): $r = 1,523\text{ AU}$ (cel 1,524 AU), $v_r = +0,19\text{ km/s}$, $\Delta v_t = -0,06\text{ km/s}$, zużycie 152,6 t argonu.
  - Operacje przy Marsie (40 dni na orbicie 1-Sol HEMO 500 km na 33 800 km): budżet 8,0 t argonu (przechwycenie i ucieczka z HEMO wymagają 4,0 t, co daje dwukrotny zapas na spotkania z lądownikiem).
  - Powrót Mars-Ziemia (148 dni, 406,0 N przy 5000 s): $r = 1,011\text{ AU}$ (cel 1,000 AU), $v_r = +0,10\text{ km/s}$, $\Delta v_t = +0,15\text{ km/s}$, zużycie 105,9 t argonu.
  - Łączny czas misji załogowej: 364 dni (12,0 miesięcy) przy niewykorzystanej rezerwie 11,5 t argonu (4,2%).

## 8. Etap 6: Plan rozwoju TRL (5 do 9), testy i szacunkowy kosztorys

```mermaid
flowchart LR
    F1["Faza 1 (Lata 1-3, TRL 5-6): Demonstrator 500 kW, test cewki C2 600 A, rura AlN/He 2,5 MPa"] --> F2["Faza 2 (Lata 3-6, TRL 6-7): Prototyp 3,6 MWe w komorze VF-5/6 (1000 h), testy quench i RF"]
    F2 --> F3["Faza 3 (Lata 5-8, TRL 7-8): Demonstrator orbitalny 1 MWe na LEO (weryfikacja detachment)"]
    F3 --> F4["Faza 4 (Lata 8-10, TRL 8-9): Produkcja i kwalifikacja lotna klastra 5x SOLOMON-T36"]
```

### 8.1. Kamienie milowe programu testów
1. Stanowisko magnetyczno-kriogeniczne (Rok 2): testy pełnowymiarowej cewki C2 (600 A, 3,6 T) z tuleją Ti obciążoną siłą 165 kN oraz dziesięć prób wymuszonego zaniku nadprzewodnictwa potwierdzających $T_{\text{hotspot}} < 165\text{ K}$.
2. Próba długotrwała 1:1 w komorze próżniowej (Lata 4-5): 1000 godzin ciągłej pracy prototypu 3,625 MWe w komorze klasy NASA Glenn VF-5/VF-6 z ekranem Faradaya i obiegiem helu 2,5 MPa, połączone z pomiarem erozji ceramiki AlN (wymóg poniżej 0,05 mm na 10 000 h) i strojenia $I_{sp}$ w zakresie 3000-5000 s.
3. Demonstrator orbitalny 1 MWe na LEO (Rok 7): sześciomiesięczny lot zasilany z paneli słonecznych w celu weryfikacji swobodnego oderwania plazmy ($R_{\text{det}} \approx 1,2\text{ m}$) w warunkach rzeczywistej próżni kosmicznej bez wpływu ścian komory.

### 8.2. Szacunkowy kosztorys programu silnikowego SOLOMON-T36 (ceny 2026)

| Pozycja (program silnikowy bez reaktora i habitatu statku) | Szacowany koszt [mln USD] | Zakres i uzasadnienie |
| :--- | :---: | :--- |
| Faza 1 RDT&E (CDR, cewka C2, rura AlN/He 2,5 MPa, PPU 500 kW) | 280 | Dostępne przemysłowo taśmy REBCO i moduły SiC |
| Faza 2 RDT&E (prototyp 3,6 MWe, modernizacja komory VF, testy 1000 h) | 520 | Kriopompy argonu dużej wydajności i zasilanie 4 MW RF |
| Misja demonstratora orbitalnego 1 MWe (sprzęt, start, operacje 6 mies.) | 360 | Zasilanie z rozkładanych paneli słonecznych na LEO |
| Produkcja klastra lotnego (5 jednostek lotnych i 1 zapas naziemny) | 480 | Około 80 mln USD za jednostkę w krótkiej serii |
| Rezerwa budżetowa programu (25%) | 410 | Standardowy margines dla rozwoju od TRL 5 do TRL 9 |
| Łączny koszt programu silnika SOLOMON-T36 (10 lat) | 2050 mln USD | Cały program statku SOLOMON-15 z reaktorem 54 MWth: szacunkowo 18-26 mld USD |

## 9. Skrypty weryfikacyjne

Wszystkie przedstawione wartości można odtworzyć za pomocą skryptów w katalogu `sim/`:
- Etap 1 (Biot-Savart $B_z(z)$, bilans oddolny i tryby $I_{sp}$): [stage1_plasma_bfield.ps1](../../sim/stage1_plasma_bfield.ps1)
- Etap 2 (pola 2D $B_r, B_z$, siły Lorentza, *quench* 600 A, kriostat 40 K): [stage2_magnets_cryo.ps1](../../sim/stage2_magnets_cryo.ps1)
- Etap 3 (anteny Helicon i ICRH, ekran Faradaya, układ L-match, PPU SiC N+2): [stage3_rf_ppu.ps1](../../sim/stage3_rf_ppu.ps1)
- Etap 4 (naskórkowość NaK, termosprężystość AlN, chłodzenie He 2,5 MPa, wtrysk Ar): [stage4_thermal_aln.ps1](../../sim/stage4_thermal_aln.ps1)
- Etap 5 (budżet masy, trzypętlowe radiatory, weryfikacja krzyżowa misji na Marsa): [stage5_integration_crossaudit.ps1](../../sim/stage5_integration_crossaudit.ps1)
- Audyt niezależny (macierz $4 \times 4$ indukcyjności $3,08\text{ H}$, straty wirowe kriostatu, penetracja fali ICRH $d_i/R_p$, $\Delta v$ orbity 1-Sol HEMO): [redteam_independent_audit.ps1](../../sim/redteam_independent_audit.ps1)
