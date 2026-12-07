# Ollama: instalacja, uruchomienie i lokalne modele tekstowe

Ollama to osobny program do uruchamiania modeli językowych. EwP od wersji 0.29 może go używać
do opcjonalnej korekty i tłumaczenia transkrypcji. Rozpoznawanie mowy nadal wykonuje silnik
ASR wybrany w EwP. Z Ollama można też korzystać niezależnie, jako czatu albo przez terminal.
Instalator EwP nie instaluje Ollama i nie pobiera jego modeli językowych.

## Pierwsza instalacja w Windows

Polecenia wykonuj w **PowerShell na komputerze z Windows, na którym będzie działać Ollama**.
[Oficjalna strona pobierania](https://ollama.com/download/windows) udostępnia instalację terminalową:

```powershell
irm https://ollama.com/install.ps1 | iex
```

Możesz też pobrać [klasyczny instalator Windows](https://ollama.com/download/windows).
Wybierz stabilną wersję; integrację opracowano na podstawie natywnego API 0.40.21.
Lokalny model nie wymaga konta Ollama ani klucza OpenRouter.

### Wyłącz chmurę przed podaniem tekstu

Wybierz jedną z metod:

- **Ustawienia Ollama:** kliknij prawym przyciskiem ikonę w zasobniku Windows, otwórz
  **Settings → Cloud** i wyłącz funkcje chmurowe.
- **PowerShell:** ustaw zmienną użytkownika oraz zmienną bieżącego terminala:

```powershell
[Environment]::SetEnvironmentVariable("OLLAMA_NO_CLOUD", "1", "User")
$env:OLLAMA_NO_CLOUD = "1"
```

Zmienne możesz ustawić przed uruchomieniem instalatora terminalowego. Jeśli Ollama już
pracuje, po zmianie ustawienia zamknij je przez ikonę w zasobniku i uruchom ponownie z menu Start.
Dostawca dokumentuje też `disable_ollama_cloud: true` w konfiguracji serwera.
Zobacz [konfigurację lokalną](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features).
Ustawienie wyłącza obsługiwane funkcje chmurowe; nie blokuje wszystkich aktualizacji,
pobrań ani nieznanych połączeń zewnętrznych.

Otwórz nowe okno PowerShell i sprawdź instalację:

```powershell
ollama --version
Invoke-RestMethod -Uri http://127.0.0.1:11434/api/version
```

Jeśli API nie odpowiada, uruchom Ollama. Polecenie `ollama serve` uruchamia serwer w bieżącym
terminalu. Błąd zajętego adresu zwykle oznacza, że inna instancja już działa.
Zobacz [instrukcję Windows](https://docs.ollama.com/windows).

W Windows przycisk **Uruchom Ollama** uruchamia zainstalowany serwer CLI w tle pod domyślnym
adresem lokalnym i odświeża modele po uzyskaniu odpowiedzi. Sprawdza standardowy katalog instalacji
użytkownika lub Program Files. Przy niestandardowej lokalizacji uruchom Ollama ręcznie.
Ta jawna operacja nie wymaga administratora, wyłącza funkcje chmurowe dla nowego procesu i wiąże
serwer z adresem loopback. Nie instaluje Ollama, nie pobiera ani nie wczytuje modelu, nie zmienia
też działającego serwera. W natywnym oknie Windows serwer uruchomiony przez EwP zamyka się razem
z EwP. Serwer działający wcześniej niezależnie pozostaje uruchomiony. Serwer CLI nie ma ikony
w zasobniku; ta należy do aplikacji desktopowej Ollama. W trybie przeglądarkowym zamknięcie karty
nie zatrzymuje serwera. W razie potrzeby zakończ serwer CLI przez jego proces `ollama.exe`
w Menedżerze zadań. Uruchomienie serwera odczytuje tylko metadane modeli; żądanie użycia modelu
jest wysyłane dopiero przy generowaniu tekstu. Sam wzrost RAM lub VRAM nie potwierdza wczytania modelu.

## Pobranie modelu i użycie bez EwP

Do pierwszego testu działania proponuję lokalny model `qwen3:8b`. Jest to przykład, nie
gwarancja wiernej korekty ani jakości tłumaczenia. Aktualny rozmiar i licencję sprawdź w
[bibliotece modeli](https://ollama.com/library/qwen3:8b). Pobieranie wymaga internetu i dodatkowego
miejsca na dysku; pamięć modelu i kontekstu jest niezależna od wymagań silnika ASR.

```powershell
ollama pull qwen3:8b
ollama list
ollama run qwen3:8b "Odpowiedz jednym krótkim zdaniem o testowaniu lokalnego programu."
```

Poczekaj na zakończenie pobierania. Do tej integracji nie wybieraj tagu `:cloud` ani aliasu
modelu zdalnego. `ollama run qwen3:8b` bez pytania uruchamia czat interaktywny; `/bye`
kończy rozmowę. Ollama może pobrać brakujący model po jego wybraniu we własnym CLI.
Po jednorazowym pytaniu terminal wraca od razu do PowerShell — wtedy nie wpisuj `/bye`.
EwP nigdy nie uruchamia pobierania i nie zmienia samoczynnie wybranego modelu.

Przydatne polecenia do samodzielnej pracy:

```powershell
ollama ps
ollama stop qwen3:8b
```

`ps` pokazuje modele w pamięci, a `stop` zwalnia pamięć modelu bez kasowania pobranych plików.
`ollama rm qwen3:8b` usuwa pobrany model z dysku — używaj go tylko świadomie.
Zobacz [instrukcję CLI Ollama](https://docs.ollama.com/cli).

Aby przechowywać modele na innym dysku, przed pobieraniem ustaw zmienną użytkownika
`OLLAMA_MODELS` na katalog z prawem zapisu i uruchom Ollama ponownie. Ten katalog jest
niezależny od modeli ASR EwP; deinstalator EwP go nie usuwa.

## Połączenie z EwP

1. Otwórz opcjonalną korektę lub tłumaczenie i rozwiń **Ustawienia dostawcy**.
2. Wybierz **Ollama (lokalny)**. Dla serwera na tym komputerze pozostaw domyślny adres
   `http://127.0.0.1:11434`. Klucz API nie jest potrzebny.
3. Po wybraniu dostawcy lista lokalna odświeża się automatycznie. Jeśli nie ma wybranego modelu,
   zaznaczany jest pierwszy w kolejności alfabetycznej. **Odśwież listę modeli** ponawia odczyt,
   zachowując poprawny wybór. Wybierz właściwy tag i kliknij **Sprawdź połączenie**.
   Te działania odczytują metadane. Nie wysyłają transkrypcji, nie generują tekstu i nie pobierają modelu.
   Dla serwera na tym komputerze otwarcie **Ustawień dostawcy** po ponownym uruchomieniu EwP
   także odświeża listę, zachowując poprawny zapisany wybór modelu.
4. Wybierz nagranie źródłowe, przeczytaj i zaznacz potwierdzenie przekazania danych do API,
   a następnie wygeneruj propozycję. EwP wysyła tekst transkrypcji i wybrane dane słownika/kontekstu,
   bez nagrania audio na tym etapie.
5. Sprawdź wynik w [weryfikacji źródła](source-review.md) albo
   [weryfikacji tłumaczenia](translation-review.md). Poprawna odpowiedź API nie oznacza ręcznej weryfikacji.

Model musi obsługiwać generowanie tekstu. Domyślny tryb odpowiedzi to schemat JSON. Model,
który nie przestrzega wymaganego formatu, może nie przejść walidacji; nie ma automatycznego
przełączenia na chmurę. Zapis pracy zachowuje dostawcę, adres i model, ale resetuje potwierdzenia
przekazania danych. Zmiana modelu podczas operacji ją zatrzymuje. Zmiana deklarowanej sumy
kontrolnej modelu zmienia również tożsamość wznawianej operacji; nie łącz starego zapisu
wznawiania z nowymi wagami.

Dłuższe zapytania korekty są dzielone na mniejsze części, z kontekstem przypisanym do mówców.
Jeśli serwer odrzuci zbyt duże zapytanie albo utnie odpowiedź, EwP próbuje mniejszych części
w ramach limitów czasu i liczby prób. Tekst źródłowy nigdy nie jest po cichu pomijany. Błąd
nie kończy się pozornym sukcesem z pustą korektą. Krótsze części mogą zwiększyć liczbę wywołań
lokalnego modelu; ustawienia kontekstu i wymagania VRAM nie są automatycznie podnoszone.

Liczby zapisane cyframi muszą zachować dokładny zapis, w tym separatory dziesiętne.
Ta ochrona obowiązuje w korekcie przez Ollama, LM Studio i chmurę. Odpowiedź zmieniająca liczbę
jest odrzucana. Ollama może ponowić mniejszy fragment w ramach obecnego limitu czasu i prób.
Jeśli nadal zmienia liczbę, użyj innego modelu lub popraw tekst ręcznie. EwP nie zastępuje po cichu
odpowiedzi modelu niezmienionym źródłem i nie akceptuje zmienionej wartości. Odrzucone odpowiedzi
z błędnymi liczbami nie są zapisywane do ponownego użycia w korekcie przez Ollama.

## CLI zainstalowanego EwP

W katalogu instalacji EwP podmień nazwę pliku na własny wynik canonical JSON:

```powershell
.\transcriber.ps1 revise correct .\episode_results.json --provider ollama --model qwen3:8b --consent once --output-dir .\correction-candidates --resume-dir .\correction-state
.\transcriber.ps1 translate automate .\episode_results.json --target-language en --provider ollama --model qwen3:8b --consent once --output-dir .\translation-candidates --resume-dir .\translation-state
```

Język docelowy musi różnić się od źródłowego. `--endpoint` służy do zmiany domyślnego adresu.
Polecenia tworzą niezatwierdzone propozycje, które nadal wymagają ręcznej weryfikacji.
W Ubuntu użyj `./transcriber` z tymi samymi argumentami; w kopii repozytorium można użyć
`uv run --locked transcriber`. Zobacz [instrukcję CLI](cli.md).

## Pamięć, pierwsze uruchomienie i błędy

- Pierwsze żądanie może wymagać czasu na wczytanie modelu. Najpierw zadaj krótkie pytanie poza EwP.
- Ollama może pozostawić model w pamięci po odpowiedzi. Lokalny ASR korzysta z tej samej pamięci;
  w razie potrzeby zwolnij nieużywany model przez `ollama stop` przed ASR. EwP nie zamyka Twojego serwera.
- Jeśli lista modeli jest pusta, dokończ `ollama pull`, sprawdź `ollama list` i odśwież listę w EwP.
- Jeśli połączenie działa, ale generowanie kończy się błędem, sprawdź możliwości modelu,
  wolną pamięć i kod diagnostyczny. Niepełna lub błędna odpowiedź nie staje się ukończoną propozycją.
- EwP nie pozwala na ciche obcinanie tekstu wejściowego i nie żąda użycia narzędzi ani wyszukiwania
  w internecie. Zbyt duże wejście może więc dać błąd zamiast odpowiedzi pomijającej część źródła.
- Aktualizuj Ollama niezależnie i ponawiaj sprawdzenie zgodności. Jego aktualizator, pobieranie
  modeli, dzienniki i inni klienci pozostają pod Twoją kontrolą.

## Ubuntu i WSL

Zainstaluj i uruchom Ollama według oficjalnej [instrukcji Linux](https://docs.ollama.com/linux).
Polecenia `ollama pull`, `list`, `run`, `ps` i `stop` są takie same. Ustaw `OLLAMA_NO_CLOUD=1`
w środowisku usługi serwera, a nie tylko terminala z klientem EwP, i uruchom usługę ponownie.
[FAQ](https://docs.ollama.com/faq) opisuje zmienne środowiskowe usług.

Najprostszy układ WSL to EwP i Ollama działające w tym samym środowisku WSL. Dostęp do
localhost między Windows a WSL zależy od konfiguracji sieci. Nie wystawiaj Ollama publicznie,
aby obejść problem z połączeniem. Serwer poza tym komputerem wymaga świadomej zgody i zaufanego
połączenia; serwera bez uwierzytelniania nie należy udostępniać w sieci lokalnej ani internecie.

## Granica prywatności

API loopback to osobny proces, a nie przetwarzanie offline wewnątrz EwP. Ollama może przekazywać
żądania z lokalnego serwera do modeli chmurowych. Adapter sprawdza deklarowane metadane modelu
przed każdym wysłaniem tekstu i odrzuca znane modele zdalne. Ustawienie trybu lokalnego stanowi
osobną kontrolę po stronie serwera. Nie daje to gwarancji dotyczącej nieznanego kodu zewnętrznego,
nieprawdziwych metadanych, dzienników, aktualizacji ani całego ruchu sieciowego. Przed udostępnieniem
dzienników sprawdź, czy nie zawierają prywatnego tekstu. Zobacz [konfigurację lokalną Ollama](https://docs.ollama.com/faq)
i [opis natywnego API](https://docs.ollama.com/api/chat).

## Wynik korekty bez zmian

Domyślny prompt dopuszcza tylko minimalne, pewne poprawki błędów rozpoznawania lub pisowni. Nie poprawia stylu ani gramatyki wypowiedzi. Przy niepewności model ma zachować źródło, dlatego propozycja może mieć zero zmian i ostrzeżeń. To nie jest ocena poprawności tekstu; nadal sprawdź wynik ręcznie.

## Zapisane odpowiedzi i nowa próba korekty

EwP może wznowić korektę z zatwierdzonych technicznie, zapisanych odpowiedzi bez kolejnego wywołania modelu. Wynik pokazuje liczbę nowych odpowiedzi API i informuje o użyciu wyłącznie zapisanych danych. Aby zapytać Ollama ponownie, przed generowaniem zaznacz **Rozpocznij nową próbę korekty bez zapisanych odpowiedzi modelu**. Poprzednie wyniki pozostają zachowane; ponowienie po przerwaniu wznawia wybraną próbę, o ile nie zażądasz kolejnej nowej. Opcja resetuje się po użyciu i nie jest zapisywana w profilu. Więcej odpowiedzi API nie gwarantuje większej liczby zmian ani lepszej jakości.

Zużycie pamięci całej karty może obejmować inne aplikacje lub model pozostający w Ollama. Przed porównywaniem pamięci samego ASR sprawdź `ollama ps` i zwolnij nieużywany model przez `ollama stop <model>`; zatrzymanie modelu nie usuwa go z dysku.
