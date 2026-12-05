# Ollama: instalacja, uruchomienie i lokalne modele tekstowe

Ollama to osobny program do uruchamiania modeli językowych. EwP od wersji 0.29 może go używać
do opcjonalnej korekty i tłumaczenia transkrypcji. Rozpoznawanie mowy nadal wykonuje silnik
ASR wybrany w EwP. Z Ollama można też korzystać niezależnie, jako czatu albo przez terminal.
Instalator EwP nie instaluje Ollama i nie pobiera jego modeli językowych.

## Pierwsza instalacja w Windows

1. Pobierz instalator ze strony [Ollama dla Windows](https://ollama.com/download/windows).
   Wybierz stabilną wersję. Integrację opracowano na podstawie natywnego API wersji 0.40.21.
2. Przed podaniem jakiegokolwiek tekstu wyłącz funkcje chmurowe Ollama. W PowerShell na komputerze z Windows, na którym działa Ollama (nie w Bash ani na osobnej VM), ustaw
   zmienną środowiskową użytkownika oraz zmienną bieżącego terminala:

```powershell
[Environment]::SetEnvironmentVariable("OLLAMA_NO_CLOUD", "1", "User")
$env:OLLAMA_NO_CLOUD = "1"
```

3. Uruchom pobrany instalator. Otwórz Ollama z menu Start. Jeśli program działał już podczas
   zmiany zmiennej, zamknij go przez ikonę w zasobniku systemowym i uruchom ponownie. Lokalny
   model nie wymaga konta Ollama ani klucza OpenRouter.
4. Otwórz nowe okno PowerShell i sprawdź instalację:

```powershell
ollama --version
Invoke-RestMethod -Uri http://127.0.0.1:11434/api/version
```

Jeśli API nie odpowiada, uruchom Ollama. Przy samodzielnym CLI polecenie `ollama serve`
uruchamia serwer w bieżącym terminalu. Błąd zajętego adresu zwykle oznacza, że serwer już działa;
nie uruchamiaj drugiego na innym porcie tylko po to, aby ominąć ten komunikat.
Zobacz oficjalną [instrukcję Windows](https://docs.ollama.com/windows) i
[FAQ konfiguracji lokalnej](https://docs.ollama.com/faq).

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
