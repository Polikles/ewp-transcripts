# EwP Transcripts — wewnętrzny przegląd cyberbezpieczeństwa i prywatności

**Wersja 20 — końcowe, scalone opracowanie PL · 2026-12-03**

Okres przeglądu: 2026-11-27–2026-12-03. Sprawdzona aplikacja: **0.26.9**, kod
`c0ea13f937b8464be0f18570b9966bb716088676`. Autor: opiekun projektu, ze wsparciem automatycznego
przeglądu kodu i testami Windows wykonanymi przez właściciela. To własny przegląd projektu,
a nie niezależny audyt. Właściciel zaakceptował raport EN v19 i opisane ograniczenia 2026-12-03.
Niniejsza wersja porządkuje zaakceptowaną treść i dodaje wymagane jednoznaczne zastrzeżenie dotyczące
offline; nie oznacza nowych testów ani zmiany programu. Zaktualizowana polityka prywatności wymaga
odrębnego zatwierdzenia. Nie uruchomiono automatycznie wydania publicznego, push ani workflow.

## 1. Wynik i zaakceptowane ograniczenia

Przegląd wykrył i doprowadził do ograniczenia konkretnych zagrożeń w konfiguracji telemetrii,
przekierowaniach HTTP i rozmiarze odpowiedzi, dynamicznych etykietach GUI, uprawnieniach do własnych
plików oraz polityce dostawców chmurowych. Wykryto też nieoczekiwany ruch natywnego WebView2 i
przygotowano opcjonalny filtr o wąskim zakresie. Interfejs, lokalna transkrypcja, zapis i odzyskiwanie,
obsługa filtra, naprawa oraz odinstalowanie mają opisane poniżej wyniki Windows, w granicach
wykonanych scenariuszy. Zachowano wszystkie pierwotne znaleziska, również naprawione lub przyjęte
jako ograniczenia środowiska i zaufania do dostawców.

**Nie możemy zagwarantować pełnego działania offline ani braku wszystkich połączeń wychodzących.
Podjęliśmy kroki, aby ograniczyć łączenie się stosowanych zależności z zewnętrznymi serwisami:**
obsługiwane wyłączenia telemetrii, lokalne adaptery korzystające z przygotowanych plików,
przygotowanie zasobów przy instalacji, syntetyczne testy modeli offline, ustawienia WebView2 i
opcjonalny filtr głównego procesu przeglądarki. Ograniczają one znane ścieżki, ale nie kontrolują
każdej biblioteki natywnej, procesu pomocniczego, usługi systemowej ani przyszłej zmiany dostawcy.
Nie wykonano pełnego testu aplikacji po odłączeniu sieci: właściciel potrzebował łączności do pracy.
Udane testy syntetyczne i wyłączone ustawienia telemetrii nie zastępują tego brakującego testu.

Filtr jest **eksperymentalny, opcjonalny i domyślnie wyłączony**. Po jawnym włączeniu z UAC tego
samego konta i restarcie blokuje pozalokalny ruch wychodzący objęty sprawdzonym selektorem głównego
procesu przeglądarki. Pięć zmierzonych procesów pomocniczych WebView2, klienci Python/chmura i
pośredniczące usługi systemowe pozostają poza selektorem. Dotyczy pasujących kopii EwP na komputerze,
a nie tylko jednego okna czy instalacji. Ograniczone czasowo obserwacje wspierają wniosek o
ograniczeniu wcześniej widzianego ruchu głównego procesu; nie uzyskano bezpośredniego dowodu
odrzucenia połączenia przez konkretną regułę Windows Filtering Platform (WFP). PASS konfiguracji
ani spokojna próbka nie dowodzą pełnej izolacji sieciowej.

2026-12-03 właściciel zaakceptował te ograniczenia. To decyzja o ryzyku na potrzeby planowania
wydania, a nie dowód, że historyczny ruch nie wystąpił lub nie może powrócić. Ręczne włączanie i
domyślne wyłączenie pozostają bez zmian. Biblioteki i modele są objęte uzgodnioną granicą zaufania
do oprogramowania zewnętrznego: rozsądne sprawdzenia projektu nie gwarantują implementacji ani
prawdziwości deklaracji dostawcy.

## 2. Zakres, metoda i model zagrożeń

Pierwszy przegląd objął dane źródłowe, generowane pliki, sekrety, adaptery CLI/przeglądarki/okna
natywnego i loopback, opcjonalne przetwarzanie zewnętrzne, instalację i cykl życia, zależności
oraz VM deweloperską. Kolejne etapy sprawdzały rzeczywiste ścieżki użycia, wprowadzały ograniczone
utwardzanie, porównywały cały graf zależności, budowały niezmienne paczki Windows, analizowały
zwracane błędy oraz autoryzowane metadane i istniejące prywatne ślady. Ostatni etap sprawdził
zwykłą naprawę i usuwanie z aktywnym filtrem, bez zmiany produktu.

Obsługiwane środowisko to zaufany **fizyczny komputer jednego użytkownika**, z sekretami związanymi
z kontem systemu operacyjnego. Program nie jest usługą dla niezaufanych wielu użytkowników ani
serwerem internetowym. Istotne zagrożenia obejmują przypadkowy lub wywołany przez zależność wypływ
danych, przekierowanie poświadczeń, złośliwe nazwy/media/pobierane modele, nadmierne odpowiedzi API,
pozostawione poufne kopie, niewłaściwy routing chmurowy i naruszenie środowiska budowania.
Złośliwe oprogramowanie działające już jako ten sam użytkownik, przejęcie administratora oraz
wrogi system lub hypervisor nie mogą zostać całościowo ograniczone przez tę aplikację. Ta granica
nie usprawiedliwia zbędnego ujawniania ścieżek czy tekstu.

Metody obejmowały analizę kodu i zależności, syntetyczne i rzeczywiste testy loopback, prywatne
pliki i zapis atomowy, rzeczywiste renderowanie w przeglądarce, lokalne regresje, kompilację i
integralność paczek, testy Windows/GPU/magazynu/GUI właściciela, obserwacje TCP/ETW z przypisaniem
procesów i filtrowaną analizę prywatnych NetLog/ETL. Nie używano produkcyjnych sekretów do prób
ataku; ogólny przegląd nie odczytywał zawartości magazynu poświadczeń, kluczy prywatnych ani nagrań.
Właściciel osobno przekazywał obserwacje testów mowy. Autoryzacja prywatnego śladu pozwalała na
filtrowane sprawdzenie nagłówków natywnych żądań; wartości sekretów pozostały prywatne i nie były
aktywnie używane. Ocena stosowalności frameworków i mapowania to oddzielne przyszłe opracowania.

## 3. Architektura i granice zaufania

CLI, GUI przeglądarkowe i natywne okno Windows współdzielą warstwę aplikacji i przetwarzania.
Host natywny osadza WebView2 i komunikuje się z lokalnym serwerem HTTP Python, zwykle na porcie
8765 interfejsu loopback. Lokalne adaptery mowy czytają zainstalowane zasoby i korzystają z bibliotek
mediów/ML. Opcjonalne adaptery chmurowe przekazują jawnie zaakceptowane audio lub tekst do usługi.
Wyniki i dane odzyskiwania to zwykłe pliki lokalne; opcjonalny zapis kluczy używa magazynu systemu.

```mermaid
flowchart TD
    U[Użytkownik: CLI, przeglądarka lub okno Windows] --> A[GUI loopback / API aplikacji]
    W[Host natywny i WebView2] --> A
    A --> L[Lokalne zależności mediów i mowy]
    A --> F[Lokalna praca, wyniki, rewizje i odzyskiwanie]
    A --> K[Opcjonalny magazyn poświadczeń OS]
    A --> C[Jawnie zaakceptowana chmura lub zgodne API]
    L --> M[Przygotowane modele i dane językowe]
    C --> P[OpenRouter / dalszy dostawca / operator API]
    W -. Natywne ścieżki runtime i systemu .-> V[Usługi dostawców]
    S[Jawna instalacja i utrzymanie] --> D[Serwery pakietów, modeli i języków]
```

Kontrole źródła strony i nawigacji ograniczają stronę, nie każde połączenie natywnego runtime.
Loopback/CSRF nie uwierzytelniają każdego klienta API jako użytkownika OS. Zgoda na transfer,
systemowa ochrona sekretów, uprawnienia plików, przypięcie integralności upstream, stan filtra
i poświadczenia deweloperskie to różne granice; potwierdzenie jednej nie dowodzi pozostałych.

## 4. Inwentaryzacja danych, zapis i retencja

Poza systemowym przechowywaniem poświadczeń aplikacja nie zapewnia ogólnego szyfrowania danych na
dysku. Uprawnienia kontrolują dostęp; szyfrowanie dysku, kopie zapasowe, indeksowanie, synchronizacja
i zrzuty zależą od hosta, którego nie sprawdzono całościowo.

| Dane / typowa lokalizacja | Zawartość i cykl życia |
|---|---|
| Oryginalne media, ścieżki wybrane przez użytkownika | Audio/wideo i identyfikujące nazwy/ścieżki. Odczytywane do przetwarzania i obliczania hashy; zwykła deinstalacja nie wybiera oryginałów. Usunięcie obszaru pracy nie usuwa oryginałów. |
| Kopie wyboru przeglądarkowego, tymczasowe `ewp-transcripts-gui-selections` | Rzeczywiste pliki w prywatnych katalogach sesji; normalne zamknięcie je sprząta. Awaria może je pozostawić. |
| Trwałe `.ewp-gui-sources/media` i `canonical` pod katalogiem wyników | Rzeczywiste nagrania lub tekst kanoniczny dla odzyskiwania, nie tylko odnośniki. Pozostają po sesji i wymagają świadomego usunięcia. |
| Tymczasowa praca przetwarzania i odtwarzacza | Wyodrębnione/zmiksowane/znormalizowane WAV, fragmenty chmurowe i podglądy. Znaczniki własności chronią sprzątanie. Domyślnie sukces usuwa pracę, błąd ją zachowuje; ustawienia, awarie i wymuszone zakończenie mogą zostawić kopie. |
| Wybrane wyniki; domyślnie `<install>/outputs` | Kanoniczne `*_results.json`, segmenty/napisy/tekst i inne eksporty, słowa/mówcy/czasy, ścieżki/nazwy/hashe źródeł, model/proweniencja/użycie. Pozostają do świadomego usunięcia; wyeksportowane kopie są niezależne. |
| Weryfikacje, kandydaci, niezmienne rewizje, audyty i słowniki | Mogą zawierać pełny tekst pierwotny/poprawiony/przetłumaczony, nazwy kontekstowe i zmiany przed/po. Pliki audytu to poufne dane transkrypcji, nie diagnostyka pozbawiona treści. |
| Stan wznowienia korekty/tłumaczenia | Zweryfikowany tekst odpowiedzi i metadane dostawcy/modelu/promptu/routingu/kosztu. Użycie ponowne ogranicza płatne wywołania, ale tworzy kolejne kopie tekstu. Brak jednego terminu wygaśnięcia. |
| Zapisana praca, `<install>/work-state` | Kolejka i planowanie, tożsamości/ścieżki źródeł, postęp i odwołania do wyników. Autozapis/odzyskiwanie są aktywne; wczytanie nie upoważnia do chmury ani nie powinno samo rozpoczynać przetwarzania. Zwykła deinstalacja je zachowuje. |
| Wariant chronionej instalacji Windows | `%LOCALAPPDATA%/ewp-transcripts/installations/<installation-hash>/work-state` i sąsiedni `outputs`; mogą istnieć także własne ścieżki użytkownika. |
| Stan samodzielnego GUI | `$XDG_STATE_HOME` lub `~/.local/state/ewp-transcripts/gui-workspaces`; jawny wybór może zmienić lokalizację. |
| Stan przeglądarki/WebView i hosta | Preferencje/odnośniki do ścieżek w pamięci przeglądarki; profil/wygląd/pozycja okna/diagnostyka pod `%LOCALAPPDATA%/EwPTranscriptsState/desktop`. Lokalne zrzuty awarii mogą zawierać pamięć. Zwykłe odinstalowanie nie gwarantuje wyczyszczenia wszystkich profili/zrzutów. |
| Zgody i konfiguracja | Zakres endpointu/operacji/polityki/dostawcy i preferencje/ścieżki w katalogach użytkownika. Nie są magazynem kluczy API. Eksporty profili/obszarów pracy trzeba sprawdzać przed wysłaniem. |
| Rekordy zarządzania procesem | PID, tożsamość czasu utworzenia, port i losowe lokalne uprawnienie zarządzające, zwykle w `%LOCALAPPDATA%/EwPTranscriptsState/locks`. Token zarządzania jest celowo zapisany prywatnie i różni się od kluczy HF/OR. Pozostały plik nie dowodzi żywego procesu. |
| Modele, cache językowe/pakietów i runtime natywny | Pliki/identyfikatory/rewizje modeli i metadane pobierania, Python/uv/NLTK/FFmpeg oraz opcjonalne pliki AMD. Część cache jest poza instalacją. Jawne usunięcie modeli ma ograniczony zakres, nie czyści całego wspólnego cache użytkownika. |
| Dzienniki operacyjne/instalacji/wsparcia | Mogą pozostać wersje/czasy/urządzenia/modele/ścieżki/błędy. Domyślne logi unikają pełnej transkrypcji/audio i kluczy; nie ma gwarancji oczyszczenia każdego zewnętrznego błędu czy zrzutu. |

Nowy własny stan POSIX używa prywatnych domyślnych uprawnień katalogów/plików (odpowiednio
0700/0600), nieprzewidywalnych prywatnych nazw tymczasowych i publikacji atomowej. Istniejące
świadomie współdzielone katalogi wynikowe nie są po cichu zmieniane. Dziedziczenie Windows i
wybrany dysk nadal wpływają na dostęp. Wybrane testy ACL/magazynu Windows przeszły; nie oznacza to
wyczerpującego audytu każdego pliku wynikowego.

Zwykła deinstalacja zachowuje pracę i wyniki; usuwanie modeli i zapisanego klucza wybiera się osobno.
Ostatnia seria zachowała 106 zapisanych w inwentaryzacji plików modeli i 22 pliki pracy według
obecności i rozmiaru. Nie hashowała treści, nie czytała sekretów ani dowolnych zewnętrznych lokalizacji.
Usunięcie nie wycofa eksportów, zdalnych logów, kopii, historii synchronizacji czy backupów i nie
jest gwarancją bezpiecznego wymazania.

## 5. Tokeny, klucze i lokalne uprawnienia zarządzające

**OpenRouter:** jawny klucz z instalatora/GUI trafia przez chronione pole i stdin procesu roboczego
lub chronioną wymianę brokera, nie jako dosłowny argument wiersza poleceń. Może pozostać tylko w
sesji albo zostać świadomie zapisany w Menedżerze poświadczeń Windows / Linux Secret Service.
Wybierane są właściwe systemowe backendy keyring; brak magazynu nie powoduje zapisu do pliku
jawnego. Źródłem może być też skonfigurowana odziedziczona zmienna środowiskowa. Sesja bez klucza
może wczytać zapisany wpis przy jawnym teście połączenia; ten test nie wysyła audio. Wpis jest
związany z kontem OS; trwałość „local machine” w Windows nie nadaje dostępu wszystkim użytkownikom.

**Hugging Face:** pobieranie z dostępem warunkowym używa świadomie podanego tokenu odczytu, przejściowo
w pamięci/środowisku instalacji i procesu roboczego. EwP nie uruchamia celowo trwałego logowania HF
ani zapisu tokenu do pliku logowania. Istniejące poświadczenia narzędzi HF są odrębnym stanem.
Środowisko i pamięć procesu nie są sejfem przeciw temu samemu kontu lub administratorowi.

**Lokalne uprawnienie zarządzające:** prywatne rekordy cyklu życia celowo zapisują lokalny token,
aby launcher rozpoznawał/ponownie otwierał lub zatrzymywał własny backend. Nie twierdzimy, że żaden
token żadnego rodzaju nigdy nie trafia na dysk. Uprzywilejowane działania natywne używają kontroli
tożsamości partnera i tego samego konta; nie uwierzytelnia to wszystkich zwykłych endpointów GUI.

Obszary pracy, profile przenośne, kanoniczne wyniki i zwykłe logi nie mogą serializować kluczy
usług. Minimalizacja błędów i syntetyczne testy wartości kontrolnych obejmują sprawdzone ścieżki,
nie wszystkie nieznane wyjątki dostawców. Schowek/historia, środowisko, swap, zrzuty, backup i lokalne
malware pozostają granicami hosta. Usunięcie wpisu OS nie usuwa każdej aktywnej kopii pamięci czy
środowiska. Nie testowano ważności prawdziwego klucza ani jego wykradania do rzeczywistego dostawcy.

## 6. Znaleziska: stan początkowy, poprawki, dowody i stan pozostały

Priorytet dotyczy pierwotnego problemu w opisanych warunkach, nie częstości incydentów. Pewność jest
największa dla sprawdzonego kodu i otrzymanych pomiarów; mniejsza dla wnętrza usług i uniwersalnej
osiągalności. Wersja spełniająca próg poprawki lub udany test nie gwarantują ogólnego bezpieczeństwa.

| ID / pierwotny priorytet | Pierwsze znalezisko | Działanie i wynik | Pozostała granica zaakceptowana przez właściciela |
|---|---|---|---|
| F01 / wysoki, prywatność i deklaracje | Domyślnie aktywne metryki pyannote mimo oczekiwania lokalności/braku telemetrii. Kod śledził pipeline/sesję/wersję/czas/liczbę mówców; w tym mechanizmie nie ustalono przesyłania nagrań/transkrypcji. | Obsługiwane wyłączenia przed importami i w procesach instalacji; kontrole Ustawienia/CLI/start/kolejka/zadanie przywracają wyłączone ustawienia i ostrzegają `TELEMETRY_REACTIVATED_DISABLED`. Testy Ustawień właściciela PASS. | Sprawdzana jest znana konfiguracja, nie nieznany kod, wcześniejszy ruch czy wszystkie pakiety. F11 osobno dowodzi możliwości ruchu natywnego. |
| F02 / wysoki, warunkowy | Sprawdzone przekierowanie urllib mogło przekazać Authorization do innego hosta/protokołu. Nie obserwowano rzeczywistego wykradzenia klucza przez dostawcę. | Wspólna odmowa przekierowań, granice URL, pomijanie proxy dla loopback i oczyszczone błędy. Syntetyczne i rzeczywiste regresje loopback/normalnych odpowiedzi PASS. | Zmieniony endpoint wymaga jawnej korekty. Wybrany pierwotny serwer dostaje przeznaczony dla niego klucz; inne transporty dostawców nie są wszystkie objęte adapterem. |
| F03 / niski–średni | Nazwa kandydata trafiała do `innerHTML`; parser potwierdził wstrzyknięcie znaczników, nie dowolne wykonanie JavaScript. | Stały DOM i `textContent`; test złośliwej etykiety w przeglądarce PASS; zachowano CSP. | Naprawiono konkretną ścieżkę, bez twierdzenia o wyczerpującej kontroli DOM/renderera. |
| F04 / średni, dostępność | Niektóre odczyty odpowiedzi tekstowych nie miały limitu. | Rzeczywisty odczyt ograniczony do 16 MiB dla tekstu i 1 MiB dla gotowości/katalogów, również bez wiarygodnej długości; regresje granicy/nadmiaru/normalnej odpowiedzi PASS. | Wolny serwer nadal podlega zwykłym timeoutom gniazd; brak dowodu ścisłego limitu całej operacji dla każdego transportu. |
| F05 / średni, prywatność i pliki | Szerokie domyślne uprawnienia, przewidywalny zapis metadanych, kopie i identyfikatory nagrań zwiększały ekspozycję. | Prywatne domyślne katalogi, atomowe nieprzewidywalne pliki tymczasowe, mniej ID w logach, prywatne kopie źródeł i oczyszczone procesy diagnostyczne; POSIX i wybrane testy Windows PASS. Zapis przy zamknięciu po usunięciu outputs naprawiony i potwierdzony. | Jawne kopie odzyskiwania/wyników/audytów/wznowienia, świadome współdzielenie, awarie i backupy pozostają. Brak szyfrowania obszaru pracy i uniwersalnej anonimizacji/usuwania. |
| F06 / średni na zaufanym desktopie; potencjalnie wysoki na wrogim hoście współdzielonym | Loopback/CSRF nie były uwierzytelnieniem użytkownika OS dla API. | Właściciel przyjął komputer jednego użytkownika i magazyn sekretów konta OS. Nie dodano niezwiązanego z potrzebami produktu systemu wielu kont. | Wrogi lokalny klient/malware może przekroczyć granicę zwykłego API. Nie wystawiać GUI jako usługi publicznej lub dla niezaufanych użytkowników. |
| F07 / średni–wysoki zależnie od danych | Założenia polityki i routingu chmury mogły prowadzić do nieoczekiwanych warunków przetwarzania. | `data_collection=deny`, bez osłabiającego fallbacku; ASR ze zmiennym dostawcą i ostrzeżeniem; jawny dostawca tekstu związany z modelem, bez fallbacku, powiązany ze zgodą/proweniencją/wznowieniem. Regresje backendu i przeglądarki PASS. | Nie zweryfikowano niezależnie retencji/trenowania/regionu; ZDR nie jest wymagane; dostawca ASR może się zmieniać. Bazowy slug tekstu może obejmować warianty/regiony. |
| F08 / ocena każdej podatności | Liczby skanera nie określały realnej stosowalności; ładowanie modeli i pobieranie były istotnymi ścieżkami. | Oceniono 145 pierwotnych wpisów; rozwiązano graf zgodności; zaktualizowano 20 pakietów pomocniczych i dodano 2 skoordynowane moduły. Zachowano datowane skany, rzeczywiste importy/dekodowanie PCM i wyniki lokalne/Windows. | Deserializacja zaufanych checkpointów, natywne parsery mediów, niepewne ścieżki pośrednie i przejęcie upstream pozostają. Bez ślepej migracji całej rodziny ML i bez gwarancji kodu dostawcy. |
| F09 / przejęcie środowiska deweloperskiego | Tożsamości VM Git/konektora/helpera oraz ich zakres/cykl życia były niedostatecznie rozróżnione. | Sprawdzono niesekretne metadane SSH/Deploy Key/uprawnień; dodano kontekst Hyper-V/SSH/odrębności projektu od właściciela; kanały osobno w sekcji 10. | Nie w pełni zweryfikowano nadania usług, zawartość helpera, lifecycle/backupy i retencję usług. Przejęcie konta może zmienić źródła/prywatną pracę/przyszłe wydania. |
| F10 / offline i prywatność, znalezione później | WhisperX mógł uruchomić downloader NLTK przy brakujących danych językowych podczas pracy. | Wczesna odmowa przy braku PL/EN, jawne przygotowanie online, adaptery lokalne i diagnostyka syntetyczna przy instalacji. Testy syntetyczne Windows i rzeczywiste large-v2 online PASS. | Zaufanie do indeksu upstream, natywne ścieżki i pełne użycie odłączonej aplikacji pozostają niepotwierdzone. Braki kończą się błędem zamiast cichego pobierania podczas nagrania. |
| F11 / potwierdzona prywatność, znalezione w Windows | WebView2 wysyłał zewnętrzne żądania aktualizacji komponentów i profilu/obrazu konta mimo wyłączonych znanych mechanizmów telemetrii. | Filtrowana atrybucja, odrzucony InPrivate, pomiar zakresu AppId, opcjonalna wąska blokada; w swoich zakresach PASS konfiguracji/GUI/lokalnego ASR/odtwarzacza/naprawy/usuwania. | Historyczna wymiana danych konta pozostaje potwierdzona. Filtr głównego procesu, brak bezpośredniego dowodu odrzucenia WFP, pomocnicy/system/dostawcy i brak gwarancji pełnego offline zaakceptowane 2026-12-03. |

### Znane ustawienia telemetrii i znaczenie kontroli

Dokumentacja sprawdzonego pyannote 4.0.7 wprost pozwala ją wyłączyć; w sprawdzonej licencji nie
znaleziono wymogu uczestnictwa w telemetrii runtime. Warunki dostępu do modelu i udostępnianie danych
konta przy uzyskaniu dostępu HF to odrębne kwestie. Znane ustawienia to
`PYANNOTE_METRICS_ENABLED=0`, `HF_HUB_DISABLE_TELEMETRY=1`, `DO_NOT_TRACK=1`,
`HF_XET_TELEMETRY_ENABLED=0`, `OTEL_SDK_DISABLED=true` oraz odpowiednie już zaimportowane flagi HF.
Kontrole nie importują ML i nie wysyłają żądań. Obsługiwane równoważne wartości wyłączenia są uznawane.
Nieoczekiwane zmiany są naprawiane i raportowane stałym ostrzeżeniem; zadanie zakończone błędem
może nie opublikować wyniku kanonicznego, więc istotny jest też log. Nie wycofa to transmisji sprzed
kontroli. Automatyczny upload awarii WebView2 i zapytania SmartScreen wewnątrz widoku wyłączono przez
obsługiwane ustawienia hosta. Lokalne zrzuty mogą pozostać; diagnostyka OS i inne aplikacje są odrębne. Kompromis
wyłączenia kontroli reputacji dotyczy ograniczonego widoku loopback; linki zewnętrzne otwiera zwykła
przeglądarka z jej ochroną. Nie wyłącza się globalnej polityki SmartScreen/systemu.

### Jawne granice chmury i API

ASR chmurowy wysyła zaakceptowane przygotowane audio i parametry; korekta/tłumaczenie wysyłają
zaakceptowany tekst/kontekst, także istotne słowniki lub dane mówców. Odszukanie klucza czy wczytanie
pracy nie zastępują zgody na transfer. Test klucza i pobranie publicznych metadanych modeli/dostawców
to odrębne działania online. Zgoda wiąże operację/endpoint/model/trasę odpowiednio do działania;
zmiana zakresu unieważnia właściwe uprawnienie lub tożsamość wznowienia. Tekst wymaga jawnego
wyboru dostawcy dla modelu, `only/order`, bez fallbacku i z deny. Endpoint transkrypcji ASR nie
obsługuje tego przypięcia dostawcy; zachowanie ASR było jawną decyzją właściciela. Deny może ograniczyć
trasy i spowodować błąd; nie jest niezależnie sprawdzoną zerową retencją, brakiem trenowania ani
stałym regionem. Operacje chmurowe nie są offline.

Lokalne zgodne API modelu to osobny proces mogący logować pełny tekst. LAN/VPN są transferami
sieciowymi również przy nazwie „lokalne”; wymagają jawnego dopuszczenia i zgody. Zwykły HTTP polega
na odrębnej ochronie hosta/warstwy sieciowej, której EwP nie weryfikuje. Retencja/usuwanie u operatora
są poza aplikacją. W tym przeglądzie utwardzania nie deklarujemy płatnego testu produkcyjnego dostawcy.

## 7. Gotowość offline i kompromis przy instalacji

Zarządzana instalacja lokalna jawnie przygotowuje wybrane modele i brakujące PL/EN `punkt_tab`
przed diagnostyką runtime i modeli. Istniejące dane są używane ponownie; brakujące modele warunkowe
wymagają akceptacji warunków i przejściowego tokenu HF. Lokalne adaptery produkcyjne stosują
`HF_HUB_OFFLINE=1` / `TRANSFORMERS_OFFLINE=1` i lokalne snapshoty, także już zaimportowane flagi.
Sprawdzony wheel WhisperX zawiera checkpoint VAD; ta ścieżka nie potrzebuje dodatkowego pobrania
VAD bez wersji. Brak komponentu zagnieżdżonego ma powodować błąd, nie cichą naprawę podczas pracy.

Procesy syntetyczne sprawdzają kolejno zainstalowane ASR, alignment PL/EN i diarization na pięciu
sekundach wygenerowanej ciszy i stałym tekście, w nowych procesach. Znane sekretne zmienne są
pomijane; wyjście zależności jest odrzucane. Zdarzenia audytowe gniazd/DNS/datagramów Python są
blokowane przed importami ML w tych procesach diagnostycznych. Limity czasu i sprzątanie własnych
plików je ograniczają. To granica testowa Python, nie firewall dla całego kodu natywnego, potomków
czy GUI. Cisza nie dowodzi jakości rozpoznawania, przejścia każdej ścieżki dekodera/embeddingu ani
użycia VRAM przy długim audio.

**Kompromis:** przygotowanie języków/modeli i kontrole wydłużają instalację/naprawę online, ale
zwiększają szansę późniejszej pracy lokalnej bez pobierania. Ostatni raport naprawy zawiera cztery
etykiety testów syntetycznych i zakończoną diagnostykę. Nie gwarantujemy pełnej pracy offline;
właściciel zaakceptował to ograniczenie. Pełnego scenariusza rzeczywistej aplikacji po odłączeniu
sieci nie wykonano; nie zaliczamy go milcząco ani nie narzucamy ponownie jako nowej bramki.

## 8. Badanie F11 i ograniczony filtr

Wczesne szerokie próbki TCP nie pozwalały mocno przypisać wszystkich połączeń WebView2 do EwP.
Dalsze pomiary stosowały kontrole rodzica/czasu utworzenia/właściciela; obecność Office/Slack nie
jest dowodem własności ruchu. Kolejne dowody zbierano bez utożsamiania adresów IP z treścią.

| Pomiar | Co ustalono | Czego nie ustalono |
|---|---|---|
| Istniejący Default NetLog, 10 403 zdarzenia | Powiązana wymiana z `edge.microsoft.com/componentupdater/api/v1/update`: POST JSON, 5592 bajty wychodzącej treści, HTTP 200, deklarowane 435 bajtów odpowiedzi; powiązania strumienia/gniazda wspierają atrybucję aktualizacji komponentów. | Nie odzyskano JSON aplikacyjnego. Ogólny opis protokołu nie ujawnia pól tej binarki. Drugi cel głównego procesu nie wystąpił tekstowo w logu. |
| Natywne ETW z filtrem PID, 121,89 s | 267 zdarzeń procesu, bez raportowanych strat/błędów, normalne zatrzymanie; 243 WinINet/24 WinHTTP, luka startowa 2,098 s; odtworzono własność TCP i host Substrate. | Bez pełnego objęcia wcześniejszych/krótkich/UDP/pomocniczych/systemowych połączeń i wszystkich natywnych API. Powtarzane wiersze gniazd nie liczą uploadów. |
| Istniejący prywatny ETL | Cztery odrębne GET z korzeniami opisanymi OneAuth: dwa obrazu i dwa profilu; rzeczywiste nagłówki zawierały niepuste Bearer i wartości związane z CID/routingiem konta. Wszystkie odpowiedzi HTTP 401 i deklarowana długość zero. Sprawdzono tożsamości/liczby wszystkich 267 zdarzeń i 48 wybranych pełnych payloadów. | Nie ustalono niezależnie wyzwalacza u dostawcy, źródła/ważności konta/tokenu ani retencji. 401 nadal oznacza wysłanie metadanych konta/autoryzacji; zerowa odpowiedź nie dowodzi poufności żądania. Nie wykazano ani powszechnie nie wykluczono wycieku audio/transkrypcji. |
| Obsługiwany InPrivate, A1/B1/B2/A2 | Liczby docelowych zdarzeń 0/4/4/4; obie sesje prywatne nadal wysyłały żądania i traciły trwały syntetyczny znacznik. | Pusty pierwszy zwykły przebieg nie pozwala wiarygodnie porównać częstości. Tryb prywatny nie spełnił blokowania ani trwałości; został odrzucony. |
| Próba tagowania AppId | Główny proces oznaczony, pięciu zmierzonych pomocników bez tagu; odrębne drzewo kontrolne bez tagu; wszystkie 12 odczytów udane. | Tag głównego procesu nie obejmuje całego drzewa i nie dowodzi blokowania sieci. Wcześniejsze błędy prób poprawiono przed tym wynikiem. |
| Tymczasowy filtr główny v4 | 54 kontrole reguły PASS; 74,86 s/13 zdarzeń: cztery uchwyty żądań, zero zdarzeń odpowiedzi i zero Established zewnętrznego TCP głównego procesu w 24 rundach; GUI/odtwarzacz/przewijanie właściciela PASS. Sprzątanie potwierdzone. | Wspiera ograniczenie ruchu, nie dowodzi zatrzymania tworzenia żądań, konkretnego odrzucenia w jądrze, obserwacji całego ruchu czy izolacji pomocników. |
| Odczyt istniejącego dziennika Security WFP | Zapytanie administratora tego samego konta o wąskim zakresie zakończyło się bez dopasowanych odrzuceń i bez raportowanych błędów zakresu/odczytu. | Nieznany historyczny stan audytu i format rzeczywistego dodatniego wpisu; brak wpisów nie dowodzi ani braku blokady, ani blokady. Nie włączano globalnego audytowania. |
| Integracja filtra do 0.26.9 | Ręczne włączanie, anulowanie, restart, ograniczony status zwykły/pełny uprzywilejowany, wyłączanie/pamiętanie OFF i GUI PASS w opisanych wersjach; lokalne ASR/odtwarzacz działały. Ostatnia naprawa/usuwanie PASS. | Konfiguracja i funkcjonalność nie są pomiarem odrzucania pakietów ani kwalifikacją wszystkich systemów/profili zarządzanych/awarii. |

Wartości nagłówków, identyfikatory konta, dokładne PID/adresy, prywatne ścieżki i surowe ślady nie
są publikowane. Pliki z sekretami pozostają chronione na VM; tokenu nie dekodowano, nie odtwarzano
ani nie sprawdzano jego ważności. Wczesny oczyszczony log pomijał Authorization obecne w natywnych
nagłówkach; braku pola w zminimalizowanym eksporcie nie wolno utożsamiać z brakiem w transmisji.

Zintegrowany filtr sprawdza chronioną własność/rejestr/hash polityki, dokładny kształt reguły,
efektywne magazyny i profile. Normalny start nie podnosi automatycznie uprawnień i nie naprawia
sam polityki. Windows odmawiał zwykłej inwentaryzacji CiTool (`0x80070005`): zwykły status podaje
ograniczenie, a jawne UAC tego samego konta umożliwia pełny odczyt. Włączenie wymaga restartu dla
nowych tagów. Wyłączenie usuwa blokadę; tagi mogą pozostać do końca procesu. Deinstalacja usuwa
własny filtr przed programem i zatrzymuje się przy błędzie sprzątania. Nie usuwa celowo obcych
reguł/polityk wildcardem. Zakres pozostaje głównym procesem i pasującymi kopiami na komputerze;
pełna inwentaryzacja polityki nadal nie jest testem sieci.

Koszty są jawne: osadzony kontroler/polityka/rejestr, UAC/restart/odzyskiwanie i stałe sprawdzanie
zgodności Windows/runtime. Pierwszy instalator z filtrem wzrósł o około 99 KiB względem 0.26.6
(także przez poprawkę uv); wydanie UI 0.26.9 dodało 1024 bajty wobec 0.26.8. Nie dołączono drugiego
silnika przeglądarki. Wariant osobnego runtime wymagałby dużego pobrania i utrzymywania pilnych
poprawek bezpieczeństwa przez projekt, kontroli integralności/ACL/wdrożenia i cyklu życia. Nie
przyjęto go. Aktualizacje/podatności/zgodność, selektor i sprzątanie trzeba sprawdzać w każdym
pakiecie prac funkcjonalnych i wydaniu; nie zamrażać aktualizacji Evergreen dla ciszy sieciowej.
Poprawki samodzielnie dołączonego .NET wymagają przebudowania EXE, nie tylko aktualizacji globalnego .NET.

## 9. Stosowalność podatności, zgodność i aktualizacje

Pierwsza datowana inwentaryzacja miała 165 rekordów, 145 wierszy pakiet/główny ID, 143 grupy aliasów
i 13 pakietów. To liczby inwentaryzacji/deduplikacji, nie 145 wykazanych ataków. Dodatek A zachowuje
każdy wpis z funkcją i oceną znaczenia dla programu. „Nieosiągnięte w sprawdzonym workflow” nie
oznacza udowodnienia nieosiągalności całego kodu pośredniego.

Istotne potwierdzone ścieżki to rekonstrukcja zaufanych checkpointów pyannote/Lightning, także
`weights_only=False`, oraz jawne pobieranie HF/NLTK, TLS, blokady cache i rozpakowywanie. Przypięty
model nadal jest zaufanym kodem, jeśli loader deserializuje stan mogący wykonać kod. Wiele alertów
obrazu, serwera, treningu, innych modeli i parserów korpusów dotyczy niewykorzystywanych sprawdzonych
funkcji; niepewne ścieżki tensorów/czytników pozostają niepewne. Media użytkownika nadal trafiają
do natywnych dekoderów; wynik audio nie unieważnia znaczenia parserów kontenerów/wideo.

Rozwiązano i sprawdzono cały graf platform zamiast wymieniać sam Torch. WhisperX 3.8.6 wymaga
Torch/TorchAudio 2.8.x, TorchVision 0.23.x, TorchCodec >=0.6,<0.8 i Hub <1.0. Zachowana rodzina to
Torch/Audio 2.8.0, Vision 0.23.0, Codec 0.7.0, pyannote 4.0.7, Transformers 4.57.6 i Hub 0.36.2
(rodzina CUDA 12.8). Nowsze sprawdzone rodziny zmieniały ABI/Hub/modele. Nie podstawiano po cichu
prerelease/forka ani pojedynczego pakietu zamiast właściwej kwalifikacji.

| Pakiet pomocniczy | Pierwszy lock → sprawdzony lock V3 |
|---|---|
| aiohttp; certifi; filelock | 3.14.3 → 3.14.5; 2026.7.22 → 2026.11.20; 3.32.2 → 4.3.2 |
| lightning / pytorch-lightning; mako; multidict | 2.6.5 → 2.6.6; 1.3.12 → 1.4.3; 6.7.1 → 6.9.1 |
| nltk; pillow; setuptools; urllib3; yarl | 3.10.1 → 3.10.4; 12.3.0 → 13.0.0; 83.0.0 → 84.2.1; 2.7.0 → 2.8.0; 1.24.5 → 1.25.1 |
| Skoordynowane OpenTelemetry | API/exporter/proto/SDK 1.44.0 → 1.45.2; semantic conventions 0.65b0 → 0.66b2; dodane dwa wydzielone moduły transport/common 0.66b2; zachowane wyłączenia. |

Zapytanie OSV V3 objęło 154 nazwane/wersjonowane wpisy plus lokalny workspace (155 wpisów lock):
pozostało 20 rekordów Torch/Transformers. Nie zwrócono wpisów dla 11 zaktualizowanych pierwotnych
pakietów; 130 wierszy spełniało raportowane progi wersji poprawionych, a 15 Torch/Transformers
pozostało bez deklarowanej naprawy wersją. To datowane obserwacje skanera/wersji, nie bieżąca pełna
liczba podatności ani uniwersalne bezpieczeństwo runtime. Przy scalaniu nie wykonano nowego pełnego
skanu; sprawdzenie komponentów przed wydaniem i później pozostaje konieczne.

Dwa dodatkowe znaleziska V3 mają tu jednoznaczne aliasy: **DEP-MAKO** (lokalne F11 w V3), obejście
ścieżki Windows TemplateLookup przez URI z literą dysku, GHSA-5639-2j2p-m4mx / PYSEC-2026-4243;
aktualizacja do 1.4.3 ponad raportowaną poprawkę 1.4.2. W sprawdzonej ścieżce EwP URI szablonu
użytkownika nie trafia do Mako (Optuna → Alembic → Mako, nie GUI stdlib). **DEP-PILLOW** (lokalne F12
w V3), ujawnienie niezainicjalizowanej pamięci Image.quantize przy pustej palecie,
GHSA-rfgq-q3w2-pmv2; aktualizacja do raportowanej poprawionej 13.0.0. Nie znaleziono odpowiadającego
wywołania z niezaufanym obrazem w ścieżce audio. To inne kwestie niż sieciowe F11. Oba zniknęły
z końcowej odpowiedzi OSV V3; importy nadal przechodziły. Nie pokazano ataku na EwP.

Przegląd natywny rozróżniał również FFmpeg 7.1.5, osobne biblioteki w PyAV 18, CPython 3.12.16/OpenSSL,
.NET SDK 10.0.404/samodzielnie dołączony 10.0.15, WebView2 SDK 1.0.4370.26 i ostatni zmierzony
Evergreen 158.0.4370.45. SDK i silnik to różne wersje. Późniejszy uv 0.13.9 → 0.13.10 był
zweryfikowaną hashami poprawką bezpieczeństwa parsera; opis upstream i pole strukturalne wersji
poprawionej były niespójne, więc nie wywnioskowano uniwersalnej naprawy. Zgodność sterownika NVIDIA
nie oznacza aktualności bezpieczeństwa. Eksperymentalne ścieżki AMD/natywne/sterowników nie są w
pełni zakwalifikowane; dodatek natywny i lock nie audytują każdej osadzonej binarki.

## 10. VM deweloperska, dostęp do repozytorium i ryzyko łańcucha dostaw

Właściciel podaje, że jedna VM Hyper-V służy temu projektowi, działa na jego stacji, tylko on ma
dostęp przez SSH w Windows Terminal i VM nie ma dostępu do niepowiązanych projektów/usług. To
kontekst operacyjny właściciela, nie niezależnie sprawdzone ograniczenia po stronie usług.

| Kanał | Zaobserwowane możliwości / pozostała niepewność |
|---|---|
| Git SSH | Powitanie klucza wdrożeniowego dla repo oraz alias/IdentityFile/IdentitiesOnly. Ten origin korzysta z SSH, nie PAT. Wcześniejsze push oznaczają realne znaczenie zapisu; aktualnego read_only rejestracji, rotacji/wygaśnięcia nie odczytano. Deploy Key sam nie nadaje ogólnego administrowania API/Actions/Pages. |
| Helper HTTPS Git | Skonfigurowany `store`; brak standardowego pliku poświadczeń. To nie dowód aktywnego PAT ani jego użycia. Jeśli używany, git-credential-store zapisuje jawnie; własnych lokalizacji/zakresów/zawartości celowo nie czytano. |
| Połączona usługa GitHub/API | Osobne narzędzie udostępnia API/workflow/artefakty. Nazwy funkcji nie dowodzą wszystkich uprawnień konta. Nie sprawdzono niezależnie typu GitHub App/OAuth/PAT, faktycznych zakresów, zapisu/odświeżania/unieważniania i retencji. Zakres klucza VM nie ogranicza automatycznie tej usługi. |
| Istniejące CI | Sprawdzony workflow miał contents:read, publiczne zadania, przypięte akcje, nietrwałe poświadczenia checkout i ograniczoną retencję. Token tymczasowy jest odrębny od SSH/konektora. W tym przeglądzie nie wdrożono OIDC/Attestations; nie zbadano wszystkich polityk konta. |
| Konto VM / dostęp przychodzący | UID 1000, home 0750, katalog SSH 0700, klucz prywatny/config/authorized_keys 0600; niektóre katalogi projektu 0775 za katalogiem home. Ryzyko zapisu grupowego nie oznacza anonimowego dostępu wszystkich. Nie widziano agenta/forwardingu SSH. Port 22 nasłuchiwał; nie sprawdzono całości zasięgu/firewalla/logowania/hypervisora. |

Niesandboxowana próba metadanych miała zerowe effective capabilities oraz NoNewPrivs/Seccomp zero
dla tego wywołania; `sudo -n -l` nie powiodło się. Nie dowodzi to trwałego braku uprawnień ani pełnego
sandboxingu hosta. Zgody narzędzia ograniczają część wykonań, nie każdy kod tego UID. To samo konto
ma dostęp do źródeł, Deploy Key, prywatnych dowodów/korpusów i wejść przyszłego buildu; przejęcie
może wpłynąć na wydania. Wąski klucz ogranicza zakres konta, nie szkodę zapisu w repo. Nadania
usługi mogą być osobne/szersze. Szyfrowanie dysku, snapshoty/backupy, zaufane grupy, lifecycle klucza
i pełne zarządzanie konektorem nie zostały niezależnie zbadane.

Narzędzia deweloperskie/asystenta i świadomie przesłane załączniki to odrębne przepływy;
„aplikacja nie wysłała audio” nic nie mówi o pliku świadomie podanym narzędziu. Nie gwarantujemy
retencji historii asystenta u jego dostawcy. Prywatne korpusy, ślady, klucze i autoryzowane URL
pobrań nie trafiają do Git/publicznego CI. Unieważnienie musi obejmować rejestrację klucza/aplikacji/
tokenu w usłudze, nie samo skasowanie pliku. W tym przeglądzie nie rotowano poświadczeń i nie dodawano
uprawnień. Dokładniejszy audyt konta/konektora jest przyszłą pracą o ustalonym zakresie, nie
wymyśloną już zweryfikowaną kontrolą.

## 11. Testy i historia przeglądów: co rzeczywiście potwierdzono

| Etap | Zakres, wynik i korekta |
|---|---|
| V1, 2026-11-27/28 | Stan kodu/danych/sekretów/zależności/VM; F01–F09. Syntetyczne próby przekierowania/HTML/uprawnień nie dowodziły produkcyjnych ataków. |
| V2, 2026-11-28 | Wyłączenia telemetrii, HTTP/DOM/prywatny stan/dostawcy, stosowalność 145 wpisów; 1298 lokalnych testów. Wykryto F10 pobierania brakujących języków. |
| V3 i dodatek natywny, 2026-11-28 | Graf/aktualizacje, jawne przygotowanie/procesy offline, rzeczywiste importy CPU/PCM; 1315, następnie 1322 testy dla dwóch wersji Python i 19 integracyjnych. Kompilacja/inwentaryzacja nie były wykonaniem na Windows. Zachowano DEP-MAKO/DEP-PILLOW. |
| V4–V6, 2026-11-29–12-01 | Syntetyczne GPU/magazyn właściciela PASS, ale GUI początkowo FAIL po aktualizacji i czystej instalacji; SelfTest instalatora FAIL w kolejnych fixture. Poprawiono start/CSP, izolację cache w testach, fixture brokera i zapis; wysłane paczki niezmienne. Rzeczywiste large-v2 online i zamykanie/otwieranie PASS; poprawiona atrybucja. |
| V7–V11, 2026-12-01 | SelfTest instalatora 0.26.6 PASS: exit 0, 50 nazwanych grup, rzeczywiste asercje brokera tego samego konta/prywatnej ekstrakcji. Zapis po usunięciu outputs potwierdzony. NetLog i ETW/prywatny przegląd stopniowo przypisały F11; to nowy dowód prywatności, nie tylko błąd funkcjonalny. |
| V12–V15, 2026-12-02 | Odrzucono InPrivate; zakres AppId zmierzono po naprawach schematu/celu/pustego pollingu. Poprawiono atomowy dziennik z pustym backupem, śledzenie źródła magazynu i interpretację null pakietu. Końcowa ograniczona obserwacja/GUI PASS; istniejący dziennik odrzuceń nierozstrzygający. |
| V16–V18, 2026-12-02 | Ręczny filtr: włączenie/anulowanie/odtwarzacz/lokalne ASR/wyłączenie PASS. Błąd zwykłej inwentaryzacji sprowadzony do odmowy CiTool; jawny pełny odczyt oddzielony od zwykłych kontroli lokalnych. W 0.26.9 krótszy status i okna stosowania/sprawdzania. Przyczyna SelfTest starego wycofanego narzędzia pozostaje nieznana; późniejszy PASS jej nie ustala. |
| V19, 2026-12-02/03 | UI 0.26.9 kroki 1–4 PASS; rzeczywisty odczyt 4 etapów/19 kontroli naprawy/usuwania PASS, potwierdzona diagnostyka/kolejność/zachowanie danych. Bez nowego pomiaru ruchu i zmiany kodu. |
| V20, 2026-12-03 | Właściciel akceptuje v19/ograniczenia. Samowystarczalne scalenie EN/PL i projekt polityki nie dodają deklaracji testów ani działania; archiwum zachowane. |

Ostatnia odpowiednia bramka kodu przed zmianami dokumentacji miała **1348 testów PASS, 20 pominiętych,
2 istniejące ostrzeżenia fork**, Ruff/format i mypy (127 plików). Integracja: **19 PASS, 4 wyłączone
z wyboru**. Początkowe odmowy loopback sandboxa po autoryzowanym uruchomieniu przeszły; nie były
błędami aplikacji. W datowanych pracach objęto złośliwe etykiety/CSP/routing/zapis w przeglądarce,
rzeczywisty HTTP loopback, atomowy IO, prywatne błędy/eksport i kompilację natywną. Nie deklarujemy
ponowienia niezmienionych zestawów przy redakcji.

Końcowy zestaw Windows (kod `2406bc9e392538507625de3057c31bd8117580dc`) używał zwykłego Start i
kontynuacji jako administrator tego samego konta, prywatnych ACL/atomowych kotwic sesji i odczytów
OS. Sam nie wykonywał naprawy/usuwania; właściciel robił to ręcznie.

| UTC 2026-12-03 | Etap | Wynik |
|---|---|---|
| 08:52:30 | Start | SESSION_READY; 2 kontrole wersji/lokalnego filtra PASS. |
| 08:56:28 | BeforeRepair | PASS_BEFORE_REPAIR; 5 kontroli bazowych/tożsamości/pełnej konfiguracji/danych. |
| 09:03:08 | AfterRepair | PASS_AFTER_REPAIR; 7 kontroli. Nowy runtime tej samej wersji; ten sam GUID/hash polityki; wszystkie poprzednie ID obcych polityk obecne. |
| 09:06:56 | AfterUninstall | PASS_AFTER_UNINSTALL; 5 kontroli. Brak własnej reguły w PersistentStore/ActiveStore, brak własnej polityki live, brak znanych plików kontrolnych/programu, dane zachowane. |

Oba pomiary po operacjach mają 106 plików modeli, 22 pracy i zero braków/zmian/odświeżeń. To
obecność/rozmiar, nie retencja magazynu klucza, pełne porównanie treści polityk czy dowolne własne
lokalizacje. Raport naprawy: doctor ready=true/11 PASS i cztery etykiety testów modeli. Raport
usuwania: filtr pomyślnie usunięty przed plikami programu. Właściciel osobno potwierdził koniec
usuwania przy otwartym kreatorze i zniknięcie ostatniego pliku przy zamknięciu, z zachowaniem
outputs i pracy. Kontrole bezpieczeństwa zachowały niepowiązany skrót; nie twierdzimy, że usunięto
każdy skrót pulpitu.

SelfTest zestawu PASS na Windows, także rzeczywiste ACL/pliki i zablokowany cel; symulacje systemu
pozostają symulacjami. Niezależnie sprawdzono ZIP/JSON/liczby/etapy/czasy i znaczniki raportów.
Otrzymany PASS nie jest analizą forensic każdego prywatnego rekordu; PRIVATE-session.json został
na komputerze właściciela i nie był wymagany.

## 12. Tożsamość dowodów i odtwarzalność

Raport zawiera istotne znaleziska, lokalizacje/retencję, wyniki testów i zaakceptowane kompromisy.
Odsyłacze poniżej służą wyłącznie pogłębieniu szczegółów; nie są konieczne do zrozumienia wniosków.
Nie udostępnia się nagrań, kluczy, prywatnych ścieżek i dowodów z sekretami.

| Niezmienny dowód | Rozmiar / SHA-256 |
|---|---|
| Zestaw testowy Windows 0.26.9 | 136 252 741 B / `c08e548b1ad6e3f172808a08bbe7aaba1c55b79defdfe29d4b7e272315ac5be5` |
| Zestaw naprawa/usuwanie v1 | 36 371 B / `810170d6852b75ce1009b0dc32da6c795dfc6ecde094b0f7283fabe262365478` |
| Zwrócony ZIP metadanych czterech etapów | 875 B / `bb9a8729b53ff0236c06b97bcec26beb9e53aa5eb411cc356de4ed303bbc66b1` |
| Raport naprawy | 13 524 B / `aaf8d3b36331040bba6ff7464206c708575787fe21a5e77508a280febaa8f111` |
| Raport odinstalowania | 1604 B / `0016cd52872f59009263801a12717c9aaf0588c5d4f573c44d27b0c5a0562ea1` |

Analiza obejmowała m.in. `telemetry.py`, `provider_http.py`, `web_server.py`, `storage.py`,
`workdirs.py`, adaptery poświadczeń/zgód/dostawców, `engines/whisperx.py`, `engines/pyannote.py`,
instalator `manager.py`, natywne `Program.cs` / `NativeFilter.ps1` i ich regresje. Nazwy pomagają
odtworzyć sprawdzenie; istotne działanie opisano wyżej bez konieczności czytania źródeł.

Opcjonalne szczegóły: [zaakceptowana chronologia EN v19](archive/2026-12-03-security-privacy-review-EN-v19.md),
[pierwotny v1](archive/2026-11-28-security-privacy-review-EN-v1.md),
[ścieżki v2](archive/2026-11-28-security-privacy-review-EN-v2.md),
[porównanie zależności v3](archive/2026-11-28-security-privacy-review-EN-v3.md),
[inwentaryzacja natywna](archive/2026-11-28-native-component-inventory-EN.md),
[dowody naprawy Windows](../checkpoints/2026-12-03-f11-maintenance-review-evidence.json).
Starsze raporty pozostają niezmienione w `archive`.

Źródła pierwotne użyte w datowanych przeglądach, nie nowe potwierdzenie obietnic dostawców:
[wyłączenie pyannote](https://github.com/pyannote/pyannote-audio/blob/4.0.7/README.md#telemetry),
[ustawienia HF](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables),
[prywatność WebView2](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/data-privacy),
[routing OpenRouter](https://openrouter.ai/docs/guides/routing/provider-selection),
[wymagania WhisperX](https://github.com/m-bain/whisperX/blob/v3.8.6/pyproject.toml).
Dokumentacja wspiera wybory konfiguracji; granice pewności ustalają obserwacje i testy opisane w
raporcie. Odsyłacze nie oznaczają nowego całościowego skanu zależności.

## 13. Zaakceptowane kompromisy, niewykonane prace i kolejne działania

Właściciel zaakceptował raport i ograniczenia 2026-12-03, żądając wyraźnego stwierdzenia, że mimo
ograniczania połączeń zewnętrznych nie można gwarantować pełnego offline. Przyjęte kompromisy to:
zaufany komputer jednego użytkownika, lokalny jawny zapis/odzyskiwanie, obsługiwane zamiast
uniwersalnych kontrole telemetrii, zaufanie do dostawców/modeli i skoordynowane aktualizacje ML,
koszt przygotowania online dla gotowości offline, deny-only i zmienny ASR z jawnym routingiem tekstu
oraz ograniczony opcjonalny filtr zamiast osobnego runtime. Akceptacja nie usuwa znalezisk.

Nie wykonano lub nie dowiedziono: pełnego odłączonego GUI; wszystkich GPU/Windows i fizycznego AMD;
każdego wymuszonego przerwania/odzyskiwania/błędu; odrzucenia przez konkretną regułę WFP; pełnego
ruchu pomocników/OS/native/UDP/wczesnego startu; retencji dostawców/ważności konta/tokenów; całego
kodu pośredniego/binarek; pełnego zarządzania nadaniami usług i backupami VM; integralności treści
zachowanych danych/modeli i bezpiecznego wymazania. Właściciel wyłączył bieżące testy aktualizacji/
przywracania wersji sprzed filtra; przyszłą bazą przywracania będzie pierwszy publiczny release.
Wyłączone/niedostępne przypadki nie stają się PASS i nie wracają jako nowe natychmiastowe bramki.

Dalej: przekazanie samowystarczalnej prezentacji EN/PL i odrębna akceptacja zaktualizowanej
polityki prywatności. Akceptacja raportu i ryzyka pozostaje w mocy. Następnie uzgodnione Attestations i formalna lista wydania. Pierwsze
wydania mogą być niepodpisane. Raport nie wdraża Attestations. Nie wykonano push, Actions, płatnych
wywołań, publikacji, nowego instalatora ani domyślnego włączenia filtra. Mapowanie frameworków
nastąpi osobno. Pozostają kontrole komponentów/licencji/notices/dokumentacji przy wydaniach i
możliwość wyłączenia filtra, jeśli zgodność się zmieni.

## Dodatek A. Wszystkie 145 pierwotnych porównań podatności

Tabela jest tłumaczeniem datowanego porównania V3 zachowanego w zaakceptowanym v19, nie nowym skanem.
Zawiera każdy pakiet/ID, funkcję, ocenę znaczenia dla programu i działanie wersją, aby nie wymagać
otwierania innego pliku. Sekcja 9 wyjaśnia 130 progów poprawionych / 15 zachowanych oraz niebezpieczne
ładowanie checkpointów. „Kwalifikacja sprzętowa była wtedy oczekująca” dotyczy 2026-11-28; nie
unieważnia późniejszych wybranych wyników Windows z sekcji 11. Nieużyta sprawdzona funkcja nie
dowodzi uniwersalnej nieosiągalności; niepewne ścieżki pozostają niepewne. Dodatkowe DEP-MAKO i
DEP-PILLOW, spoza pierwotnego zestawu, opisano w całości w sekcji 9. Identyfikatory, odsyłacze i
wersje są zgodne z EN; techniczna ocena została przetłumaczona bez zmiany klasyfikacji.

| Pakiet / pierwotny ID | Pierwotna funkcja i ocena | Wersja V3 / działanie |
|---|---|---|
| aiohttp / [PYSEC-2026-4366](https://github.com/advisories/GHSA-5wr8-gcqf-gqf3) | Początkowy timeout keepalive serwera. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4365](https://github.com/advisories/GHSA-494j-54xm-rwp3) | Zakres transportu ciasteczka Secure klienta. **Warunkowe; pośrednie użycie klienta HTTP niepotwierdzone.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4368](https://github.com/advisories/GHSA-9xw5-w5jj-pvcg) | Wyczerpanie deskryptorów multipart serwera. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4369](https://github.com/advisories/GHSA-f9xw-jh8m-3mwq) | Zaufanie do schematu celu żądania serwera. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4370](https://github.com/advisories/GHSA-gx76-c99x-2c96) | Zakres ciasteczek domeny nadrzędnej klienta. **Warunkowe; pośrednie użycie klienta HTTP niepotwierdzone.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4367](https://github.com/advisories/GHSA-6cjc-53gc-5rqm) | Zamykanie połączeń HTTP Max-Age. **Warunkowe; pośrednie użycie klienta HTTP niepotwierdzone.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4371](https://github.com/advisories/GHSA-pqxq-w44r-73xw) | Ramkowanie serwera w czystym Python. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4389](https://github.com/advisories/GHSA-2g87-pp6c-29x5) | Buforowanie niepełnych ramek WebSocket. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4394](https://github.com/advisories/GHSA-24c4-3p7v-29cm) | Skanowanie fragmentów multipart base64. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4393](https://github.com/advisories/GHSA-xgw8-8ccx-rmqh) | Przetwarzanie formularza URL-encoded serwera. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4391](https://github.com/advisories/GHSA-jm3w-gw2p-xjfj) | Dopasowanie wildcard w add_domain serwera. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4395](https://github.com/advisories/GHSA-3rp8-rxj8-mvjw) | Arytmetyka długości natywnej ramki WebSocket. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4392](https://github.com/advisories/GHSA-5pv8-vvhc-h7jv) | Rozrost magazynu Set-Cookie klienta. **Warunkowe; pośrednie użycie klienta HTTP niepotwierdzone.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4398](https://github.com/advisories/GHSA-28qf-cpwq-vmc2) | Duplikowanie kolejki potokowanych żądań serwera. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4400](https://github.com/advisories/GHSA-5rmc-48h2-hvcm) | Kontrola napływu kolejki WebSocket. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4397](https://github.com/advisories/GHSA-pw86-h8fm-j323) | Buforowanie przejścia protokołu serwera. **Nieosiągnięte w sprawdzonym workflow.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| aiohttp / [PYSEC-2026-4399](https://github.com/advisories/GHSA-h4cc-hm5h-fmm9) | Buforowanie elementów dekompresji HTTP. **Warunkowe; pośrednie użycie klienta HTTP niepotwierdzone.** | 3.14.5. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| certifi / [PYSEC-2026-4320](https://github.com/advisories/GHSA-6q48-6c7w-9gw2) | Pakiet CA i zaufanie do naruszonego pośredniego łańcucha. **Warunkowa ekspozycja produkcyjnego pobierania/TLS.** | 2026.11.20. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112940](https://github.com/advisories/GHSA-v4x8-3wr5-3wq8) | Ścieżki dziennika blokady czytelnik/pisarz SQLite (POSIX). **Nieosiągnięte przy sprawdzonym wyborze blokady downloadera.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112913](https://github.com/advisories/GHSA-9vhv-jxww-xfm5) | Pliki towarzyszące blokady czytelnik/pisarz SQLite (Windows). **Nieosiągnięte przy sprawdzonym wyborze blokady downloadera.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112907](https://github.com/advisories/GHSA-567q-5qvw-pf92) | Wyścigi oplock miękkiej blokady Windows. **Warunkowa ekspozycja cache/systemu plików.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112938](https://github.com/advisories/GHSA-m462-7rxw-wvpg) | Wyścig ścieżki katalogu StrictSoftFileLock. **Nieosiągnięte przy sprawdzonym wyborze blokady downloadera.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112936](https://github.com/advisories/GHSA-j8f7-rjxc-mr56) | Symlinki blokady czytelnik/pisarz SQLite. **Nieosiągnięte przy sprawdzonym wyborze blokady downloadera.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112910](https://github.com/advisories/GHSA-8mx5-7m5m-r77g) | Dziedziczenie ACL blokady Windows. **Warunkowa ekspozycja cache/systemu plików.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112909](https://github.com/advisories/GHSA-69hj-f68j-2879) | Obcięcie istniejącego pliku UnixFileLock. **Warunkowa ekspozycja cache/systemu plików.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112911](https://github.com/advisories/GHSA-9c4x-gm8v-wgc4) | Przejęcie drzewa własności miękkiej blokady. **Nieosiągnięte przy sprawdzonym wyborze blokady downloadera.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112939](https://github.com/advisories/GHSA-rfpc-qcw5-3pc4) | Fałszowanie znacznika starego właściciela miękkiej blokady. **Warunkowa ekspozycja cache/systemu plików.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112915](https://github.com/advisories/GHSA-cwqr-hh33-gh44) | Ładowanie schematu SQLite blokady czytelnik/pisarz. **Nieosiągnięte przy sprawdzonym wyborze blokady downloadera.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112935](https://github.com/advisories/GHSA-fq56-3cx3-fjxp) | Tożsamość starego inode/mtime miękkiej blokady. **Warunkowa ekspozycja cache/systemu plików.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| filelock / [CVE-2026-112908](https://github.com/advisories/GHSA-6627-m3xw-93mp) | Uprawnienia katalogu przejęcia StrictSoftFileLock. **Nieosiągnięte przy sprawdzonym wyborze blokady downloadera.** | 4.3.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| lightning / [PYSEC-2026-3624](https://github.com/advisories/GHSA-qqmf-gpg7-g8gw) | Wykonanie checkpoint _load_state / _instantiator. **Warunkowa produkcyjna ścieżka ładowania modelu POTWIERDZONA.** | 2.6.6. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| multidict / [PYSEC-2026-4244](https://github.com/advisories/GHSA-54p9-h82j-f925) | Wyciek referencji przy odwróconej sumie/różnicy items-view. **Nieosiągnięte w sprawdzonym workflow.** | 6.9.1. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3726](https://github.com/advisories/GHSA-3hhw-38pf-pxj6) | Czytnik korpusu IPIPAN. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3736](https://github.com/advisories/GHSA-3gq4-3j92-5w49) | Konstruktory czytników korpusu i korzenie SQLite. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3739](https://github.com/advisories/GHSA-cw6x-m8jw-qmrh) | Rekurencyjna gramatyka FeatStructReader. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3738](https://github.com/advisories/GHSA-ww6m-cw3f-q94g) | Przetwarzanie długiego tokenu PorterStemmer. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3735](https://github.com/advisories/GHSA-x99w-6fgc-pmfw) | Rozwiązywanie przestrzeni nazw AllowlistUnpickler. **Zależne od ścieżki; niebezpieczny loader nieosiągnięty w sprawdzonej gałęzi Punkt.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3737](https://github.com/advisories/GHSA-p4rw-rvv2-7xwr) | Ścieżki symlinków czytników korpusu. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3741](https://github.com/advisories/GHSA-f794-5jv7-7672) | Rozpakowywanie downloadera do istniejących hardlinków. **Warunkowa ekspozycja instalacji/pobierania.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3740](https://github.com/advisories/GHSA-8mgp-746c-j5xp) | API ścieżek artefaktów modeli. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3733](https://github.com/advisories/GHSA-6ww7-3frv-cqxh) | Żądania HTTP pathsec przez proxy. **Warunkowa ekspozycja instalacji/pobierania.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3749](https://github.com/advisories/GHSA-m4rf-3fr8-xwx3) | Opcje JVM Java dla pojedynczego wywołania. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3748](https://github.com/advisories/GHSA-97qj-x29f-37w7) | Parsowanie wewnętrznych encji XML. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3751](https://github.com/advisories/GHSA-w3v8-gmh9-3wv7) | Regex wywołującego tgrep. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3752](https://github.com/advisories/GHSA-8mpw-7fpc-4gqj) | Parsowanie regex TEI Pl196x. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3790](https://github.com/advisories/GHSA-cv22-g7mw-8v73) | Ścieżki tabel języków Crubadan. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3789](https://github.com/advisories/GHSA-f833-7jw8-xwrv) | Przejście ścieżki ramki Framenet. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3868](https://github.com/advisories/GHSA-6hwm-xvph-95vm) | Wyszukiwanie programu Graphviz dot. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3871](https://github.com/advisories/GHSA-vp2x-qp44-57v7) | Skanowanie fragmentów XMLCorpusView. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3867](https://github.com/advisories/GHSA-5gh2-94qg-qppq) | Przejście zagnieżdżonych nazw globalnych AllowlistUnpickler. **Zależne od ścieżki; niebezpieczny loader nieosiągnięty w sprawdzonej gałęzi Punkt.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [PYSEC-2026-3869](https://github.com/advisories/GHSA-ff5c-cp5c-9wjf) | Wyszukiwanie RecursiveDescentParser. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-126303](https://github.com/advisories/GHSA-8fx7-8jr8-84rv) | Wyszukiwanie SteppingRecursiveDescentParser. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-126304](https://github.com/advisories/GHSA-qg35-44qx-7vrr) | Zagnieżdżone korzenie YCOECorpusReader. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-126300](https://github.com/advisories/GHSA-ffr9-mgrr-wcvr) | Odtwarzanie cudzysłowów zakresu TreebankWordTokenizer. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-126301](https://github.com/advisories/GHSA-gpwc-27cw-rh9r) | Samogłoski LegalitySyllableTokenizer. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-126295](https://github.com/advisories/GHSA-fg9w-wfp5-j933) | Ścieżki natywnego modelu BllipParser. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-126298](https://github.com/advisories/GHSA-r53h-rw34-8h97) | Szerokie węzły Tree.chomsky_normal_form. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-126299](https://github.com/advisories/GHSA-89p3-fcch-88ph) | Parsowanie szerokości leksykonu CCG. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-126297](https://github.com/advisories/GHSA-v8f3-6phw-6mh9) | Skanowanie kolumn CoNLL SRL. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-126302](https://github.com/advisories/GHSA-xmfg-f9cm-w86q) | Ścieżka zapytań SQLite chat80. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-126296](https://github.com/advisories/GHSA-59f9-gqg8-mqpj) | Ścieżki ładowania/zapisu parametrów MaxEnt. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-128134](https://github.com/advisories/GHSA-7mxv-7h3q-9324) | Wyszukiwanie programu Graphviz DependencyGraph. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129231](https://github.com/advisories/GHSA-q4c8-9gwf-255x) | Długie wiersze SeekableUnicodeStreamReader. **Niepewna pośrednia osiągalność czytnika danych.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129222](https://github.com/advisories/GHSA-rh8m-wqhc-qmrf) | Rekurencja tree/triples DependencyGraph. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-128140](https://github.com/advisories/GHSA-pcm8-fqjx-rvx8) | Parsowanie indeksu pakietów downloadera. **Warunkowa ekspozycja instalacji/pobierania.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129227](https://github.com/advisories/GHSA-63wh-5r5m-wxr7) | Rekurencja Tree.fromlist. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129230](https://github.com/advisories/GHSA-53pg-5qp8-mhvr) | Przejścia hiperonimów WordNet. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129221](https://github.com/advisories/GHSA-9ffx-rrgx-mhgx) | Kodowanie etykiet ARFF Weka. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129232](https://github.com/advisories/GHSA-cj8f-5fp3-6m88) | Zagnieżdżone konteksty XMLCorpusView. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-128139](https://github.com/advisories/GHSA-j8g8-j4j7-8j54) | Rozwijanie encji XMLCorpusView. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129224](https://github.com/advisories/GHSA-3h95-x772-4765) | Rekurencja nawiasów CCG. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129234](https://github.com/advisories/GHSA-cc5r-64rf-75hg) | Ścieżki programów Prover9/Mace. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129223](https://github.com/advisories/GHSA-8846-p9w9-5frf) | Przechodzenie drzewa WordNet Synset. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129226](https://github.com/advisories/GHSA-w3pv-xfw4-ghr7) | Rekurencja typów logiki semantycznej. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129225](https://github.com/advisories/GHSA-xfcv-m889-fmqg) | Rekurencja DependencyGraph. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129229](https://github.com/advisories/GHSA-32p6-cwhc-8r78) | Regex wywołującego TokenSearcher. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129228](https://github.com/advisories/GHSA-f2h2-f4fc-p978) | Rekurencja drzewa ustawień Toolbox. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-129233](https://github.com/advisories/GHSA-w674-vqhw-g3pg) | Kontrole ścieżek metadanych widoku korpusu. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-128136](https://github.com/advisories/GHSA-c59x-vh6j-3w8v) | Rozwiązywanie nazw globalnych NumPy w AllowlistUnpickler. **Zależne od ścieżki; niebezpieczny loader nieosiągnięty w sprawdzonej gałęzi Punkt.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-128137](https://github.com/advisories/GHSA-g58v-j9g9-5gfg) | Ścieżki absolutne CorpusReader. **Nieosiągnięte w sprawdzonym workflow.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| nltk / [CVE-2026-128135](https://github.com/advisories/GHSA-wr3g-j6qj-xpgh) | Granica rozpakowywania ZIP downloadera. **Warunkowa ekspozycja instalacji/pobierania.** | 3.10.4. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| opentelemetry-api / [CVE-2026-114603](https://github.com/advisories/GHSA-xcq7-p3pf-p88h) | TraceState.from_header. **Nieosiągnięte w sprawdzonej przychodzącej ścieżce HTTP.** | 1.45.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| opentelemetry-api / [CVE-2026-126360](https://github.com/advisories/GHSA-mf5v-w3w3-f6cg) | TraceContextTextMapPropagator.extract. **Nieosiągnięte w sprawdzonej przychodzącej ścieżce HTTP.** | 1.45.2. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4327](https://github.com/advisories/GHSA-4558-3h8r-v8xp) | Granice unpackera surowego P;2L/P;4L. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4328](https://github.com/advisories/GHSA-4rr5-89j8-mwwm) | Use-after-free w ścieżce błędu TIFF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4326](https://github.com/advisories/GHSA-27h8-gf7j-v5hc) | Pamięć filtra rangowego pustego obrazu. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4339](https://github.com/advisories/GHSA-v9pv-5gc8-w2m6) | Zmiany trybu przechowywania wielu klatek. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4340](https://github.com/advisories/GHSA-4rm8-3hmm-39fg) | Arytmetyka szerokości tekstu PILfont ze znakiem. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4343](https://github.com/advisories/GHSA-9v9v-9qvf-h2hj) | Wymiary natywne WMF/EMF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4334](https://github.com/advisories/GHSA-pchr-8j38-3x4p) | Granice kodera palety TIFF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4337](https://github.com/advisories/GHSA-p8hx-v2p6-rp84) | Kontrole rozmiaru klatki MPO/DCX. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4341](https://github.com/advisories/GHSA-3j72-p6qg-6xp7) | Ujemne rozmiary archiwum TarIO. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4330](https://github.com/advisories/GHSA-5x8w-8jj5-q52h) | Granice wyjścia kafla JPEG FlashPix. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4338](https://github.com/advisories/GHSA-g842-9rc4-69pw) | Kontrole rozmiaru klatki SPIDER. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4335](https://github.com/advisories/GHSA-xgh8-jp6q-p5x8) | Regex nagłówka XBM. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4336](https://github.com/advisories/GHSA-654x-cwwv-5j9c) | Wyrównanie wierszy obrazu Arrow. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4331](https://github.com/advisories/GHSA-7mwm-ghpf-9vrm) | Sprzątanie alokacji skalowania afinicznego. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4332](https://github.com/advisories/GHSA-8g5g-8vmr-9782) | Szerokość dekodowania draft JPEG. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4329](https://github.com/advisories/GHSA-58r4-6rv3-gfh8) | Wejście ImageMorph o zerowej szerokości. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4333](https://github.com/advisories/GHSA-cp9v-662q-vvx9) | Walidacja pierwszego pasma Image.merge. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4342](https://github.com/advisories/GHSA-g4qv-2jxx-769h) | Kopiowanie zagnieżdżonych nagłówków EXIF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [PYSEC-2026-4363](https://github.com/advisories/GHSA-xvh5-g6gv-559v) | Typy argumentów tagu kodera TIFF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112895](https://github.com/advisories/GHSA-p4wg-p73j-c528) | Rekurencja drzewa stron przy dopisywaniu PDF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112400](https://github.com/advisories/GHSA-65qm-jvmh-6pqg) | Ponowne użycie odrzuconego rozmiaru klatki GIF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112897](https://github.com/advisories/GHSA-q45j-58j2-45rg) | Ujawnienie pamięci uciętego paska TIFF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112395](https://github.com/advisories/GHSA-462x-pgg6-55fp) | Dekodowanie wierszy kafelkowego TIFF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112404](https://github.com/advisories/GHSA-c6hw-5grf-ff96) | Granice wyjścia kafli/RGBA TIFF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112899](https://github.com/advisories/GHSA-vx6w-vv9f-6gvg) | Rozmiar renderowania EPS Ghostscript. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112900](https://github.com/advisories/GHSA-w889-685w-c8fh) | Opcje nazwy pliku EPS Ghostscript. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112893](https://github.com/advisories/GHSA-j4m9-6w36-pw47) | Sprzątanie obrysu FreeType. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112891](https://github.com/advisories/GHSA-fc9g-5qg7-mf45) | Łączenie komentarzy przy zapisie GIF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112390](https://github.com/advisories/GHSA-22hg-r758-rrw9) | Cykle liczby klatek MIC. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112401](https://github.com/advisories/GHSA-74r2-7ff9-mjj2) | Łączenie komentarzy przy odczycie GIF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112391](https://github.com/advisories/GHSA-254f-3936-288h) | Rekurencja obiektów przy dopisywaniu PDF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112894](https://github.com/advisories/GHSA-jg86-v3jv-hrpm) | Złożoność ID obiektów save_all PDF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112406](https://github.com/advisories/GHSA-f2g6-542v-9j58) | Cykle rodziców stron PDF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112399](https://github.com/advisories/GHSA-5xm2-6676-qcp9) | Alokacja zwalniania APNG. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112892](https://github.com/advisories/GHSA-gg2r-wvfm-q9rx) | Rozwijanie RLE MSP. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-112393](https://github.com/advisories/GHSA-332p-7hrc-92wf) | Bufor kodera TIFF w pamięci. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-96638](https://github.com/advisories/GHSA-24rc-8hj2-v98c) | Rozwijanie RLE BMP. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-96640](https://github.com/advisories/GHSA-mrfp-p49p-3hf2) | Złożoność drzewa stron przy dopisywaniu PDF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-96778](https://github.com/advisories/GHSA-g7cr-3p24-7wf7) | Granice wyjścia komentarza JPEG. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [GHSA-78g4-xqwv-q3g8](https://github.com/advisories/GHSA-78g4-xqwv-q3g8) | Zapis na stercie w dołączonym OpenJPEG. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-128067](https://github.com/advisories/GHSA-xcvg-w56q-r89m) | Niezgodność wymiarów i tagów kodera TIFF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pillow / [CVE-2026-128066](https://github.com/advisories/GHSA-wqgw-9xfh-qf2g) | Pamięć nakładających się tagów TIFF/EXIF. **Nieosiągnięte w sprawdzonym workflow.** | 13.0.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| pytorch-lightning / [PYSEC-2026-3967](https://github.com/advisories/GHSA-qqmf-gpg7-g8gw) | Wykonanie checkpoint _load_state / _instantiator. **Warunkowa produkcyjna ścieżka ładowania modelu POTWIERDZONA.** | 2.6.6. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| setuptools / [GHSA-xmj3-9gf7-h52w](https://github.com/advisories/GHSA-xmj3-9gf7-h52w) | Ścieżki namespace_packages.txt starszego mechanizmu wheel. **Nieosiągnięte w sprawdzonym mechanizmie instalacji.** | 84.2.1. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| torch / [PYSEC-2025-206](https://www.cve.org/CVERecord?id=CVE-2025-55554) | Konwersja całkowita nan_to_num. **Niewystawione bezpośrednio; pośrednie użycie tensorów niepewne.** | 2.8.0+cu128. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| torch / [PYSEC-2025-204](https://www.cve.org/CVERecord?id=CVE-2025-55552) | Interakcja rot90 / randn_like. **Niewystawione bezpośrednio; pośrednie użycie tensorów niepewne.** | 2.8.0+cu128. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| torch / [PYSEC-2026-139](https://www.cve.org/CVERecord?id=CVE-2026-4538) | Ładowanie archiwum PT2. **Nieosiągnięte; niejednoznaczność wersji dotkniętych problemem.** | 2.8.0+cu128. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| torch / [PYSEC-2025-203](https://www.cve.org/CVERecord?id=CVE-2025-55551) | Cięcie linalg.lu. **Niewystawione bezpośrednio; pośrednie użycie tensorów niepewne.** | 2.8.0+cu128. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| torch / [PYSEC-2025-193](https://github.com/advisories/GHSA-vgrw-7cvw-pwgx) | unpack_sequence. **Niewystawione bezpośrednio; pośrednie użycie tensorów niepewne.** | 2.8.0+cu128. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| torch / [PYSEC-2025-194](https://github.com/advisories/GHSA-rrmf-rvhw-rf47) | jit.script. **Niewystawione bezpośrednio; pośrednie użycie tensorów niepewne.** | 2.8.0+cu128. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| torch / [PYSEC-2025-195](https://github.com/advisories/GHSA-qfhq-4f3w-5fph) | lstm_cell. **Niewystawione bezpośrednio; pośrednie użycie tensorów niepewne.** | 2.8.0+cu128. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| torch / [PYSEC-2026-2286](https://github.com/advisories/GHSA-63cw-57p8-fm3p) | Uszkodzenie pamięci unpicklera weights_only. **Warunkowa ekspozycja checkpointu; dokładny wariant wymaga potwierdzenia.** | 2.8.0+cu128. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| torch / [PYSEC-2026-1856](https://github.com/advisories/GHSA-63cw-57p8-fm3p) | Kontrole opcode/storage unpicklera weights_only. **Warunkowa ekspozycja checkpointu; dokładny wariant wymaga potwierdzenia.** | 2.8.0+cu128. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| transformers / [PYSEC-2025-217](https://www.cve.org/CVERecord?id=CVE-2025-14929) | Konwersja checkpointu X-CLIP. **Nieosiągnięte w sprawdzonym workflow alignment.** | 4.57.6. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| transformers / [PYSEC-2026-2288](https://github.com/advisories/GHSA-69w3-r845-3855) | Odtwarzanie checkpointu RNG Trainer. **Nieosiągnięte w sprawdzonym workflow alignment.** | 4.57.6. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| transformers / [PYSEC-2026-2289](https://github.com/advisories/GHSA-29pf-2h5f-8g72) | Implementacja attention AutoModelForCausalLM. **Nieosiągnięte w sprawdzonym workflow alignment.** | 4.57.6. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| transformers / [PYSEC-2026-2290](https://github.com/advisories/GHSA-fgcw-684q-jj6r) | trust_remote_code LightGlue. **Nieosiągnięte w sprawdzonym workflow alignment.** | 4.57.6. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| transformers / [PYSEC-2026-3929](https://github.com/advisories/GHSA-xrqw-3rrv-vx5w) | Ścieżki chat_template save_pretrained tokenizera/procesora. **Nieosiągnięte w sprawdzonym workflow alignment.** | 4.57.6. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| transformers / [PYSEC-2026-4174](https://github.com/advisories/GHSA-x9r9-c232-4q39) | Pobranie load_custom_generate przed zgodą. **Nieosiągnięte w sprawdzonym workflow alignment.** | 4.57.6. Bez zmiany; zachowano pierwotną ocenę osiągalności/ryzyka; bez deklarowanej naprawy wersją. |
| urllib3 / [PYSEC-2026-4177](https://github.com/advisories/GHSA-vxq7-64xx-v4gw) | Buforowanie wiersza rozmiaru odpowiedzi chunked. **Warunkowa ekspozycja HTTP podczas instalacji/pobierania.** | 2.8.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| urllib3 / [PYSEC-2026-4176](https://github.com/advisories/GHSA-gh4c-6fx4-qh6g) | Pętla strumieniowania skompresowanych fragmentów. **Warunkowa ekspozycja HTTP podczas instalacji/pobierania.** | 2.8.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
| urllib3 / [PYSEC-2026-4175](https://github.com/advisories/GHSA-8988-9cw3-xx77) | Ustawienia TLS proxy HTTPS i docelowego serwera. **Warunkowa ekspozycja HTTP podczas instalacji/pobierania.** | 2.8.0. Osiągnięto raportowany próg wersji poprawionej; brak wpisu pakietu w odświeżonym OSV; kwalifikacja sprzętowa była wtedy oczekująca. |
