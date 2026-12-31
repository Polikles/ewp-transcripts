"use strict";
const guiDiagnosticPattern = /^([A-Z][A-Z0-9]*_[A-Z0-9_]+):\s*([\s\S]*)$/;
// Additional audited UI copy. Keys remain English; codes and user content are preserved.
for (const [en, pl] of [
  ["Keep extracted video audio for review in the project audio folder", "Zachowaj dźwięk z wideo do odsłuchu w folderze audio projektu"],
  ["Stop after this block", "Zatrzymaj po tym bloku"],
  ["The transcript was saved. Video audio could not be retained. Keep the original for playback.", "Transkrypcja zapisana. Nie udało się zachować dźwięku z wideo. Zachowaj oryginał do odsłuchu."],
  ["Earlier draft saved. Newer edits are still open.", "Zapisano wcześniejszy szkic. Nowsze zmiany nadal są otwarte."],
  ["Are these tracks from one episode?", "Czy te ścieżki należą do jednego odcinka?"],
  ["Combine only synchronized tracks that start together. Other files stay separate.", "Połącz tylko zsynchronizowane ścieżki o wspólnym początku. Pozostałe pliki pozostaną osobnymi nagraniami."],
  ["Select 2 to 6 tracks. Unchecked files stay separate.", "Zaznacz od 2 do 6 ścieżek. Każdy niezaznaczony plik pozostanie osobnym nagraniem."],
  ["Keep separate", "Pozostaw oddzielnie"],
  ["Combine into one episode", "Połącz w jeden odcinek"],
  ["OpenRouter downstream provider", "Dostawca modelu przez OpenRouter"],
  ["Load providers for this model", "Wczytaj dostawców tego modelu"],
  ["Choose a downstream provider", "Wybierz dostawcę modelu"],
  ["Select a provider explicitly. No text was sent. There is no provider fallback.", "Wybierz dostawcę samodzielnie. Nie wysłano tekstu. Nie ma zastępczego dostawcy."],
  ["Select an OpenRouter downstream provider for this exact model first.", "Najpierw wybierz dostawcę OpenRouter dla tego konkretnego modelu."],
  ["OpenRouter model", "Model OpenRouter"],
  ["Choose a model", "Wybierz model"],
  ["Load OpenRouter models", "Pobierz modele OpenRouter"],
  ["Loading OpenRouter models…", "Pobieranie modeli OpenRouter…"],
  ["Choose an OpenRouter model from the list.", "Wybierz model OpenRouter z listy."],
  ["Choose an OpenRouter model first.", "Najpierw wybierz model OpenRouter."],
  ["No OpenRouter text models with structured output are available.", "Brak modeli tekstowych OpenRouter obsługujących ustrukturyzowany wynik."],
  ["The previous model is outside the current catalog. Choose an available model from the list.", "Poprzedniego modelu nie ma w bieżącym katalogu. Wybierz dostępny model z listy."],
  ["The OpenRouter model list is unavailable. Try again.", "Lista modeli OpenRouter jest niedostępna. Spróbuj ponownie."],
  ["Hosting provider for this model", "Dostawca uruchamiający ten model"],
  ["Loading hosting providers…", "Pobieranie dostawców modelu…"],
  ["Choose who will run this model. EwP sends text only after you confirm generation.", "Wybierz, kto uruchomi model. EwP wyśle tekst po potwierdzeniu generowania."],
  ["No hosting providers are available for this model and output mode. Choose another model.", "Brak dostawców dla tego modelu i trybu wyniku. Wybierz inny model."],
  ["Provider list unavailable. Check the model ID or choose another model.", "Lista dostawców jest niedostępna. Sprawdź identyfikator modelu lub wybierz inny model."],
  ["Leave the budget blank to use the model default.", "Pozostaw budżet pusty, aby użyć ustawienia domyślnego modelu."],
  ["OpenRouter metadata checked", "Metadane OpenRouter sprawdzone"],
  ["The selected model is unavailable under the OpenRouter settings for this key.", "Ustawienia OpenRouter dla tego klucza nie udostępniają wybranego modelu."],
  ["OpenRouter hosting providers could not be checked. Try loading the provider list again.", "Sprawdzenie dostawców OpenRouter nie powiodło się. Spróbuj ponownie pobrać ich listę."],
  ["The selected OpenRouter provider cannot serve this model with the translation settings. Choose another provider or model.", "Wybrany dostawca OpenRouter nie obsługuje tego modelu z bieżącymi ustawieniami tłumaczenia. Wybierz innego dostawcę lub model."],
  ["OpenRouter returned HTTP 404. Check the model, provider and OpenRouter settings for this key.", "OpenRouter zwrócił HTTP 404. Sprawdź model, dostawcę i ustawienia OpenRouter dla tego klucza."],
  ["OpenRouter found no route under the active privacy policy (HTTP 404). Choose another model or hosting provider.", "OpenRouter nie znalazł dostawcy spełniającego bieżącą politykę prywatności (HTTP 404). Wybierz inny model lub dostawcę."],
  ["OpenRouter found no route for the requested translation settings (HTTP 404). Choose another model or hosting provider.", "OpenRouter nie znalazł dostawcy obsługującego bieżące ustawienia tłumaczenia (HTTP 404). Wybierz inny model lub dostawcę."],
  ["OpenRouter found no route for the selected model and provider (HTTP 404). Reload the provider list or choose another model.", "OpenRouter nie znalazł połączenia dla wybranego modelu i dostawcy (HTTP 404). Pobierz listę ponownie lub wybierz inny model."],
  ["Cloud ASR routing can change providers. Requests require data_collection=deny, based on provider declarations; zero retention is not guaranteed.", "Routing chmurowego ASR może zmieniać dostawcę. Żądania wymagają data_collection=deny na podstawie deklaracji dostawców; zerowa retencja nie jest gwarantowana."],
  ["OpenRouter requests require data_collection=deny. This relies on provider declarations. Cloud ASR routing can change providers; no fixed ASR provider or zero-retention guarantee is promised.", "Żądania OpenRouter wymagają data_collection=deny. Opiera się to na deklaracjach dostawców. Routing chmurowego ASR może zmieniać dostawcę; nie gwarantujemy stałego dostawcy ASR ani zerowej retencji."],
  ["Block external connections from the main EwP window (experimental)", "Blokuj połączenia zewnętrzne głównego okna EwP (experimental)"],
  ["This setting applies to EwP windows on this computer. Helper processes are outside its scope. Changing it requires administrator permission from the same Windows account.", "Ustawienie dotyczy okien EwP na tym komputerze. Procesy pomocnicze pozostają poza jego zakresem. Zmiana wymaga uprawnień administratora z tego samego konta Windows."],
  ["Try disabling the filter", "Spróbuj wyłączyć filtr"],
  ["Refresh filter status", "Sprawdź stan filtra"],
  ["Save your work and restart EwP. Verification requires administrator permission.", "Zapisz pracę i uruchom EwP ponownie. Weryfikacja wymaga uprawnień administratora."],
  ["Verify policy with administrator permission", "Sprawdź politykę z uprawnieniami administratora"],
  ["Filter is enabled in settings. Verification requires administrator permission.", "Filtr jest włączony w ustawieniach. Weryfikacja wymaga uprawnień administratora."],
  ["Checking filter configuration…", "Sprawdzanie konfiguracji filtra…"],
  ["Changing filter configuration…", "Zmienianie konfiguracji filtra…"],
  ["The change was cancelled. The previous filter setting was kept.", "Anulowano zmianę. Zachowano poprzednie ustawienie filtra."],
  ["Filter configured. Save your work and restart EwP to apply it to a new window.", "Filtr skonfigurowany. Zapisz pracę i uruchom EwP ponownie, aby zastosować go do nowego okna."],
  ["Filter is enabled.", "Filtr jest włączony."],
  ["Filter disabled. If a connection problem persists, restart EwP.", "Filtr wyłączony. Jeśli problem z połączeniem nadal występuje, uruchom EwP ponownie."],
  ["The filter state could not be confirmed. You can try switching it off; administrator permission is required.", "Nie udało się potwierdzić stanu filtra. Możesz spróbować go wyłączyć; wymagane są uprawnienia administratora."],
  ["The filter operation did not return a confirmed result. Refresh its status before trying again.", "Zmiana filtra nie zwróciła potwierdzonego wyniku. Sprawdź jego stan przed kolejną próbą."],
  ["Privacy and telemetry", "Prywatność i telemetria"],
  ["The previous saved-work file was missing. Current work was saved automatically.", "Brakowało poprzedniego pliku stanu pracy. Bieżąca praca została zapisana automatycznie."],
  ["Previous work could not be restored. Its saved file was preserved; current work was saved as a new workspace.", "Nie udało się odtworzyć poprzedniej pracy. Jej plik zachowano, a bieżącą pracę zapisano jako nowy obszar pracy."],
  ["Known dependency telemetry is disabled by default for EwP. Settings are checked before processing.", "Telemetria znanych zależności jest domyślnie wyłączona dla EwP. Ustawienia są sprawdzane przed przetwarzaniem."],
  ["Check telemetry settings", "Sprawdź ustawienia telemetrii"],
  ["WARNING: changed telemetry settings were disabled. The next processing report will record the warning. Earlier traffic cannot be ruled out.", "OSTRZEŻENIE: zmienione ustawienia telemetrii zostały wyłączone. Ostrzeżenie trafi do raportu następnego przetwarzania. Nie można wykluczyć wcześniejszego ruchu sieciowego."],
  ["Known telemetry settings are disabled. This checks configuration, not network traffic or unknown third-party code.", "Ustawienia znanych mechanizmów telemetrii są wyłączone. Ten test sprawdza konfigurację, a nie ruch sieciowy ani nieznany kod zewnętrzny."],
  ["Recommended for local ASR: a recent NVIDIA RTX with 12 GB VRAM or more, 32 GB RAM and an SSD. Tested reference: RTX 3090 with 24 GB VRAM. Smaller configurations may work, but have not been tested and are not guaranteed; cloud ASR is recommended.", "Zalecane do lokalnego ASR: nowsza karta NVIDIA RTX z co najmniej 12 GB VRAM, 32 GB RAM i dysk SSD. Konfiguracja odniesienia: RTX 3090 z 24 GB VRAM. Mniejsze konfiguracje mogą działać, ale nie były testowane i nie gwarantujemy działania; zalecamy ASR w chmurze."],
  ["GPU architecture and runtime compatibility also matter. Cloud ASR and existing-result review do not require a local NVIDIA GPU. Windows AMD support is experimental.", "Znaczenie ma również zgodność architektury GPU i bibliotek. ASR w chmurze i praca z gotowymi wynikami nie wymagają lokalnej karty NVIDIA. Obsługa AMD w Windows jest eksperymentalna."],
  ["Local GPU · AMD (experimental)", "Lokalna karta AMD (experimental)"],
  ["AMD ROCm (experimental) · CPU alignment/diarization", "AMD ROCm (experimental) · wyrównanie i mówcy na CPU"],
  ["AMD support is experimental and has not been tested on physical hardware. ASR uses ROCm; word alignment and diarization use CPU.", "Obsługa AMD jest eksperymentalna i nie została przetestowana na fizycznej karcie. ASR używa ROCm; wyrównanie słów i rozpoznawanie mówców działają na CPU."],
  ["AMD ROCm ASR (experimental); CPU alignment and diarization.", "ASR AMD ROCm (experimental); wyrównanie i rozpoznawanie mówców na CPU."],
  ["AMD ROCm (experimental) is unavailable. Repair the AMD runtime and check the supported GPU/driver.", "AMD ROCm (experimental) jest niedostępne. Napraw środowisko AMD i sprawdź obsługiwaną kartę oraz sterownik."],
  ["AMD HIP backend verified; PyTorch stages use CPU.", "Sprawdzono środowisko AMD HIP; etapy PyTorch używają CPU."],
  ["AMD HIP runtime/device check failed; no NVIDIA CUDA or CPU ASR fallback was used.", "Test środowiska lub karty AMD HIP nie powiódł się. Nie uruchomiono zastępczo ASR na NVIDIA CUDA ani CPU."],
  ["Speech libraries, TorchCodec/FFmpeg and AMD HIP load successfully (experimental).", "Biblioteki mowy, TorchCodec/FFmpeg i AMD HIP ładują się poprawnie (experimental)."],
  ["Personalization", "Personalizacja"],
  ["Close", "Zamknij"],
  ["Changes are saved immediately on this device and included when you save a user profile.", "Zmiany są zapisywane od razu na tym urządzeniu i uwzględniane przy zapisie profilu użytkownika."],
  ["Default color palette", "Domyślna paleta barw"],
  ["Playback speed", "Szybkość odtwarzania"],
  ["Source review display", "Widok weryfikacji źródła"],
  ["Translation review display", "Widok weryfikacji tłumaczenia"],
  ["A few units at a time", "Kilka jednostek naraz"],
  ["All units", "Wszystkie jednostki"],
  ["The default palette is used for recordings without saved speaker colors. Applied recording colors stay unchanged.", "Domyślna paleta jest używana dla nagrań bez zapisanych kolorów mówców. Kolory zastosowane do nagrania pozostają bez zmian."],
  ["Window title bar", "Górna belka okna"],
  ["Title bar appearance", "Wygląd górnej belki"],
  ["System theme", "Motyw systemu"],
  ["Match application theme", "Dopasuj do motywu programu"],
  ["Custom color", "Własny kolor"],
  ["Title bar color", "Kolor górnej belki"],
  ["Transcription engine", "Silnik transkrypcji"],
  ["ASR provider", "Dostawca ASR"],
  ["Local GPU (default)", "Lokalna karta GPU (domyślnie)"],
  ["OpenRouter cloud ASR", "ASR w chmurze OpenRouter"],
  ["Cloud ASR model", "Model ASR w chmurze"],
  ["Cost guard per queued job (USD)", "Limit szacowanego kosztu zadania w kolejce (USD)"],
  ["Uses the same OpenRouter key as correction and translation. Audio is uploaded only after Start queue with consent. Provider prices are checked before upload; uncertain charges are reserved without automatic retries. The guard is an estimate, not a provider billing cap.", "Używa tego samego klucza OpenRouter co korekta i tłumaczenia. Audio jest wysyłane dopiero po uruchomieniu kolejki i wyrażeniu zgody. Ceny są sprawdzane przed wysłaniem; niepewne opłaty są rezerwowane bez automatycznych ponowień. Limit jest szacunkowy i nie stanowi blokady rozliczeń po stronie dostawcy."],
  ["Whisper models work better with one speaker per track. Mixed-speaker audio works better with Scribe or MAI. Shared audio context helps keep speakers tags consistent. Provider word times are the base for subtitles.", "Modele Whisper wymagają jednego mówcy lub osobnych zsynchronizowanych ścieżek mówców. Zmiksowane audio wielu mówców obsługują Scribe i MAI. Długie nagrania są automatycznie dzielone na żądania o ograniczonym rozmiarze i łączone na wspólnej osi czasu. Wspólny kontekst audio pomaga zachować oznaczenia mówców; niepewne przypisania są oznaczane do ręcznej weryfikacji. Napisy wymagają czasów słów zwróconych przez dostawcę."],
  ["I agree to upload the staged cloud audio to OpenRouter and its model provider, with paid API usage within each job's cost guard. This consent is not saved.", "Zgadzam się na wysłanie audio z zadań chmurowych do OpenRouter i dostawcy modelu oraz płatne użycie API w ramach szacunkowego limitu każdego zadania. Zgoda nie jest zapisywana."],
  ["Confirm sending staged cloud audio to OpenRouter and its model provider, with paid API usage", "Potwierdź wysłanie audio z kolejki do OpenRouter i dostawcy modelu oraz płatne użycie API."],
  ["Cloud ASR failed. Check the shared key, credits, selected model, timed-word support and job cost limit; retry explicitly.", "ASR w chmurze nie powiodło się. Sprawdź wspólny klucz, środki, wybrany model, obsługę czasów słów i limit kosztu zadania; ponów ręcznie."],
  ["Audio streams and recording ID", "Strumienie audio i ID nagrania"],
  ["Settings belong to the selected episode. Use distinct recording IDs for same-name inputs. Source filenames are preserved. Multiple audio streams require an explicit choice.", "Ustawienia dotyczą wybranego odcinka. Dla plików o tej samej nazwie użyj różnych ID nagrania. Nazwy źródeł pozostają bez zmian. Wiele strumieni audio wymaga jawnego wyboru."],
  ["Recording ID (optional)", "ID nagrania (opcjonalne)"],
  ["Read audio streams", "Odczytaj strumienie audio"],
  ["Choose an audio stream", "Wybierz strumień audio"],
  ["Reading audio streams…", "Odczytywanie strumieni audio…"],
  ["Audio streams loaded. Review the processing plan after changing a choice.", "Wczytano strumienie audio. Po zmianie wyboru ponownie zaplanuj przetwarzanie."],
  ["Add media from this directory", "Dodaj media z tego katalogu"],
  ["Finding media by content…", "Rozpoznawanie mediów na podstawie zawartości…"],
  ["Media files found:", "Znalezione pliki multimedialne:"],
  ["Choose directory…", "Wybierz katalog…"],
  ["Choose file…", "Wybierz plik…"],
  ["Native file picker is unavailable. Enter the path directly.", "Natywne okno wyboru pliku jest niedostępne. Wpisz ścieżkę bezpośrednio."],
  ["Invalid desktop file selection request.", "Nieprawidłowe żądanie wyboru pliku w oknie EwP."],
  ["Choose one local file.", "Wybierz jeden plik lokalny."],
  ["Choose one media file to read audio streams", "Wybierz jeden plik multimedialny do odczytania strumieni audio"],
  ["Media directory is unavailable", "Katalog mediów jest niedostępny"],
  ["Choose an audio stream before planning this episode.", "Wybierz strumień audio przed zaplanowaniem tego odcinka."],
  ["Choose distinct recording IDs for same-name episodes before planning again.", "Nadaj różne ID nagraniom o tej samej nazwie, a następnie ponownie zaplanuj przetwarzanie."],
  ["Audio stream selection is invalid", "Wybór strumienia audio jest nieprawidłowy"],
  ["Audio stream selection refers to a different source", "Wybór strumienia audio dotyczy innego źródła"],
  ["Recording ID must be a portable filename without path separators or reserved characters", "ID nagrania musi być nazwą pliku zgodną z systemami, bez separatorów ścieżek i znaków zastrzeżonych."],
  ["One JSON file contains preferences, current workflow settings, saved workspace manifests, custom palettes, project references and optionally dictionaries from the selected library and referenced workspaces. Media, transcripts, API keys, permissions and running jobs are excluded. Other workspace catalogs must be selected before saving. Referenced recordings and outputs must be transferred separately.", "Jeden plik JSON zawiera preferencje, ustawienia workflow, manifesty zapisanej pracy, własne palety, odwołania do projektów i opcjonalnie słowniki. Nie zawiera mediów, transkrypcji, kluczy API, zgód ani uruchomionych zadań. Inne katalogi zapisanej pracy wybierz przed zapisem. Nagrania i wyniki przenieś osobno."],
  ["Projects and locations", "Projekty i lokalizacje"],
  ["Recent projects and named directories are references. Removing an entry never deletes recordings or results. Imported paths are checked on this computer.", "Ostatnie projekty i nazwane katalogi to odwołania. Usunięcie wpisu nie usuwa nagrań ani wyników. Importowane ścieżki są sprawdzane na tym komputerze."],
  ["Project name (optional)", "Nazwa projektu (opcjonalna)"],
  ["Project","Projekt"], ["Project name","Nazwa projektu"], ["Results folder","Katalog wyników"],
  ["Saved projects","Zapisane projekty"], ["New project","Nowy projekt"],
  ["Create project","Utwórz projekt"], ["Choose folder","Wybierz katalog"],
  ["Current work is saved before switching. Opening a project does not start processing.","Przed zmianą projektu program zapisze bieżącą pracę. Otwarcie projektu nie uruchamia przetwarzania."],
  ["Finish the current operation before switching projects.","Przed zmianą projektu zakończ bieżącą operację."],
  ["Save the current work before switching.","Przed zmianą projektu zapisz bieżącą pracę."],
  ["Choose a results folder for this project.","Wybierz katalog wyników projektu."],
  ["Finish or pause the running queue before switching projects.","Przed zmianą projektu zakończ lub wstrzymaj przetwarzanie kolejki."],
  ["Finish or pause correction before switching projects.","Przed zmianą projektu zakończ lub wstrzymaj korektę."],
  ["Remember current project", "Zapamiętaj bieżący projekt"],
  ["Named locations", "Nazwane lokalizacje"],
  ["Location name", "Nazwa lokalizacji"],
  ["Location type", "Rodzaj lokalizacji"],
  ["Input directory", "Katalog wejściowy"],
  ["Directory path", "Ścieżka katalogu"],
  ["Save location", "Zapisz lokalizację"],
  ["Find saved canonical results", "Znajdź zapisane wyniki canonical JSON"],
  ["Scan only the chosen directory, up to 500 entries. Select results to add to review queues; no transcription starts.", "Przeszukaj tylko wskazany katalog, maksymalnie 500 wpisów. Wybierz wyniki do dodania do kolejek weryfikacji; transkrypcja nie zostanie uruchomiona."],
  ["Canonical result directory", "Katalog wyników canonical JSON"],
  ["Find saved results", "Znajdź zapisane wyniki"],
  ["Add selected results to queues", "Dodaj wybrane wyniki do kolejek"],
  ["Open project", "Otwórz projekt"],
  ["Paths unavailable", "Ścieżki niedostępne"],
  ["Use location", "Użyj lokalizacji"],
  ["Project reference saved.", "Zapisano odwołanie do projektu."],
  ["Location saved.", "Zapisano lokalizację."],
  ["Scanning saved results…", "Wyszukiwanie zapisanych wyników…"],
  ["Canonical results found:", "Znalezione wyniki canonical JSON:"],
  ["Scan limit reached; choose a smaller directory.", "Osiągnięto limit wyszukiwania; wybierz mniejszy katalog."],
  ["Selected results added to review queues.", "Dodano wybrane wyniki do kolejek weryfikacji."],
  ["Include dictionaries in profile", "Dołącz słowniki do profilu"],
  ["Named input directory is unavailable", "Nazwany katalog wejściowy jest niedostępny"],
  ["Canonical result directory is unavailable", "Katalog wyników canonical JSON jest niedostępny"],
  ["Select 1–50 canonical results", "Wybierz od 1 do 50 wyników canonical JSON"],
  ["Canonical result changed since scanning; scan again", "Wynik canonical JSON zmienił się od wyszukiwania; wyszukaj ponownie"],
  ["Canonical result changed while copying; scan again", "Wynik canonical JSON zmienił się podczas kopiowania; wyszukaj ponownie"],
  ["Project catalog is invalid", "Katalog projektów jest nieprawidłowy"],
  ["Unknown project action", "Nieznane działanie dotyczące projektu"],
  ["Save key in OS credential store", "Zapisz klucz w magazynie systemowym"],
  ["Use saved OpenRouter key", "Użyj zapisanego klucza OpenRouter"],
  ["Remove saved OpenRouter key", "Usuń zapisany klucz OpenRouter"],
  ["Clear session key", "Wyczyść klucz sesji"],
  ["Manage OpenRouter key", "Zarządzaj kluczem OpenRouter"],
  ["OpenRouter API key", "Klucz API OpenRouter"],
  ["Key saved in the OS credential store and active for this session.", "Klucz zapisano w magazynie systemowym i uaktywniono w tej sesji."],
  ["Saved OpenRouter key is active for this session.", "Zapisany klucz OpenRouter jest aktywny w tej sesji."],
  ["Stored/session key cleared. The server environment still supplies a key.", "Usunięto zapisany klucz lub klucz sesji. Środowisko serwera nadal dostarcza klucz."],
  ["OpenRouter key removed from the selected storage.", "Usunięto klucz OpenRouter z wybranego magazynu."],
  ["OS credential storage is unavailable; use a session-only key.", "Systemowy magazyn poświadczeń jest niedostępny; użyj klucza tylko na tę sesję."],
  ["No OpenRouter key is saved in the OS store.", "W magazynie systemowym nie ma zapisanego klucza OpenRouter."],
  ["Unknown credential action.", "Nieznane działanie dotyczące klucza API."],
  ["One key is shared by ASR, correction and translation. OS storage is optional. If no secure store is available, use a session-only key. After restarting, choose Use saved OpenRouter key.", "Jeden klucz służy do ASR, korekty i tłumaczeń. Zapis systemowy jest opcjonalny. Jeśli bezpieczny magazyn nie jest dostępny, użyj klucza tylko na sesję. Po restarcie wybierz Użyj zapisanego klucza OpenRouter."],
  ["The key is saved only to this local server. Session-only keys are erased when server stops. You can explicitly save a key in the OS credential store and use it after a restart. ASR, correction and translation share this key; profiles and browser storage never contain it.", "Klucz trafia wyłącznie do tego lokalnego serwera. Klucz sesji znika po jego zatrzymaniu. Możesz jawnie zapisać klucz w magazynie systemowym i użyć go po restarcie. ASR, korekta i tłumaczenia korzystają z tego samego klucza; profile i pamięć przeglądarki go nie zawierają."],
  ["One OpenRouter key is available for ASR, correction and translation on this server. Session memory is cleared on exit; an explicitly saved OS entry remains until removed.", "Na serwerze jest dostępny jeden klucz OpenRouter do ASR, korekty i tłumaczeń. Pamięć sesji jest czyszczona po zakończeniu; jawnie zapisany klucz systemowy pozostaje do usunięcia."],
  ["Native Windows environment detected.", "Wykryto natywne środowisko Windows."],
  ["Native Windows setup and repair instructions", "Instrukcje konfiguracji i naprawy natywnego Windows"],
  ["This restores locked Python dependencies and the pinned private FFmpeg 7 shared runtime. Internet access is required. Save work and stop the GUI first.", "Przywraca przypięte zależności Pythona i prywatne biblioteki współdzielone FFmpeg 7. Wymaga internetu. Najpierw zapisz pracę i zatrzymaj GUI."],
  [
    "Jobs",
    "Zadania"
  ],
  [
    "Output",
    "Wynik"
  ],
  [
    "Recording language",
    "Język nagrania"
  ],
  [
    "Speakers",
    "Liczba mówców"
  ],
  [
    "Source files",
    "Źródła"
  ],
  [
    "Decision",
    "Działanie"
  ],
  [
    "process",
    "do przetworzenia"
  ],
  [
    "skip",
    "pomiń"
  ],
  [
    "none",
    "brak"
  ],
  [
    "None",
    "Brak"
  ],
  [
    "Dry-run",
    "Zaplanuj przetwarzanie"
  ],
  [
    "Planning…",
    "Planowanie…"
  ],
  [
    "Planning...",
    "Planowanie…"
  ],
  [
    "Dry-run completed",
    "Plan gotowy"
  ],
  [
    "Adding…",
    "Dodawanie…"
  ],
  [
    "Adding...",
    "Dodawanie…"
  ],
  [
    "Added to staged queue",
    "Dodano do kolejki oczekującej na uruchomienie"
  ],
  [
    "Inspecting…",
    "Sprawdzanie…"
  ],
  [
    "Inspection completed",
    "Sprawdzanie zakończone"
  ],
  [
    "Queue finished",
    "Kolejka ukończona"
  ],
  [
    "Queue is already running",
    "Kolejka jest już uruchomiona"
  ],
  [
    "No staged jobs to start",
    "Brak zadań oczekujących na uruchomienie"
  ],
  [
    "Prepare text for review",
    "Przygotuj tekst do sprawdzenia"
  ],
  [
    "Save and prepare for export",
    "Zapisz i przygotuj do eksportu"
  ],
  [
    "Formats",
    "Formaty"
  ],
  [
    "Apply translation",
    "Zastosuj tłumaczenie"
  ],
  [
    "Save translation",
    "Zapisz tłumaczenie"
  ],
  [
    "Save and export",
    "Zatwierdź i eksportuj"
  ],
  [
    "Continue to translation review",
    "Przejdź do przeglądu tłumaczenia"
  ],
  [
    "Translation review & export",
    "Weryfikacja tłumaczenia i eksport"
  ],
  [
    "Generate correction candidate",
    "Wygeneruj wstępną korektę"
  ],
  [
    "Generate translation candidate",
    "Wygeneruj propozycję tłumaczenia"
  ],
  [
    "Model ID",
    "Wpisz ID modelu"
  ],
  [
    "Check for current models and pricing",
    "Sprawdź dostępne modele i ceny"
  ],
  [
    "API endpoint",
    "Adres API"
  ],
  [
    "Reasoning-token budget",
    "Limit tokenów rozumowania"
  ],
  [
    "API check",
    "Sprawdzenie API"
  ],
  [
    "API key",
    "Klucz API"
  ],
  [
    "Set key for this session",
    "Ustaw klucz na tę sesję"
  ],
  [
    "Segments JSON",
    "Segmenty JSON"
  ],
  [
    "This makes an external request to the selected provider to read current model availability and listed input/output prices. It does not send transcript text and never runs automatically.",
    "Ta czynność wysyła zapytanie do wybranego dostawcy o dostępne modele i ceny wejścia/wyjścia. Nie wysyła transkrypcji i nigdy nie uruchamia się automatycznie."
  ],
  [
    "Treat API keys as secrets. Use a dedicated key with a low spending limit. Our testing on LLM correction of 20 podcast episodes used substantially less than a $2 limit.",
    "Traktuj klucze API jak hasła. Używaj osobnego klucza z niskim limitem wydatków; testy projektu na 20 odcinkach wykorzystały znacznie mniej niż limit 2 USD."
  ],
  [
    "The key is sent only to this loopback server, kept only for the current server process, never written to project files or browser storage, and must be entered again after restarting the GUI.",
    "Klucz trafia wyłącznie do tego lokalnego serwera i pozostaje tylko w pamięci jego procesu. Nie jest zapisywany w plikach projektu ani pamięci przeglądarki. Po ponownym uruchomieniu GUI trzeba podać go ponownie."
  ],
  [
    "Set a key for the active process or save it on local server. The key is shared with browsers connected to that process, but is never written to project files, saved workspaces, or browser storage.",
    "Skorzystaj ze zmiennej środowiskowej serwera lub ustaw klucz dla bieżącego procesu GUI. Klucz jest dostępny dla przeglądarek połączonych z tym procesem, ale nie trafia do plików projektu, zapisów pracy ani pamięci przeglądarki."
  ],
  [
    " I understand that transcript text is sent to a separately operated LM Studio API whose logging, retention, or forwarding EWP Transcriber cannot control. The translation remains non-final and requires semantic manual review.",
    " Rozumiem, że tekst transkrypcji trafia do osobno obsługiwanego API LM Studio. EWP Transcriber nie kontroluje jego rejestrowania, przechowywania ani przekazywania danych. Tłumaczenie jest wstępne i wymaga ręcznej weryfikacji znaczenia."
  ],
  [
    "Add a speaker available only in this editable review and its descendant revision.",
    "Dodaj mówcę do tego edytowalnego tekstu i utworzonej z niego rewizji."
  ],
  [
    "Apply a verified immutable revision before exporting.",
    "Zapisz zweryfikowaną rewizję przed eksportem."
  ],
  [
    "Apply a verified immutable revision before proceeding to translation.",
    "Zapisz zweryfikowaną rewizję przed przejściem do tłumaczenia."
  ],
  [
    "Choose a server-visible folder; no folder contents are uploaded.",
    "Wybierz katalog dostępny dla serwera w oknie systemowym. Zawartość katalogu nie jest przesyłana."
  ],
  [
    "Auto-save checked: no tracked changes to save.",
    "Sprawdzono autozapis: brak zmian ustawień do zapisania."
  ],
  [
    "Auto-save completed. No credential, confirmation, or editor text was stored.",
    "Autozapis zakończony. Nie zapisano danych dostępowych, potwierdzeń ani treści edytora."
  ],
  [
    "Auto-save detected tracked changes; validating workspace paths…",
    "Autozapis wykrył zmiany; sprawdzanie ścieżek obszaru pracy…"
  ],
  [
    "Auto-save inactive: load an available workspace first.",
    "Autozapis nieaktywny: najpierw wczytaj dostępny obszar pracy."
  ],
  [
    "Auto-save inactive: save or load a workspace first.",
    "Autozapis nieaktywny: najpierw zapisz lub wczytaj obszar pracy."
  ],
  [
    "Changes pending for auto-save. They will be validated at the next 60-second check.",
    "Zmiany oczekują na autozapis. Zostaną sprawdzone podczas kolejnej kontroli za maksymalnie 60 sekund."
  ],
  [
    "Checking current external model data…",
    "Sprawdzanie aktualnych danych modeli u dostawcy…"
  ],
  [
    "Choose an existing user-space audio file with the browser's native picker.",
    "Wybierz dostępny plik audio w systemowym oknie przeglądarki."
  ],
  [
    "Choose completed canonical result JSON files with the browser's native file picker.",
    "Wybierz pliki JSON ukończonych wyników transkrypcji w systemowym oknie przeglądarki."
  ],
  [
    "Completed canonical transcription loaded; configure optional correction before generating a candidate.",
    "Wczytano ukończoną transkrypcję. Skonfiguruj opcjonalną korektę przed wygenerowaniem wstępnej korekty."
  ],
  [
    "Correction is running; do not close the server.",
    "Korekta trwa; nie zamykaj serwera."
  ],
  [
    "Empty-unit handling changed; preview the saved translation again.",
    "Zmieniono obsługę pustych jednostek; ponownie zastosuj zapisany szkic tłumaczenia."
  ],
  [
    "Existing non-final correction candidate found for this canonical result; manual review is still required.",
    "Znaleziono wstępną korektę tej transkrypcji. Nadal wymaga ręcznego sprawdzenia."
  ],
  [
    "Export publication files from the applied verified revision.",
    "Wyeksportuj pliki z zapisanej, zweryfikowanej rewizji."
  ],
  [
    "Fill translation source fields from this verified revision.",
    "Uzupełnij źródło tłumaczenia tą zweryfikowaną rewizją."
  ],
  [
    "Generating correction…",
    "Generowanie wstępnej korekty…"
  ],
  [
    "LLM-assisted correction skipped; this output is now ready for manual review.",
    "Pominięto korektę z LLM. Tekst jest otwarty do ręcznego sprawdzenia."
  ],
  [
    "LLM-assisted translation skipped. An editable manual translation review is open below; save, preview, verify, apply, and optionally export it.",
    "Pominięto tłumaczenie z LLM. Otworzono edytowalne tłumaczenie: zapisz szkic, zastosuj tłumaczenie, sprawdź je, zapisz do eksportu i wyeksportuj."
  ],
  [
    "Next occurrence",
    "Następne wystąpienie"
  ],
  [
    "Previous occurrence",
    "Poprzednie wystąpienie"
  ],
  [
    "Non-final correction candidate generated; manual review is required.",
    "Wygenerowano wstępną korektę. Wymaga ręcznego sprawdzenia."
  ],
  [
    "Output folder selection cancelled.",
    "Anulowano wybór katalogu wyników."
  ],
  [
    "Preview passed: exact source lineage, complete target text, and immutable unit ownership validated. No translation was published.",
    "Sprawdzenie zakończone: potwierdzono pochodzenie źródła, kompletność tłumaczenia i przypisanie jednostek. Tłumaczenie nie zostało jeszcze zapisane do eksportu."
  ],
  [
    "Preview the current draft before applying.",
    "Zatwierdź bieżący szkic przed zapisaniem go do eksportu."
  ],
  [
    "Redo a current-editor change. This does not change saved files.",
    "Przywróć zmianę w bieżącym edytorze. Zapisane pliki pozostaną bez zmian."
  ],
  [
    "Remove this queue entry. Saved files remain on disk.",
    "Usuń tę pozycję z kolejki. Zapisane pliki pozostaną na dysku."
  ],
  [
    "Remove this unused revision-only speaker from the current draft.",
    "Usuń tego nieużywanego mówcę z bieżącego szkicu."
  ],
  [
    "Saved work state removed.",
    "Usunięto zapisany stan pracy."
  ],
  [
    "Saved workspace list refreshed.",
    "Odświeżono listę zapisów pracy."
  ],
  [
    "Select actionable queue items or reopen one correction before generating a candidate.",
    "Zaznacz dostępne pozycje kolejki lub otwórz jedną korektę przed wygenerowaniem wstępnej korekty."
  ],
  [
    "Select actionable queue items or reopen one translation before generating a candidate.",
    "Zaznacz dostępne pozycje kolejki lub otwórz jedno tłumaczenie przed wygenerowaniem propozycji."
  ],
  [
    "Select complete words or a sentence, then isolate that selected text for separate speaker assignment.",
    "Zaznacz całe słowa lub zdanie, a następnie wydziel zaznaczony tekst, aby przypisać mu innego mówcę."
  ],
  [
    "Selected queue output loaded; review provider settings and consent before generating a non-final translation candidate.",
    "Wczytano wybraną pozycję kolejki. Sprawdź ustawienia dostawcy i zgodę przed wygenerowaniem propozycji tłumaczenia."
  ],
  [
    "Speaker color",
    "Kolor mówcy"
  ],
  [
    "This saved review has already been applied.",
    "Ten zapisany tekst został już przygotowany do eksportu."
  ],
  [
    "Translation draft saved; preview is required again.",
    "Zapisano szkic tłumaczenia; ponownie zastosuj tłumaczenie."
  ],
  [
    "Translation is running; do not close the server.",
    "Tłumaczenie trwa; nie zamykaj serwera."
  ],
  [
    "Undo the last current-editor change. This does not change saved files.",
    "Cofnij ostatnią zmianę w bieżącym edytorze. Zapisane pliki pozostaną bez zmian."
  ],
  [
    "Verified manual translation applied.",
    "Zweryfikowane tłumaczenie zapisano i przygotowano do eksportu."
  ],
  [
    "Verified transcript source loaded from the completed review step.",
    "Wczytano zweryfikowane źródło z ukończonego sprawdzania tekstu."
  ],
  [
    "Verified transcript source loaded from this queue output.",
    "Wczytano zweryfikowane źródło z tej pozycji kolejki."
  ],
  [
    "Verified translation audited and exported.",
    "Tłumaczenie zatwierdzono i wyeksportowano."
  ],
  [
    "Versioned project dictionary published.",
    "Zapisano nową wersję słownika projektu."
  ],
  [
    "pending",
    "oczekuje"
  ],
  [
    "complete",
    "ukończone"
  ],
  [
    "failed",
    "błąd"
  ],
  [
    "skipped",
    "pominięte"
  ],
  [
    "running",
    "w toku"
  ],
  [
    "queued",
    "oczekuje na przetwarzanie"
  ],
  [
    "staged",
    "oczekuje na start"
  ],
  [
    "Review",
    "Weryfikacja"
  ],
  [
    "Original export",
    "Eksport źródła"
  ],
  [
    "LLM translation",
    "Tłumaczenie z LLM"
  ],
  [
    "Translated export",
    "Eksport tłumaczenia"
  ],
  [
    "Correction",
    "Korekta"
  ],
  [
    "Translation",
    "Tłumaczenie"
  ],
  [
    "ASR",
    "ASR"
  ],
  [
    "raw-asr",
    "surowa transkrypcja ASR"
  ],
  [
    "manual",
    "ręczna"
  ],
  [
    "automated",
    "automatyczna"
  ],
  [
    "manual-verified",
    "ręcznie zweryfikowane"
  ],
  [
    "unverified",
    "niezweryfikowane"
  ],
  [
    "manual-verified-revision",
    "ręcznie zweryfikowana rewizja"
  ],
  [
    "raw",
    "surowe"
  ],
  [
    "approved",
    "zatwierdzone"
  ],
  [
    "rejected",
    "odrzucone"
  ],
  [
    "Non-final candidate",
    "Wstępna propozycja"
  ],
  [
    "No — manual review required",
    "Nie — wymagane ręczne sprawdzenie"
  ],
  [
    "None — editable draft only",
    "Brak — tylko edytowalny szkic"
  ],
  [
    "None — manual review required",
    "Brak — wymagane ręczne sprawdzenie"
  ],
  [
    "Final",
    "Wersja ostateczna"
  ],
  [
    "Publication",
    "Zapis do eksportu"
  ],
  [
    "Source verification",
    "Weryfikacja źródła"
  ],
  [
    "Candidate",
    "Propozycja"
  ],
  [
    "Dictionary",
    "Słownik"
  ],
  [
    "Statistics",
    "Statystyki"
  ],
  [
    "Warnings",
    "Ostrzeżenia"
  ]
]) guiPolish.set(en.trim(), pl);
const guiPolishErrorDescriptions = new Map([
  [
    "GUI_DRY_RUN_REQUIRED",
    "Najpierw zaplanuj przetwarzanie i sprawdź plan dla dokładnie tego pliku, katalogu wyników, języka i liczby mówców. Następnie dodaj plik do kolejki."
  ],
  [
    "GUI_OUTPUT_REQUIRED",
    "Wprowadź wspólny katalog wyników przed zaplanowaniem przetwarzania lub dodaniem pliku do kolejki."
  ],
  [
    "GUI_CONFIRMATION_REQUIRED",
    "Potwierdź sprawdzenie planu przed dodaniem zadań do kolejki."
  ],
  [
    "GUI_CORRECTION_OUTPUT_ROOT_REQUIRED",
    "Wybierz katalog wyników korekty przed pominięciem korekty."
  ],
  [
    "GUI_CORRECTION_RESULT_REQUIRED",
    "Wybierz wynik transkrypcji przed pominięciem korekty."
  ],
  [
    "GUI_TRANSLATION_CANDIDATE_NOT_FOUND",
    "Nie można otworzyć przeglądu tłumaczenia, ponieważ brakuje jego wstępnej propozycji."
  ],
  [
    "GUI_TRANSLATION_OUTPUT_REQUIRED",
    "Wybierz katalog wyników tłumaczenia przed rozpoczęciem ręcznego tłumaczenia."
  ],
  [
    "GUI_TRANSLATION_RESULT_REQUIRED",
    "Wybierz wynik transkrypcji przed rozpoczęciem ręcznego tłumaczenia."
  ],
  [
    "GUI_WORKSPACE_SELECTION_REQUIRED",
    "Najpierw wybierz zapisany obszar pracy."
  ],
  [
    "GUI_API_UNAVAILABLE",
    "Lokalny serwer GUI jest niedostępny. Sprawdź, czy nadal działa, i ponów operację."
  ],
  [
    "GUI_REVIEW_CHANGED_DURING_SAVE",
    "Zapisano wcześniejszy szkic. Nowsze zmiany pozostają w edytorze; zapisz je i ponownie zatwierdź tekst."
  ],
  [
    "GUI_REVIEW_SESSION_NOT_FOUND",
    "Nie znaleziono zapisanego przeglądu dla tego nagrania."
  ],
  [
    "GUI_REVIEW_SPEAKER_IN_USE",
    "Ten mówca jest przypisany do tekstu. Zmień przypisanie wszystkich jego fragmentów przed usunięciem."
  ],
  [
    "GUI_REVIEW_SPLIT_CURSOR_REQUIRED",
    "Umieść kursor między całymi słowami, z tekstem po obu stronach podziału."
  ],
  [
    "GUI_TRANSLATION_REVIEW_RESTORE_FAILED",
    "Nie udało się przywrócić przeglądu tłumaczenia. Sprawdź dostępność zapisanego szkicu i jego źródła."
  ],
  [
    "GUI_QUEUE_ACTIVE",
    "Nie można usunąć zadania, które oczekuje na przetwarzanie lub jest właśnie przetwarzane."
  ],
  [
    "GUI_CSRF_REJECTED",
    "Sesja GUI jest nieaktualna. Odśwież stronę i ponów operację."
  ]
]);

function guiPolishDynamicText(text) {
  const estimate=/^Estimated recordings: (\d+) · Audio duration \(min\): ([\d.]+)$/.exec(text);
  if(estimate)return `Liczba nagrań: ${estimate[1]} · Długość audio (min): ${estimate[2]}`;
  const cloudHttp = /^OpenRouter ASR request failed \(HTTP (\d+)\); check model, key, credits and supported options$/.exec(text);
  if(cloudHttp) return `Żądanie ASR OpenRouter nie powiodło się (HTTP ${cloudHttp[1]}); sprawdź model, klucz, środki i obsługiwane opcje.`;
  const diagnostic = /^(PASS|WARNING|FAIL) · ([^:]+): ([\s\S]+)$/.exec(text);
  if (diagnostic) return `${({PASS:"POPRAWNE", WARNING:"OSTRZEŻENIE", FAIL:"BŁĄD"})[diagnostic[1]]} · ${diagnostic[2]}: ${guiUiText(diagnostic[3])}`;
  const rules = [
    [/^(\d+) unavailable queue items? omitted; check missing source or result files before restoring it\.$/, 'Pominięte pozycje kolejki: $1. Sprawdź brakujące pliki źródłowe lub wyniki przed przywróceniem.'],
    [/^(\d+) session-picked queue items? omitted because their temporary source cannot survive a GUI restart\.$/, 'Pominięte tymczasowe pozycje kolejki: $1. Ponownie wybierz oryginalne pliki przed wznowieniem pracy.'],
    [/^(\d+) stale file fields? cleared\.$/, 'Wyczyszczone nieaktualne ścieżki: $1.'],
    [/^Selected: (.+)\. Review the processing plan before adding these jobs to the queue\.$/, 'Wybrano: $1. Sprawdź plan przetwarzania przed dodaniem zadań do kolejki.'],
    [/^(\d+) temporary directories selected; ([\d.]+) MiB\. Confirm deletion within five minutes\.$/, 'Wybrano katalogi tymczasowe: $1; $2 MiB. Potwierdź usunięcie w ciągu pięciu minut.'],
    [/^Temporary directories removed: (\d+)\.$/, 'Usunięte katalogi tymczasowe: $1.'],
    [/^Cleanup stopped\. Removed: (\d+)\. Refresh the inventory before retrying\.$/, 'Zatrzymano usuwanie. Usunięto: $1. Odśwież listę przed kolejną próbą.'],
    [/^Started (\d+) queued job\(s\)$/, 'Uruchomiono zadania: $1'],
    [/^API OK · (.+)$/, 'API działa · $1'],
    [/^(\d+) compatible dictionary option\(s\) loaded\.$/, 'Wczytano pasujące słowniki: $1.'],
    [/^Planning (\d+) \/ (\d+): (.*)$/, 'Planowanie $1 z $2: $3'],
    [/^Added to staged queue: (\d+)\. Already completed: (\d+)\.$/, 'Dodano do kolejki: $1. Już ukończone: $2.'],
    [/^Inspecting (\d+) \/ (\d+): (.*)$/, 'Sprawdzanie $1 z $2: $3'],
    [/^Inspected (\d+) \/ (\d+) episodes\.\s*(.*)$/, 'Sprawdzono $1 z $2 plików. $3'],
    [/^Copying (.+) into this local GUI session…$/, 'Kopiowanie $1 do lokalnej sesji GUI…'],
    [/^Checking recording: (.+)$/, 'Sprawdzanie nagrania: $1'],
    [/^Possible ASR hallucination at (\d+:\d\d:\d\d)\. Amara\.org credit omitted from raw exports\. Check the original in manual review\.$/, 'Możliwa halucynacja ASR o $1. W surowych eksportach pominięto dopisek o Amara.org. Odsłuchaj ten fragment w korekcie ręcznej.'],
    [/^Words without an identified speaker: (\d+)\. The text was kept\. Check the speaker in manual review\.$/, 'Liczba słów bez ustalonego mówcy: $1. Tekst zachowano. Sprawdź mówcę w korekcie ręcznej.'],
    [/^Processing (\d+)\/(\d+), please wait…$/, 'Przetwarzanie $1/$2, proszę czekać…'],
    [/^Shared output folder selected: (.+)$/, 'Wybrano wspólny katalog wyników: $1'],
    [/^Generating correction (\d+) of (\d+): (.*)$/, 'Generowanie wstępnej korekty $1 z $2: $3'],
    [/^Generating translation (\d+) of (\d+): (.*)$/, 'Generowanie propozycji tłumaczenia $1 z $2: $3'],
    [/^Correction batch finished: (\d+) candidates?, (\d+) errors?\.$/, 'Korekta zakończona: propozycje $1, błędy $2.'],
    [/^Translation batch finished: (\d+) candidates?, (\d+) errors?\. Open each candidate from its semantic review queue row\.$/, 'Tłumaczenie zakończone: propozycje $1, błędy $2. Otwórz każdą propozycję z jej pozycji kolejki przeglądu tłumaczenia.'],
    [/^LLM-assisted correction skipped for (\d+) of (\d+) selected outputs: (.*)$/, 'Pominięto korektę z LLM dla $1 z $2 wybranych wyników: $3'],
    [/^Skipped LLM-assisted translation for (\d+) selected outputs?\. (.*)$/, 'Pominięto tłumaczenie z LLM dla wybranych wyników: $1. $2'],
    [/^Use each semantic review queue row for manual translation\.$/, 'Otwórz odpowiednią pozycję kolejki przeglądu, aby tłumaczyć ręcznie.'],
    [/^(\d+) units$/, 'Liczba jednostek: $1'], [/^(\d+) sections$/, 'Liczba sekcji: $1'],
    [/^(.+) · (pl|en|auto) · speakers: (auto|\d+)$/, '$1 · $2 · liczba mówców: $3'],
    [/^(.*) · source: (.*)$/, (all, before, state) => `${before} · źródło: ${guiUiText(state)}`],
    [/^WARNING: source is (.+), not manually verified\. The non-final translation requires semantic manual review\.$/, (all, state) => `OSTRZEŻENIE: źródło to ${guiUiText(state)} i nie zostało ręcznie zweryfikowane. Wstępne tłumaczenie wymaga sprawdzenia i zatwierdzenia.`],
    [/^Error: (.+)$/, (all, error) => `Błąd: ${guiUiText(error)}`],
    [/^Status: (.+)$/, (all, status) => `Stan: ${guiUiText(status)}`],
    [/^Available correction dictionaries$/, 'Dostępne słowniki korekty'],
    [/^Available translation dictionaries$/, 'Dostępne słowniki tłumaczenia'],
    [/^Dictionary document format v(.+); edition is identified by the dictionary ID\.$/, 'Format dokumentu słownika: v$1; wersję identyfikuje ID słownika.'],
    [/^(\d+) occurrence\(s\) across (\d+) case\(s\)$/, 'Liczba wystąpień: $1; liczba nagrań: $2'],
    [/^Example · (.*)$/, 'Przykład · $1'], [/^Before: (.*)$/, 'Przed: $1'], [/^After: (.*)$/, 'Po: $1'],
    [/^Show (\d+) more occurrences$/, 'Pokaż kolejne wystąpienia: $1'],
    [/^(.+): (\d+) candidates; (\d+) pending, (\d+) approved, (\d+) rejected\.$/, '$1: propozycje $2; oczekujące $3, zatwierdzone $4, odrzucone $5.'],
    [/^Draft saved before removing (speaker_\d+)\. Save again when the current review is ready\.$/, 'Zapisano szkic przed usunięciem $1. Zapisz go ponownie po zakończeniu sprawdzania.'],
    [/^(speaker_\d+) removed from this revision-only speaker list\. Save the draft when ready\.$/, 'Usunięto $1 z listy mówców tej rewizji. Zapisz gotowy szkic.'],
    [/^Draft saved before adding (speaker_\d+)\. Rename it if needed, assign it to isolated text, then save again\.$/, 'Zapisano szkic przed dodaniem $1. W razie potrzeby zmień nazwę, przypisz mówcę do wydzielonego tekstu i zapisz ponownie.'],
    [/^(speaker_\d+) added for this revision only\. Rename it if needed, then assign it to isolated text and save the draft\.$/, 'Dodano $1 tylko do tej rewizji. W razie potrzeby zmień nazwę, przypisz mówcę do wydzielonego tekstu i zapisz szkic.'],
    [/^Cleared (\d+) queue items?; reloading the blank work area\.$/, 'Usunięto pozycje kolejki: $1; wczytywanie pustego obszaru pracy.'],
    [/^Workspace auto-saved: (.*)\.$/, 'Automatycznie zapisano obszar pracy: $1.'],
    [/^Saved work state file imported: (.*)\.$/, 'Zaimportowano zapis pracy: $1.'],
    [/^Auto-save could not save the tracked changes and will retry: (.*)$/, (all, error) => `Autozapis nie zapisał zmian i spróbuje ponownie: ${guiUiText(error)}`],
    [/^(\d+) session-picked queue items? omitted because their temporary source cannot survive a GUI restart\.$/, 'Pominięto pozycje kolejki: $1, ponieważ ich tymczasowe źródła nie przetrwają restartu GUI.'],
    [/^(\d+) unavailable queue items? omitted; add its original source again before resuming it\.$/, 'Pominięto niedostępne pozycje kolejki: $1; dodaj ponownie plik źródłowy przed wznowieniem.'],
    [/^(\d+) stale file fields? cleared\.$/, 'Wyczyszczono nieaktualne pola plików: $1.'],
    [/^Inventory complete\. (\d+) saved workspaces? audited\.$/, 'Sprawdzanie zakończone. Liczba sprawdzonych zapisów pracy: $1.'],
    [/^Inventory complete: (\d+) managed cop(?:y|ies), (\d+) eligible; (\d+) saved workspaces? audited\.$/, 'Sprawdzanie zakończone: kopie źródeł $1, możliwe do usunięcia $2; sprawdzone zapisy pracy $3.'],
    [/^(\d+) unreferenced managed source cop(?:y|ies) permanently deleted\. Publication artifacts were not changed\.$/, 'Trwale usunięto nieużywane kopie źródeł: $1. Pliki publikacji pozostały bez zmian.'],
    [/^Select (.+) for permanent managed-source cleanup$/, 'Zaznacz $1 do trwałego usunięcia kopii źródłowej'],
    [/^Select (.+) for a future bulk (.+) operation$/, 'Zaznacz $1 do działania zbiorczego w tej kolejce'],
    [/^Permanently delete (\d+) selected unreferenced managed source cop(?:y|ies)\? This cannot be undone by EWP Transcriber\. Confirm that this output directory and any separate workspace catalogs are backed up\.$/, 'Trwale usunąć zaznaczone nieużywane kopie źródłowe: $1? EWP Transcriber nie może cofnąć tej operacji. Potwierdź wykonanie kopii zapasowej katalogu wyników i katalogów zapisów pracy.'],
    [/^(\d+) saved results? added\.\s*(.*)$/, 'Dodano zapisane wyniki: $1. $2'],

    [/^Accepted Ubuntu (.+) baseline detected\.$/, 'Wykryto obsługiwaną wersję Ubuntu $1.'],
    [/^Executable '(.+)' is available\.$/, 'Program „$1” jest dostępny.'],
    [/^Executable '(.+)' returned an error\.$/, 'Program „$1” zwrócił błąd.'],
    [/^Required executable '(.+)' is missing\.$/, 'Brakuje wymaganego programu „$1”.'],
    [/^Unable to run '(.+)'\.$/, 'Nie można uruchomić programu „$1”.'],
    [/^Pinned local (.+) model snapshot is available\.$/, 'Przypięta lokalna wersja modelu ($1) jest dostępna.'],
    [/^Pinned local (.+) model snapshot is missing; follow WSL config\/MODEL_SETUP.md\.$/, 'Brakuje przypiętej lokalnej wersji modelu ($1); postępuj według WSL config/MODEL_SETUP.md.'],
    [/^Speech dependencies failed to load\.[\s\S]*$/, 'Nie udało się załadować zależności mowy. Zatrzymaj GUI i uruchom bash scripts/repair-dependencies.sh w repozytorium transkrypcji. Szczegóły naprawy są w Ustawieniach. Jeśli problem pojawił się po aktualizacji Ubuntu 24.04 do 26.04, skorzystaj z WSL config/UBUNTU_UPGRADE.md lub /help/ubuntu-upgrade.'],
    [/^(.+) · (correction|translation)( \(removed\))?$/, (all, name, kind, removed) => `${name} · ${kind === "correction" ? "korekta" : "tłumaczenie"}${removed ? " (usunięty z listy)" : ""}`],
    [/^(.+) · (.+) catalog · (available|paths unavailable) · (.*)$/, (all, name, catalog, state, date) => `${name} · katalog ${catalog} · ${state === "available" ? "dostępny" : "ścieżki niedostępne"} · ${date}`],

    [/^([^:]+): (pending|complete|failed|skipped)$/, (all, label, state) => `${guiUiText(label)}: ${guiUiText(state)}`],
  ];
  for (const [pattern, replacement] of rules) {
    if (pattern.test(text)) return text.replace(pattern, replacement);
  }
  return null;
}

for (const [en, pl] of [
  [
    "* or comma-separated recording IDs",
    "* lub ID nagrań oddzielone przecinkami"
  ],
  [
    "Alignment warnings",
    "Ostrzeżenia dopasowania słów"
  ],
  [
    "Append this entire block to the previous block. Set the previous block's speaker first if needed.",
    "Dołącz cały fragment do poprzedniego. W razie potrzeby najpierw ustaw mówcę poprzedniego fragmentu."
  ],
  [
    "Auto-save active. The next check runs within 60 seconds.",
    "Autozapis aktywny. Kolejne sprawdzenie zmian nastąpi w ciągu 60 sekund."
  ],
  [
    "Auto-save is off for this active workspace.",
    "Autozapis jest wyłączony dla bieżącego obszaru pracy."
  ],
  [
    "Canonical JSON",
    "Źródłowy wynik JSON"
  ],
  [
    "Checking; no transcript text is sent",
    "Sprawdzanie; tekst transkrypcji nie jest wysyłany"
  ],
  [
    "Clear EWP browser state and reload? This removes browser-stored paths, active review pointers, and display choices. It does not delete saved reviews, revisions, exports, dictionaries, queued server jobs, or any other files on disk. Unsaved changes will be lost.",
    "Wyczyścić stan EWP w przeglądarce i odświeżyć stronę? Usunięte zostaną zapamiętane ścieżki, otwarte przeglądy i ustawienia wyświetlania. Zapisane szkice, rewizje, eksporty, słowniki, zadania serwera i pliki na dysku pozostaną bez zmian. Niezapisane zmiany edytora zostaną utracone."
  ],
  [
    "Clear the current queue and unsaved browser work, then start with a blank slate? Saved work states, transcripts, reviews, revisions, exports, and dictionaries will not be deleted. Active transcription must finish first.",
    "Wyczyścić bieżącą kolejkę i niezapisaną pracę w przeglądarce? Zapisane stany pracy, transkrypcje, szkice, rewizje, eksporty i słowniki pozostaną bez zmian. Aktywna transkrypcja musi najpierw się zakończyć."
  ],
  [
    "Clear the current review from this browser? Saved review files will remain on disk.",
    "Wyczyścić bieżący tekst z przeglądarki? Zapisane pliki pozostaną na dysku."
  ],
  [
    "Clear the current translation review from this browser? Saved drafts remain on disk.",
    "Wyczyścić bieżący przegląd tłumaczenia z przeglądarki? Zapisane szkice pozostaną na dysku."
  ],
  [
    "Current review cleared from the browser. Saved files were not deleted.",
    "Wyczyszczono bieżący tekst z przeglądarki. Nie usunięto zapisanych plików."
  ],
  [
    "Current translation review cleared from the browser. Saved drafts remain on disk.",
    "Wyczyszczono bieżący przegląd tłumaczenia z przeglądarki. Zapisane szkice pozostają na dysku."
  ],
  [
    "Cursor split created two editable blocks. Save and Preview to validate real word alignment before Apply.",
    "Podział utworzył dwa edytowalne fragmenty. Zapisz szkic i zatwierdź tekst, aby sprawdzić dopasowanie słów przed zapisaniem do eksportu."
  ],
  [
    "Default GUI workspace location",
    "Domyślne miejsce zapisów pracy GUI"
  ],
  [
    "Dictionary ID is required",
    "Wymagane jest ID słownika"
  ],
  [
    "Discard the current unsaved translation edits and restore the saved draft?",
    "Odrzucić niezapisane zmiany tłumaczenia i przywrócić zapisany szkic?"
  ],
  [
    "Draft saved before merge. Entire block merged with the previous block; save again before previewing.",
    "Zapisano szkic przed połączeniem. Cały fragment połączono z poprzednim; zapisz ponownie przed zatwierdzeniem."
  ],
  [
    "Draft saved before separation. Selected text isolated; choose its speaker, then save again.",
    "Zapisano szkic przed wydzieleniem tekstu. Wybierz mówcę wydzielonego fragmentu i zapisz ponownie."
  ],
  [
    "Draft saved;",
    "Zapisano szkic;"
  ],
  [
    "Entire block merged with the previous block. Save the draft before previewing.",
    "Połączono cały fragment z poprzednim. Zapisz szkic przed zatwierdzeniem."
  ],
  [
    "Immutable revision already written",
    "Niezmienna rewizja jest już zapisana"
  ],
  [
    "Immutable revision written",
    "Zapisano niezmienną rewizję"
  ],
  [
    "Inspection failed",
    "Sprawdzanie pliku nie powiodło się"
  ],
  [
    "Intentional empty units",
    "Celowo puste jednostki"
  ],
  [
    "Merge this entire block with the previous block? The current unsaved draft can still be cleared or edited before saving.",
    "Połączyć cały fragment z poprzednim? Bieżący szkic nadal można wyczyścić lub edytować przed zapisem."
  ],
  [
    "No compatible dictionaries found in this catalog.",
    "Nie znaleziono pasujących słowników w tym katalogu."
  ],
  [
    "No — semantic review required",
    "Nie — wymagane sprawdzenie znaczenia"
  ],
  [
    "Non-final translation candidate generated; semantic manual review is required.",
    "Wygenerowano propozycję tłumaczenia. Wymaga ręcznej weryfikacji znaczenia."
  ],
  [
    "None — restored editable draft",
    "Brak — przywrócono edytowalny szkic"
  ],
  [
    "None — validation only",
    "Brak — tylko sprawdzenie"
  ],
  [
    "Planned revision",
    "Planowana rewizja"
  ],
  [
    "Preview passed: intentional empty units were recorded and will be omitted from exports. No translation was published.",
    "Sprawdzenie zakończone: zapisano celowo puste jednostki, które zostaną pominięte w eksporcie. Tłumaczenie nie zostało jeszcze zapisane do eksportu."
  ],
  [
    "Preview passed; review remains unpublished",
    "Sprawdzenie zakończone; tekst nie jest jeszcze zapisany do eksportu"
  ],
  [
    "Preview passed; this review is already published",
    "Sprawdzenie zakończone; ten tekst jest już zapisany do eksportu"
  ],
  [
    "Private default workspace catalog",
    "Prywatny domyślny katalog zapisów pracy"
  ],
  [
    "Publish this exact previewed draft as an immutable verified revision.",
    "Zapisz ten dokładnie sprawdzony szkic jako niezmienną, zweryfikowaną rewizję."
  ],
  [
    "Redid the current-editor change. Save before previewing.",
    "Przywrócono zmianę w edytorze. Zapisz przed zastosowaniem tłumaczenia."
  ],
  [
    "Redo applied to the current draft. Preview again before applying.",
    "Przywrócono zmianę w szkicu. Ponownie zatwierdź tekst przed zapisaniem do eksportu."
  ],
  [
    "Revision file",
    "Plik rewizji"
  ],
  [
    "Revision tokens",
    "Tokeny rewizji"
  ],
  [
    "Save the current translation draft before clearing it from this browser? Saved drafts remain on disk.",
    "Zapisać bieżący szkic tłumaczenia przed wyczyszczeniem go z przeglądarki? Zapisane szkice pozostaną na dysku."
  ],
  [
    "Saved applied review restored",
    "Przywrócono zapisany, zweryfikowany tekst"
  ],
  [
    "Saved applied review restored.",
    "Przywrócono zapisany, zweryfikowany tekst."
  ],
  [
    "Saved applied translation review restored for this output.",
    "Przywrócono zapisane i zweryfikowane tłumaczenie tego wyniku."
  ],
  [
    "Saved applied translation review restored from disk.",
    "Przywrócono zapisane i zweryfikowane tłumaczenie z dysku."
  ],
  [
    "Saved translation draft restored for this output; preview is required again.",
    "Przywrócono szkic tłumaczenia tego wyniku; ponownie zastosuj tłumaczenie."
  ],
  [
    "Saved translation draft restored from disk; preview is required again.",
    "Przywrócono szkic tłumaczenia z dysku; ponownie zastosuj tłumaczenie."
  ],
  [
    "Undid the last current-editor change. Save before previewing.",
    "Cofnięto ostatnią zmianę w edytorze. Zapisz przed zastosowaniem tłumaczenia."
  ],
  [
    "Undo applied to the current draft. Preview again before applying.",
    "Cofnięto zmianę w szkicu. Ponownie zatwierdź tekst przed zapisaniem do eksportu."
  ],
  [
    "Unreferenced — eligible for cleanup",
    "Nieużywane — można usunąć"
  ],
  [
    "paths unavailable",
    "ścieżki niedostępne"
  ],
  [
    "this saved work state",
    "ten zapis pracy"
  ],
  [
    "· Timing unavailable",
    "· Znaczniki czasu niedostępne"
  ],
  [
    "Python version is supported.",
    "Wersja Pythona jest obsługiwana."
  ],
  [
    "Python 3.12 is required.",
    "Wymagany jest Python 3.12."
  ],
  [
    "WSL2 environment detected.",
    "Wykryto środowisko WSL2."
  ],
  [
    "WSL2 was not detected.",
    "Nie wykryto WSL2."
  ],
  [
    "Environment differs from the accepted Ubuntu 24.04 / 26.04 baselines.",
    "Środowisko różni się od obsługiwanych wersji Ubuntu 24.04 i 26.04."
  ],
  [
    "NVIDIA GPU visibility is unavailable: nvidia-smi is missing.",
    "Nie można sprawdzić karty NVIDIA: brakuje nvidia-smi."
  ],
  [
    "NVIDIA GPU query failed.",
    "Nie udało się odczytać danych karty NVIDIA."
  ],
  [
    "NVIDIA GPU query returned no usable device.",
    "Nie znaleziono dostępnej karty NVIDIA."
  ],
  [
    "NVIDIA GPU is visible.",
    "Karta NVIDIA jest widoczna."
  ],
  [
    "Unable to verify CUDA availability in PyTorch.",
    "Nie można sprawdzić dostępności CUDA w PyTorch."
  ],
  [
    "CUDA is available in PyTorch.",
    "CUDA jest dostępna w PyTorch."
  ],
  [
    "CUDA is not available in PyTorch.",
    "CUDA jest niedostępna w PyTorch."
  ],
  [
    "Speech dependency test could not finish; repair the locked environment and retry.",
    "Test zależności mowy nie zakończył się. Napraw środowisko zgodnie z plikiem blokady i spróbuj ponownie."
  ],
  [
    "Speech libraries, TorchCodec/FFmpeg and CTranslate2 CUDA load successfully.",
    "Biblioteki mowy, TorchCodec/FFmpeg oraz CTranslate2 CUDA ładują się poprawnie."
  ],
  [
    "HF_TOKEN is present.",
    "HF_TOKEN jest ustawiony."
  ],
  [
    "HF_TOKEN is missing.",
    "HF_TOKEN nie jest ustawiony."
  ],
  [
    "Run Test local dependencies first.",
    "Najpierw uruchom test lokalnych zależności."
  ],
  [
    "All active queue jobs must use the same output directory.",
    "Wszystkie aktywne zadania kolejki muszą używać tego samego katalogu wyników."
  ],
  [
    "Manual verification confirmation is required",
    "Wymagane jest potwierdzenie ręcznego sprawdzenia."
  ],
  [
    "Semantic manual verification confirmation is required",
    "Wymagane jest potwierdzenie ręcznej weryfikacji znaczenia tłumaczenia."
  ],
  [
    "Output path must be a directory",
    "Ścieżka wyników musi wskazywać katalog."
  ],
  [
    "Symbolic-link paths are not allowed",
    "Ścieżki będące dowiązaniami symbolicznymi są niedozwolone."
  ],
  [
    "Path is inside a prohibited operating-system directory",
    "Ścieżka wskazuje chroniony katalog systemu operacyjnego."
  ],
  [
    "Enter one non-empty API key without whitespace.",
    "Podaj jeden niepusty klucz API bez białych znaków."
  ],
  [
    "No desktop folder dialog is available. Enter the output directory path directly.",
    "Systemowe okno wyboru katalogu jest niedostępne. Wpisz ścieżkę katalogu wyników bezpośrednio."
  ]
]) guiPolish.set(en, pl);
for (const [code, description] of [
  [
    "GUI_REVIEW_ACTIVE",
    "Najpierw wyczyść bieżący tekst, aby otworzyć inny przegląd."
  ],
  [
    "GUI_REVIEW_ACTIVE_CHANGED",
    "Aktywny przegląd zmienił się podczas zapisu. Otwórz ponownie wybrane nagranie."
  ],
  [
    "GUI_REVIEW_CURSOR_BOUNDARY",
    "Umieść kursor między całymi słowami. Po obu stronach musi pozostać tekst. Dla zaznaczenia użyj wydzielenia tekstu."
  ],
  [
    "GUI_REVIEW_SELECTION_REQUIRED",
    "Zaznacz całe słowo, kilka słów lub zdanie przed wydzieleniem tekstu."
  ],
  [
    "GUI_REVIEW_SESSION_INPUT_REQUIRED",
    "Najpierw wybierz wynik transkrypcji i katalog zapisu przeglądu."
  ],
  [
    "GUI_REVIEW_STRUCTURE_INVALID",
    "Wybrany fragment zmienił się lub jest niedostępny. Wczytaj aktualny szkic i ponów operację."
  ],
  [
    "GUI_WORKSPACE_REVIEW_SAVE_FAILED",
    "Nie udało się zapisać otwartego szkicu. Sprawdź stan edytora przed zapisaniem obszaru pracy."
  ],
  [
    "GUI_CORRECTION_BACKEND_UNAVAILABLE",
    "API korekty nie odpowiedziało poprawnie na sprawdzenie gotowości. Sprawdź adres API i serwer."
  ],
  [
    "GUI_CORRECTION_BUSY",
    "Inna korekta jest już uruchomiona. Poczekaj na jej zakończenie."
  ],
  [
    "GUI_CORRECTION_CLOUD_OPT_IN_REQUIRED",
    "Korzystanie z OpenRouter wymaga wyraźnej zgody na wysłanie tekstu do chmury."
  ],
  [
    "GUI_CORRECTION_CONFIRMATION_REQUIRED",
    "Potwierdź zasady wysyłania tekstu do dostawcy i konieczność ręcznego sprawdzenia wstępnej korekty."
  ],
  [
    "GUI_CORRECTION_CREDENTIAL_MISSING",
    "Brakuje klucza API OpenRouter w bieżącej sesji GUI."
  ],
  [
    "GUI_CORRECTION_CREDENTIAL_REJECTED",
    "Połączenie z dostawcą działa, ale klucz API nie został poprawnie zweryfikowany."
  ],
  [
    "GUI_CORRECTION_DICTIONARY_INVALID",
    "Wybrany projekt nie pasuje do słownika. Sprawdź ID projektu i słownik."
  ],
  [
    "GUI_CORRECTION_MODEL_REQUIRED",
    "Wybierz lub wpisz dokładne ID modelu korekty."
  ],
  [
    "GUI_CORRECTION_MODEL_UNAVAILABLE",
    "Wybrany model korekty nie jest dostępny u dostawcy."
  ],
  [
    "GUI_CORRECTION_PROVIDER_INVALID",
    "Wybrany dostawca korekty jest nieobsługiwany."
  ],
  [
    "GUI_DICTIONARY_CATALOG_TOO_LARGE",
    "Katalog słowników zawiera ponad 1000 plików JSON. Wybierz mniejszy katalog."
  ],
  [
    "GUI_DICTIONARY_CONFLICT",
    "Propozycja słownika zmieniła się od wczytania. Wczytaj ją ponownie."
  ],
  [
    "GUI_DICTIONARY_DECISIONS_INVALID",
    "Każdy wpis propozycji musi mieć jedną prawidłową decyzję."
  ],
  [
    "GUI_DICTIONARY_ID_REQUIRED",
    "Podaj ID nowej wersji słownika."
  ],
  [
    "GUI_DICTIONARY_PROJECT_REQUIRED",
    "Podaj ID projektu słownika."
  ],
  [
    "GUI_EXPORT_COLOR_INVALID",
    "Wybierz kolor w formacie #RRGGBB dla istniejącego mówcy."
  ],
  [
    "GUI_EXPORT_FORMAT_INVALID",
    "Wybrany format eksportu jest nieobsługiwany."
  ],
  [
    "GUI_GPU_BUSY",
    "Poczekaj na zakończenie aktywnej transkrypcji przed lokalnym tłumaczeniem."
  ],
  [
    "GUI_REVIEW_CONFLICT",
    "Tekst zmienił się od wczytania. Wczytaj aktualną wersję przed zapisem."
  ],
  [
    "GUI_REVIEW_PREVIEW_REQUIRED",
    "Najpierw zatwierdź bieżący zapisany szkic, a następnie zapisz go do eksportu."
  ],
  [
    "GUI_REVIEW_RESULT_MISMATCH",
    "Zapisany przegląd należy do innego wyniku transkrypcji."
  ],
  [
    "GUI_REVIEW_SESSION_INVALID",
    "Zapis sesji przeglądu jest nieprawidłowy. Wybierz właściwy plik i źródło."
  ],
  [
    "GUI_TRANSLATION_BACKEND_UNAVAILABLE",
    "API tłumaczenia nie odpowiedziało poprawnie na sprawdzenie gotowości. Sprawdź adres API i serwer."
  ],
  [
    "GUI_TRANSLATION_BUSY",
    "Inne tłumaczenie jest już uruchomione. Poczekaj na jego zakończenie."
  ],
  [
    "GUI_TRANSLATION_CLOUD_OPT_IN_REQUIRED",
    "Korzystanie z OpenRouter wymaga wyraźnej zgody na wysłanie tekstu do chmury."
  ],
  [
    "GUI_TRANSLATION_CONFIRMATION_REQUIRED",
    "Potwierdź zasady wysyłania tekstu do API i konieczność ręcznego sprawdzenia propozycji tłumaczenia."
  ],
  [
    "GUI_TRANSLATION_CREDENTIAL_MISSING",
    "Brakuje klucza API OpenRouter w bieżącej sesji GUI."
  ],
  [
    "GUI_TRANSLATION_CREDENTIAL_REJECTED",
    "Połączenie z dostawcą działa, ale klucz API nie został poprawnie zweryfikowany."
  ],
  [
    "GUI_TRANSLATION_EXPORT_FORMAT_INVALID",
    "Wybrany format eksportu tłumaczenia jest nieobsługiwany."
  ],
  [
    "GUI_TRANSLATION_LANGUAGE_INVALID",
    "Wybierz polski lub angielski jako język docelowy."
  ],
  [
    "GUI_TRANSLATION_MODEL_REQUIRED",
    "Wybierz lub wpisz dokładne ID modelu tłumaczenia."
  ],
  [
    "GUI_TRANSLATION_MODEL_UNAVAILABLE",
    "Wybrany model tłumaczenia nie jest dostępny u dostawcy."
  ],
  [
    "GUI_TRANSLATION_OUTPUT_MODE_INVALID",
    "Wybrany tryb odpowiedzi tłumaczenia jest nieobsługiwany."
  ],
  [
    "GUI_TRANSLATION_PROVIDER_INVALID",
    "Wybrany dostawca tłumaczenia jest nieobsługiwany."
  ],
  [
    "GUI_TRANSLATION_REASONING_INVALID",
    "Limit tokenów rozumowania musi być nieujemną liczbą całkowitą."
  ],
  [
    "GUI_TRANSLATION_REQUEST_INVALID",
    "Nie udało się utworzyć propozycji tłumaczenia. Sprawdź szczegóły techniczne."
  ],
  [
    "GUI_TRANSLATION_REVIEW_CONFLICT",
    "Szkic tłumaczenia zmienił się od wczytania. Wczytaj aktualną wersję."
  ],
  [
    "GUI_TRANSLATION_REVIEW_PREVIEW_REQUIRED",
    "Ponownie zastosuj zapisany szkic z bieżącym ustawieniem pustych jednostek przed zapisaniem do eksportu."
  ],
  [
    "GUI_TRANSLATION_REVIEW_STRUCTURE_INVALID",
    "Nie można zmieniać tożsamości jednostek tłumaczenia. Wczytaj prawidłowy szkic."
  ],
  [
    "GUI_TRANSLATION_REVIEW_TARGET_REQUIRED",
    "Wybierz polski lub angielski przed otwarciem ręcznego tłumaczenia."
  ]
]) guiPolishErrorDescriptions.set(code, description);

for (const [en, pl] of [
  ["verified", "zweryfikowane"], ["Passed", "Poprawne"], ["None — preview only", "Brak — tylko sprawdzenie"],
  ["Saved applied review restored from disk", "Przywrócono zweryfikowany tekst z dysku"],
  ["Saved applied review restored from workspace", "Przywrócono zweryfikowany tekst z zapisu pracy"],
  ["Saved review for this output restored.", "Przywrócono zapisany tekst tego wyniku."],
  ["Saved review restored from disk; preview is required again", "Przywrócono tekst z dysku; ponownie zatwierdź tekst"],
  ["Saved review restored from workspace; preview is required again", "Przywrócono tekst z zapisu pracy; ponownie zatwierdź tekst"],
  ["Saved review restored; preview is required again", "Przywrócono tekst; ponownie go zatwierdź"],
  ["Selected text isolated. Choose its speaker, then save the draft.", "Wydzielono zaznaczony tekst. Wybierz mówcę i zapisz szkic."],
  ["Failed to fetch", "Nie udało się połączyć z lokalnym serwerem."],
  ["Dictionary changed; refresh the library before removing it", "Słownik zmienił się. Odśwież bibliotekę przed usunięciem z listy."],
  ["Dictionary changed; reopen it before saving a new version", "Słownik zmienił się. Wczytaj go ponownie przed zapisem nowej wersji."],
  ["An edited edition must keep the dictionary kind", "Nowa wersja musi zachować rodzaj słownika."],
  ["Use a new dictionary ID for this version; existing editions are immutable", "Podaj nowe ID wersji słownika. Istniejących wersji nie można nadpisywać."],
  ["Translation dictionary languages must differ", "Języki źródłowy i docelowy słownika muszą się różnić."],
  ["That dictionary ID already exists; choose a new version ID", "To ID słownika już istnieje. Podaj ID nowej wersji."],
  ["Dictionary edit provenance conflict", "Wykryto konflikt pochodzenia edycji słownika."],
  ["Profile name must contain 1–80 printable characters", "Nazwa profilu musi zawierać od 1 do 80 widocznych znaków."],
  ["Use a custom name to preserve configured profiles", "Podaj własną nazwę, aby zachować skonfigurowane profile."],
  ["A profile needs 1–32 colors in #RRGGBB format", "Profil wymaga od 1 do 32 kolorów w formacie #RRGGBB."],
  ["Dictionary document must be a JSON object", "Dokument słownika musi być obiektem JSON."],
  ["Dictionary publication confirmation is required", "Potwierdź sprawdzenie słownika przed zapisaniem wersji."],
  ["Profile colors must be an array of strings", "Kolory profilu muszą stanowić listę wartości tekstowych."],
  ["Workspace name must contain 1 to 100 characters", "Nazwa zapisu pracy musi zawierać od 1 do 100 znaków."],
  ["The selected file size is invalid or exceeds the 16 GiB local limit.", "Rozmiar pliku jest nieprawidłowy lub przekracza lokalny limit 16 GiB."],
  ["This input is already staged, queued, or running.", "Ten plik jest już dodany do kolejki lub przetwarzany."],
  ["This selected audio is already staged or running", "Ten plik audio jest już dodany do kolejki lub przetwarzany."],
  ["A grouped source is already staged or running", "Jedna ze ścieżek nagrania jest już dodana do kolejki lub przetwarzana."],
  ["The staged source changed after dry-run. Inspect and stage the current file again.", "Plik źródłowy zmienił się po zaplanowaniu. Sprawdź go i ponownie dodaj do kolejki."],
  ["The selected audio changed since the reviewed dry-run", "Wybrany plik audio zmienił się od sprawdzenia planu."],
  ["A grouped source changed after dry-run", "Jedna ze ścieżek nagrania zmieniła się po zaplanowaniu."],
  ["No saved GUI review session exists under this output root.", "Brak zapisanego przeglądu GUI w tym katalogu wyników."],
  ["Saved workspace does not exist", "Zapisany obszar pracy nie istnieje."],
  ["Saved workspace is invalid", "Zapisany obszar pracy jest nieprawidłowy."],
  ["Speaker count must be auto or an integer from 1 to 6", "Wybierz wykrywanie automatyczne lub liczbę mówców od 1 do 6."],
  ["Language must be pl, en, or auto", "Język musi mieć wartość pl, en lub auto."],
  ["Queued or running transcription jobs cannot be removed", "Nie można usuwać zadań oczekujących na przetwarzanie lub będących w trakcie przetwarzania."],
  ["Stop or finish active transcription jobs before clearing state", "Przed wyczyszczeniem stanu zakończ aktywną transkrypcję."],
]) guiPolish.set(en, pl);



function guiPolishFallbackError(code) {
  if (/REQUIRED|CONFIRMATION/.test(code)) return "Uzupełnij wymagane dane i potwierdzenia przed ponowieniem operacji. Szczegóły są w komunikacie technicznym.";
  if (/BUSY|ACTIVE/.test(code)) return "Poczekaj na zakończenie aktywnej operacji i spróbuj ponownie. Szczegóły są w komunikacie technicznym.";
  if (/INVALID|MISMATCH|CONFLICT/.test(code)) return "Dane lub zapisany stan wymagają sprawdzenia. Wczytaj aktualne źródło i popraw ustawienia. Szczegóły są w komunikacie technicznym.";
  return "Nie udało się wykonać operacji. Sprawdź komunikat techniczny z dokładną przyczyną i ponów operację po usunięciu problemu.";
}
const guiErrorDiagnostics = new Map();
function clearStaleGuiErrorDiagnostics() {
  for (const [host, details] of guiErrorDiagnostics) {
    if (!host.isConnected || !guiDiagnosticPattern.test(host.textContent.trim())) {
      details.remove(); guiErrorDiagnostics.delete(host);
    }
  }
}
function retainGuiErrorDiagnostic(node, source) {
  const host = node.parentElement;
  if (!host.matches('[role="status"], #review-status, #translation-review-status')) return;
  const coded = guiDiagnosticPattern.test(source.trim());
  let details = guiErrorDiagnostics.get(host);
  if (!coded) { if (details) { details.remove(); guiErrorDiagnostics.delete(host); } return; }
  if (!details) {
    details = document.createElement("details"); details.className = "gui-error-diagnostic";
    const summary = document.createElement("summary"); summary.textContent = "Original technical message";
    details.append(summary, document.createElement("pre")); host.after(details); guiErrorDiagnostics.set(host, details);
  }
  if (details.querySelector("pre").textContent !== source) details.querySelector("pre").textContent = source;
}
guiPolish.set("Original technical message", "Oryginalny komunikat techniczny");

for (const [en, pl] of [
  ["Session file", "Plik sesji"], ["Show fewer occurrences", "Pokaż mniej wystąpień"],
  ["Source tokens", "Tokeny źródła"], ["Target tokens", "Tokeny tłumaczenia"], ["Speaker changes", "Zmiany mówcy"],
  ["The first block in a transcript section has no previous block to merge with.", "Pierwszy fragment sekcji nie ma poprzedniego fragmentu, z którym można go połączyć."],
  ["This saved workspace references unavailable paths. It can be removed or overwritten.", "Ten zapis pracy wskazuje niedostępne ścieżki. Nadal można go usunąć lub zastąpić nowym zapisem."],
]) guiPolish.set(en, pl);

for (const [en, pl] of [
  ["Language selection information", "Informacja o wyborze języka"],
  ["Choosing EN for Polish recordings had sometimes produced readable English text. This is not a guaranteed translation mode; the result still needs review and correction.", "Wybranie EN dla polskiego nagrania czasem dawało sensowny tekst po angielsku. To nie jest gwarantowany tryb tłumaczenia — wynik nadal wymaga sprawdzenia i korekty."],
  ["Confirm that you manually verified the text before saving and preparing for export.", "Zaznacz „Ręcznie sprawdziłem treść…” przed zapisaniem i przygotowaniem do eksportu."],
  ["Confirm that you manually verified the translation before saving and preparing for export.", "Zaznacz potwierdzenie ręcznej weryfikacji tłumaczenia przed zapisaniem i przygotowaniem do eksportu."],
]) guiPolish.set(en, pl);

guiPolish.set("Manual verification confirmed. Save and prepare for export when ready.", "Potwierdzono ręczną weryfikację. Możesz zapisać i przygotować do eksportu.");

for (const [en, pl] of [
  ["Recording audio", "Odsłuch nagrania"],
  ["Audio source", "Źródło dźwięku"],
  ["Reload recording audio", "Wczytaj ponownie dźwięk nagrania"],
  ["Preparing recording audio…", "Przygotowywanie dźwięku nagrania…"],
  ["Go to this fragment", "Przejdź do tego fragmentu"],
  ["Audio ready. Use Go to this fragment to listen while reviewing.", "Dźwięk jest gotowy. Użyj „Przejdź do tego fragmentu”, aby odsłuchać sprawdzany tekst."],
  ["Audio playback is unavailable. Restore the original recording and reload audio.", "Odsłuch jest niedostępny. Przywróć oryginalne nagranie i ponownie wczytaj dźwięk."],
  ["Playing from the nearest known source timestamp; edited text has no exact audio boundary.", "Odsłuch od najbliższego znanego czasu źródła; zmieniony tekst nie ma dokładnej granicy w nagraniu."],
  ["Playing from this fragment's source timestamp.", "Odsłuch od początku tego fragmentu w nagraniu źródłowym."],
  ["Press Play in the recording audio player.", "Naciśnij odtwarzanie w odtwarzaczu nagrania."],
  ["Choose an audio source from the current recording.", "Wybierz źródło dźwięku bieżącego nagrania."],
  ["The recording source differs from its transcription. Restore the original file before playback.", "Plik nagrania różni się od źródła transkrypcji. Przywróć oryginalny plik przed odsłuchem."],
  ["The recording source changed while preparing playback.", "Plik nagrania zmienił się podczas przygotowywania odsłuchu."],
  ["The original recording is unavailable. Restore it at its original location, then reload recording audio. Transcript editing remains available.", "Oryginalne nagranie jest niedostępne. Przywróć je w pierwotnej lokalizacji i ponownie wczytaj dźwięk. Nadal możesz edytować transkrypcję."],
  ["Choose an existing transcript section.", "Wybierz istniejącą sekcję transkrypcji."],
  ["Choose an existing transcript block.", "Wybierz istniejący fragment transkrypcji."],
  ["Transcript section has invalid source anchors.", "Sekcja transkrypcji ma nieprawidłowe odwołania do źródła."],
  ["Choose audio or video files…", "Wybierz pliki audio lub wideo…"],
  ["Add audio or video files…", "Dodaj pliki audio lub wideo…"],
  ["Choose existing audio or video files with the browser's native picker.", "Wybierz pliki audio lub wideo w oknie wyboru plików przeglądarki."],
]) guiPolish.set(en, pl);
guiPolishErrorDescriptions.set("NO_AUDIO_STREAM", "Plik nie ma ścieżki audio. Wybierz nagranie zawierające dźwięk.");
guiPolishErrorDescriptions.set("MULTIPLE_AUDIO_STREAMS", "Plik ma kilka ścieżek audio. Wyeksportuj wybraną ścieżkę do osobnego pliku, a następnie sprawdź go i przetwórz.");

for (const [en, pl] of [
  [
    "Complete episode (mixed audio)",
    "Cały odcinek (wspólny odsłuch)"
  ],
  [
    "Inspecting recording",
    "Sprawdzanie nagrania"
  ],
  [
    "Planning outputs",
    "Planowanie wyników"
  ],
  [
    "Preparing audio",
    "Przygotowywanie dźwięku"
  ],
  [
    "Transcribing",
    "Transkrypcja"
  ],
  [
    "Aligning words",
    "Dopasowywanie czasów słów"
  ],
  [
    "Organizing transcript",
    "Porządkowanie transkrypcji"
  ],
  [
    "Identifying speakers",
    "Rozpoznawanie mówców"
  ],
  [
    "Assigning speakers",
    "Przypisywanie mówców"
  ],
  [
    "Combining tracks",
    "Łączenie ścieżek"
  ],
  [
    "Saving result",
    "Zapisywanie wyniku"
  ],
  [
    "Exporting files",
    "Eksportowanie plików"
  ],
  [
    "Finishing cleanup",
    "Kończenie porządkowania"
  ],
  [
    "Approximate processing progress",
    "Orientacyjny postęp przetwarzania"
  ],
  [
    "Approximate phase progress; percentages within a phase use earlier timings from this machine.",
    "Orientacyjny postęp etapów; procent wewnątrz etapu korzysta z wcześniejszych pomiarów na tym komputerze."
  ],
  [
    "Elapsed",
    "Upłynęło"
  ],
  [
    "ETA",
    "Pozostały czas"
  ],
  [
    "Taking longer than estimated",
    "Trwa dłużej niż przewidywano"
  ],
  [
    "ETA: calibrating on this machine",
    "Pozostały czas: kalibracja na tym komputerze"
  ]
]) guiPolish.set(en, pl);

guiPolish.set("FFmpeg could not mix recording audio", "FFmpeg nie mógł przygotować wspólnego odsłuchu nagrania.");
guiPolish.set("A new mix requires at least two prepared audio files", "Wspólny odsłuch wymaga co najmniej dwóch przygotowanych plików audio.");

for (const [en, pl] of [
  [
    "Episodes",
    "Odcinki"
  ],
  [
    "Files",
    "Pliki"
  ],
  [
    "Skipped",
    "Pominięte"
  ],
  [
    "Auto-detect *",
    "Wykryj automatycznie *"
  ],
  [
    "* Selected processing values: recording metadata does not provide language or speaker count. Auto-detect is a processing request, not a detected value.",
    "* Wybrane ustawienia przetwarzania: metadane nagrania nie podają języka ani liczby mówców. Wykrywanie automatyczne jest żądaniem przetwarzania, a nie rozpoznaną wartością."
  ],
  [
    "Merge with previous block",
    "Połącz z poprzednim blokiem"
  ],
  [
    "Playback speed",
    "Tempo odtwarzania"
  ],
  [
    "Sections make correction easier. Check speaker assignments carefully. Splitting a speaker block here does not determine subtitle line breaks.",
    "Podział na sekcje ułatwia korektę. Najważniejsze jest poprawne przypisanie mówców. Podział bloku mówcy na mniejsze części nie określa podziału napisów."
  ],
  [
    "ASR sentence boundaries appear incomplete. Text may be divided incorrectly; pay extra attention to punctuation and speaker assignments during correction.",
    "ASR mógł niedokładnie rozpoznać granice zdań. Tekst może być podzielony nieprawidłowo; podczas korekty zwróć szczególną uwagę na interpunkcję i przypisanie mówców."
  ],
  [
    "User preferences",
    "Preferencje użytkownika"
  ],
  [
    "Show estimated remaining time (ETA)",
    "Pokaż szacowany pozostały czas (ETA)"
  ],
  [
    "ETA is off by default. Estimates become available after 3 successful transcriptions with comparable language, models and track configuration on this computer. Timing history stays on this computer and is not transferred with a profile.",
    "ETA jest domyślnie wyłączone. Oszacowanie będzie dostępne po 3 udanych transkrypcjach z porównywalnym językiem, modelami i układem ścieżek na tym komputerze. Historia czasów pozostaje na tym komputerze i nie jest przenoszona z profilem."
  ],
  [
    "User profile",
    "Profil użytkownika"
  ],
  [
    "Profile name",
    "Nazwa profilu"
  ],
  [
    "Save profile",
    "Zapisz profil"
  ],
  [
    "Load saved profile",
    "Wczytaj zapisany profil"
  ],
  [
    "Export profile…",
    "Eksportuj profil…"
  ],
  [
    "Import profile…",
    "Importuj profil…"
  ],
  [
    "One JSON file contains preferences, current workflow settings, saved workspace manifests, custom palettes and dictionaries from the selected library and referenced workspaces. Media, transcripts, API keys, permissions and running jobs are excluded. Other workspace catalogs must be selected before saving. Referenced recordings and outputs must be transferred separately.",
    "Jeden plik JSON zawiera preferencje, bieżące ustawienia pracy, zapisy obszarów pracy, własne palety oraz słowniki z wybranej biblioteki i zapisanych obszarów pracy. Nie zawiera mediów, transkrypcji, kluczy API, zgód ani uruchomionych zadań. Inne katalogi obszarów pracy trzeba wybrać przed zapisem. Nagrania i wyniki należy przenieść osobno."
  ],
  [
    "Profile loaded. Open Saved work & cleanup to select a restored workspace. Missing recordings or outputs must be restored before loading that workspace. The active queue and editor are unchanged.",
    "Profil wczytany. W sekcji Zapisana praca i porządkowanie wybierz przywrócony obszar pracy. Brakujące nagrania i wyniki trzeba przywrócić przed jego wczytaniem. Aktywna kolejka i edytor pozostają bez zmian."
  ],
  [
    "Profile saved and exported as one JSON file.",
    "Profil zapisany i wyeksportowany jako jeden plik JSON."
  ],
  [
    "Profile saved on this computer.",
    "Profil zapisany na tym komputerze."
  ],
  [
    "Export dictionary…",
    "Eksportuj słownik…"
  ],
  [
    "Dictionary imported. Original version, hash and provenance preserved.",
    "Słownik zaimportowany. Zachowano oryginalną wersję, skrót i pochodzenie."
  ],
  [
    "Dictionary exported without changing its contents.",
    "Słownik wyeksportowany bez zmiany zawartości."
  ],
  [
    "No user profile has been saved on this computer",
    "Na tym komputerze nie zapisano jeszcze profilu użytkownika"
  ],
  [
    "User profile exceeds the 16 MiB limit",
    "Profil użytkownika przekracza limit 16 MiB"
  ],
  [
    "That dictionary ID already exists with different content; import into another directory or create a new version",
    "Słownik z tym ID ma już inną zawartość. Zaimportuj go do innego katalogu lub utwórz nową wersję."
  ]
]) guiPolish.set(en, pl);
guiPolishErrorDescriptions.set("GUI_BATCH_CHANGED", "Lista plików lub ustawienia zmieniły się podczas planowania. Sprawdź i zaplanuj bieżącą listę ponownie.");
guiPolishErrorDescriptions.set("GUI_PROFILE_INVALID", "Nie udało się zapisać lub wczytać profilu. Sprawdź poprawność pliku, ścieżki i dostępność biblioteki słowników.");
guiPolishErrorDescriptions.set("GUI_DICTIONARY_SELECTION_REQUIRED", "Przed eksportem wybierz słownik z listy.");

for (const [en, pl] of [
  ["Profile API endpoints must not contain credentials", "Adresy API w profilu nie mogą zawierać danych dostępowych. Użyj okna klucza API dla bieżącej sesji."],
  ["User profile contains invalid or unsupported settings", "Profil zawiera nieprawidłowe lub nieobsługiwane ustawienia."],
  ["Dictionary document does not match a supported dictionary format", "Plik nie jest zgodny z obsługiwanym formatem słownika."]
]) guiPolish.set(en, pl);

for (const [en, pl] of [
  ["Auto-detect **", "Wykryj automatycznie **"],
  ["* Recording language: selected processing value; media metadata does not provide it. Auto-detect requests detection during processing.", "* Język nagrania: wybrana wartość, ponieważ metadane pliku jej nie podają. Opcja automatyczna oznacza wykrywanie podczas przetwarzania."],
  ["** Number of speakers: selected processing value because media metadata does not provide it. Auto-detect requests detection during processing.", "** Liczba mówców: wybrana wartość, ponieważ metadane pliku jej nie podają. Opcja automatyczna oznacza wykrywanie podczas przetwarzania."]
]) guiPolish.set(en, pl);

// Package A maintenance and artifact download copy.
for (const [en, pl] of [
  [
    "Cancel task",
    "Anuluj zadanie"
  ],
  [
    "Retry from beginning",
    "Ponów od początku"
  ],
  [
    "Cancellation requested…",
    "Oczekiwanie na anulowanie…"
  ],
  [
    "CANCEL_REQUESTED",
    "OCZEKIWANIE NA ANULOWANIE"
  ],
  [
    "CANCELLED",
    "ANULOWANO"
  ],
  [
    "Cancelled",
    "Anulowane"
  ],
  [
    "Failed",
    "Błąd"
  ],
  [
    "Active",
    "W toku"
  ],
  [
    "Interrupted",
    "Przerwane"
  ],
  [
    "Stage a fresh attempt with the same settings. Source hashes are checked again.",
    "Przygotuj nową próbę z tymi samymi ustawieniami. Pliki wejściowe zostaną ponownie sprawdzone."
  ],
  [
    "Cancellation waits for the current processing stage to return. Final publication cannot be cancelled.",
    "Anulowanie nastąpi po zakończeniu bieżącego etapu przetwarzania. Publikacji końcowej nie można anulować."
  ],
  [
    "Temporary work directories",
    "Katalogi plików tymczasowych"
  ],
  [
    "Only the configured temporary root is inspected. Active jobs, referenced paths, legacy workdirs and unknown artifacts are protected. References cover the current queue and the default and selected workspace catalogs; check other catalogs separately.",
    "Sprawdzany jest tylko skonfigurowany katalog tymczasowy. Aktywne zadania, używane ścieżki, starsze katalogi i nieznane pliki są chronione. Sprawdzane są odwołania w bieżącej kolejce oraz domyślnym i wybranym katalogu obszarów roboczych; pozostałe katalogi sprawdź osobno."
  ],
  [
    "Retention reason",
    "Powód zachowania"
  ],
  [
    "All",
    "Wszystkie"
  ],
  [
    "Successful, retained",
    "Ukończone, zachowane"
  ],
  [
    "Minimum age (days)",
    "Minimalny wiek (dni)"
  ],
  [
    "Refresh temporary inventory",
    "Odśwież listę katalogów tymczasowych"
  ],
  [
    "Preview cleanup",
    "Podgląd usuwania"
  ],
  [
    "Confirm deletion",
    "Potwierdź usunięcie"
  ],
  [
    "Legacy: creation time unknown",
    "Starszy katalog: nieznany czas utworzenia"
  ],
  [
    "Active — protected",
    "Aktywne — chronione"
  ],
  [
    "Referenced — protected",
    "W użyciu — chronione"
  ],
  [
    "Legacy owner unknown — protected",
    "Nieznany właściciel starszego katalogu — chronione"
  ],
  [
    "Unknown artifact — protected",
    "Nieznany plik — chronione"
  ],
  [
    "Unsafe entry — protected",
    "Niebezpieczna ścieżka — chronione"
  ],
  [
    "Select unprotected temporary directories, then preview cleanup.",
    "Wybierz niechronione katalogi tymczasowe, a następnie sprawdź podgląd usuwania."
  ],
  [
    "No temporary work directories match these filters.",
    "Brak katalogów tymczasowych pasujących do filtrów."
  ],
  [
    "Existing export downloads",
    "Pobieranie zapisanych eksportów"
  ],
  [
    "Refresh existing exports",
    "Odśwież zapisane eksporty"
  ],
  [
    "Download the exact published file. Refreshing checks existing artifacts and does not run transcription or create exports.",
    "Pobierz dokładnie zapisany plik. Odświeżanie sprawdza istniejące pliki bez uruchamiania transkrypcji i tworzenia eksportów."
  ],
  [
    "Verified existing exports are ready to download.",
    "Sprawdzone eksporty są gotowe do pobrania."
  ],
  [
    "Some published exports are missing or changed and cannot be downloaded.",
    "Niektórych eksportów brakuje lub zmieniono je; nie można ich pobrać."
  ],
  [
    "No verified exports found for this applied version. Export it first. Legacy exports with a custom palette may require their original settings.",
    "Brak sprawdzonych eksportów tej zapisanej wersji. Najpierw wykonaj eksport. Starsze eksporty z własną paletą mogą wymagać pierwotnych ustawień."
  ],
  [
    "Queue job does not exist",
    "Zadanie nie istnieje w kolejce"
  ],
  [
    "Final publication has started; this job can no longer be cancelled",
    "Rozpoczęła się publikacja końcowa; tego zadania nie można już anulować"
  ],
  [
    "Only waiting or running jobs can be cancelled",
    "Można anulować tylko zadania oczekujące lub przetwarzane"
  ],
  [
    "Only failed or cancelled jobs can be retried",
    "Można ponowić tylko zadania zakończone błędem lub anulowane"
  ],
  [
    "This recording already has an active attempt",
    "To nagranie ma już aktywną próbę przetwarzania"
  ],
  [
    "Select temporary work directories to preview",
    "Wybierz katalogi tymczasowe do podglądu usuwania"
  ],
  [
    "Selected work directory is unavailable or protected",
    "Wybrany katalog jest niedostępny lub chroniony"
  ],
  [
    "Selected work directory became protected",
    "Wybrany katalog został objęty ochroną"
  ],
  [
    "Cleanup preview expired; preview the selection again",
    "Podgląd usuwania wygasł; sprawdź wybrane katalogi ponownie"
  ],
  [
    "A work directory changed after preview; refresh and preview again",
    "Katalog zmienił się od podglądu; odśwież listę i sprawdź podgląd ponownie"
  ],
  [
    "A work directory changed or became protected after preview",
    "Katalog zmienił się lub został objęty ochroną po podglądzie"
  ],
  [
    "Preview and confirm temporary work directory cleanup",
    "Sprawdź podgląd i potwierdź usuwanie katalogów tymczasowych"
  ],
  [
    "older_than_days must not be negative",
    "Minimalny wiek katalogów nie może być ujemny"
  ],
  [
    "Choose an applied manual revision before downloading exports",
    "Wybierz zapisaną ręcznie zweryfikowaną wersję przed pobraniem eksportów"
  ],
  [
    "Only manually verified revision exports can be downloaded",
    "Można pobierać tylko eksporty ręcznie zweryfikowanych wersji"
  ],
  [
    "Choose a verified manual translation of this canonical result",
    "Wybierz ręcznie zweryfikowane tłumaczenie tego wyniku"
  ],
  [
    "Translation revision identity differs from the selected revision",
    "Tłumaczenie odnosi się do innej wersji źródła niż wybrana"
  ],
  [
    "Symbolic-link export paths are not allowed",
    "Ścieżki eksportów z dowiązaniami symbolicznymi są niedozwolone"
  ],
  [
    "Export download registry is invalid",
    "Rejestr pobierania eksportów jest nieprawidłowy"
  ],
  [
    "Published export identity changed; download registration rejected",
    "Tożsamość zapisanego eksportu zmieniła się; odmówiono rejestracji pobierania"
  ],
  [
    "Download is unavailable or changed. Refresh existing exports.",
    "Plik jest niedostępny lub zmieniony. Odśwież zapisane eksporty."
  ],
  [
    "Export download registry is full",
    "Rejestr pobierania eksportów jest pełny"
  ],
  [
    "Export file is not a bounded regular file",
    "Plik eksportu jest zbyt duży lub nie jest zwykłym plikiem"
  ],
  [
    "Export file is too large",
    "Plik eksportu jest zbyt duży"
  ]
]) guiPolish.set(en, pl);

guiPolish.set("Minimum age must be a whole number between 0 and 36500", "Minimalny wiek musi być liczbą całkowitą od 0 do 36500");

guiPolish.set("Current workspace fields are invalid", "Bieżące pola obszaru roboczego są nieprawidłowe");

guiPolish.set("CANCELLATION REQUESTED", "OCZEKIWANIE NA ANULOWANIE");

// Owner package-A acceptance corrections.
for (const [en, pl] of [
  [
    "Retry",
    "Ponów"
  ],
  [
    "ASR completed",
    "ASR ukończony"
  ],
  [
    "Workflow completed",
    "Całe zadanie ukończone"
  ],
  [
    "Next step: transcription",
    "Następny krok: transkrypcja"
  ],
  [
    "Loading",
    "Wczytywanie"
  ],
  [
    "Restoring saved queue and editors…",
    "Przywracanie zapisanej kolejki i edycji…"
  ],
  [
    "Wait until saved work is fully restored. Transcription does not start automatically.",
    "Poczekaj na pełne przywrócenie pracy. Transkrypcja nie uruchomi się automatycznie."
  ],
  [
    "Selected for planning",
    "Wybrano do planowania"
  ],
  [
    "Media copied locally. Plan processing, review and confirm the plan, then start the queue. Copies become durable only when staged.",
    "Pliki skopiowano lokalnie. Zaplanuj przetwarzanie, sprawdź i potwierdź plan, a następnie uruchom kolejkę. Kopie zostają zachowane po dodaniu do kolejki."
  ],
  [
    "Only the configured temporary root is inspected. Active jobs, referenced paths, legacy workdirs and unknown artifacts are protected. Durable media copies are separate; use Managed source copies to remove unreferenced sources. References cover the current queue and the default and selected workspace catalogs; check other catalogs separately.",
    "Sprawdzany jest tylko skonfigurowany katalog tymczasowy. Aktywne zadania, używane ścieżki, starsze katalogi i nieznane pliki są chronione. Trwałe kopie nagrań są osobne; nieużywane kopie usuwa się w sekcji Zarządzane kopie plików źródłowych. Sprawdzane są odwołania w bieżącej kolejce oraz domyślnym i wybranym katalogu obszarów roboczych; pozostałe katalogi sprawdź osobno."
  ],
  [
    "Saved work is already being restored",
    "Trwa już przywracanie zapisanej pracy"
  ],
  [
    "Saved-work restore identity is invalid",
    "Identyfikator przywracania pracy jest nieprawidłowy"
  ],
  [
    "Saved file reference is invalid",
    "Zapisana ścieżka pliku jest nieprawidłowa"
  ],
  [
    "Saved file reference must not be a directory",
    "Zapisana ścieżka pliku nie może wskazywać katalogu"
  ]
]) guiPolish.set(en, pl);

guiPolish.set("Saving current work…", "Zapisywanie bieżącej pracy…");
guiPolish.set("Restoring saved work…", "Przywracanie zapisanej pracy…");

guiPolish.set("Refreshing temporary inventory…", "Odświeżanie listy katalogów tymczasowych…");

// B8a provider errors are human-facing; diagnostic codes and technical JSON remain original.
for (const [en,pl] of [["OpenRouter ASR refused a redirect; audio and key were not forwarded", "ASR OpenRouter odrzuciło przekierowanie; audio i klucz nie zostały przekazane dalej."], ["OpenRouter ASR response exceeds the safe size limit", "Odpowiedź ASR OpenRouter przekracza dozwolony rozmiar."], ["OpenRouter ASR returned an invalid response object", "ASR OpenRouter zwróciło nieprawidłowy format odpowiedzi."], ["OpenRouter ASR request failed or returned unreadable JSON; no automatic retry was made", "Żądanie ASR OpenRouter nie powiodło się lub zwróciło nieczytelny JSON; nie wykonano automatycznego ponowienia."], ["OpenRouter ASR returned invalid numeric data", "ASR OpenRouter zwróciło nieprawidłowe dane liczbowe."], ["OpenRouter ASR pricing is unavailable; no audio was sent", "Cennik ASR OpenRouter jest niedostępny; audio nie zostało wysłane."], ["OpenRouter ASR returned no word timestamps; this model/endpoint cannot complete the subtitle workflow", "ASR OpenRouter nie zwróciło czasów słów; ten model lub punkt końcowy nie pozwala przygotować napisów."], ["OpenRouter ASR must identify Polish or English for this workflow", "ASR OpenRouter musi rozpoznać język polski lub angielski dla tego workflow."], ["OpenRouter ASR returned invalid word timing data", "ASR OpenRouter zwróciło nieprawidłowe czasy słów."], ["OpenRouter ASR returned an empty timed word", "ASR OpenRouter zwróciło pusty tekst słowa z czasem."], ["OpenRouter ASR returned out-of-range or unordered word timestamps", "ASR OpenRouter zwróciło czasy słów poza zakresem lub w niewłaściwej kolejności."], ["OpenRouter ASR returned invalid speaker identity", "ASR OpenRouter zwróciło nieprawidłowy identyfikator mówcy."], ["OpenRouter API key is missing; set the shared provider key", "Brak klucza API OpenRouter; ustaw wspólny klucz dostawcy."], ["Cloud Whisper needs one speaker or separate speaker tracks; choose Scribe/MAI for mixed-speaker diarization", "Whisper w chmurze wymaga jednego mówcy lub osobnych ścieżek mówców; dla miksu wielu mówców wybierz Scribe lub MAI."], ["Cloud ASR cost estimate exceeds the remaining job budget; no further audio was sent", "Szacowany koszt ASR w chmurze przekracza pozostały budżet zadania; dalsze audio nie zostało wysłane."], ["Mixed-speaker cloud audio exceeds the single-request limit; use separate synchronized speaker tracks or local ASR", "Zmiksowane audio wielu mówców przekracza limit jednego żądania; użyj osobnych zsynchronizowanych ścieżek lub lokalnego ASR."], ["Cloud ASR job budget exhausted; no further audio was sent", "Budżet zadania ASR w chmurze został wyczerpany; dalsze audio nie zostało wysłane."], ["OpenRouter reported charges above the job budget; no further request will be made", "OpenRouter zgłosił opłaty przekraczające budżet zadania; kolejne żądanie nie zostanie wysłane."], ["OpenRouter ASR omitted speaker labels; choose a diarization-capable model or separate speaker tracks", "ASR OpenRouter nie zwróciło oznaczeń mówców; wybierz model z diarizacją lub osobne ścieżki mówców."], ["Cloud ASR detected different languages across chunks; select the recording language explicitly", "ASR w chmurze rozpoznało różne języki we fragmentach; wybierz język nagrania zamiast automatycznego rozpoznawania."], ["Cloud ASR timing state is unavailable; restart this job", "Stan czasów ASR w chmurze jest niedostępny; ponów zadanie."], ["Explicit cloud ASR upload and billing consent is required", "Wymagana jest jawna zgoda na wysłanie audio do ASR w chmurze i płatne użycie API."]]) guiPolish.set(en,pl);

guiPolishErrorDescriptions.set("MULTIPLE_AUDIO_STREAMS", "Plik ma kilka ścieżek audio. Wybierz strumień w sekcji Strumienie audio i ID nagrania, a następnie ponownie zaplanuj przetwarzanie.");

for (const [en,pl] of [
  ["Some cloud chunks could not be matched to earlier speakers. Check and correct speaker assignments across sections.", "Nie udało się powiązać mówców w niektórych fragmentach ASR w chmurze. Sprawdź i popraw przypisanie mówców między sekcjami."],
  ["Speaker identities across cloud chunks require manual review; unmatched labels were kept separate.", "Przypisanie mówców między częściami ASR w chmurze wymaga ręcznej weryfikacji; niepewne oznaczenia pozostawiono oddzielnie."],
  ["Cloud ASR audio format cannot fit within the request size limit", "Format audio ASR w chmurze nie mieści się w limicie rozmiaru żądania."],
  ["Cloud ASR request exceeds the upload size limit; no audio was sent", "Żądanie ASR w chmurze przekracza limit rozmiaru; audio nie zostało wysłane."]
]) guiPolish.set(en,pl);

// Owner native-Windows feedback: single selection flow and explicit read-only cloud checks.
for(const [en,pl] of [
  ["Local GPU (default)","Lokalne GPU (domyślne)"],
  ["Add audio","Dodaj audio"],
  ["Choose audio, video or saved canonical result JSON files.","Wybierz pliki audio, wideo lub zapisane wyniki canonical JSON."],
  ["Saved results added to review queues.","Zapisane wyniki dodano do kolejek weryfikacji."],
  ["Choose a shared output directory to add the selected saved results.","Wybierz wspólny katalog wyników, aby dodać wybrane zapisane wyniki."],
  ["Multiple audio streams found. Choose the stream to transcribe.","Plik zawiera kilka strumieni audio. Wybierz strumień do transkrypcji."],
  ["Recording ID (distinct for same-name recordings)","ID nagrania (różne dla nagrań o tej samej nazwie)"],
  ["Check key and OpenRouter connection","Sprawdź klucz i połączenie z OpenRouter"],
  ["Refresh models and estimate cost","Odśwież modele i oszacuj koszt"],
  ["Checking OpenRouter key and connection…","Sprawdzanie klucza i połączenia z OpenRouter…"],
  ["OpenRouter key and connection are ready. No audio was uploaded.","Klucz i połączenie z OpenRouter działają. Nie wysłano audio."],
  ["Refreshing OpenRouter models and prices…","Odświeżanie modeli i cen OpenRouter…"],
  ["Refresh models to see current hourly prices and an estimate for pending recordings.","Odśwież modele, aby zobaczyć aktualne ceny za godzinę audio i szacowany koszt oczekujących nagrań."],
  ["Recordings or settings changed. Refresh the cost estimate.","Nagrania lub ustawienia uległy zmianie. Odśwież oszacowanie kosztu."],
  ["Availability","Dostępność"], ["Available","Dostępny"], ["Unavailable","Niedostępny"],
  ["USD / audio hour","USD / godzinę audio"], ["Estimated cost (USD)","Szacowany koszt (USD)"], ["Price unavailable","Cena niedostępna"],
  ["Checks and price refresh do not upload audio. Estimates use current endpoint prices, source duration and chunk overlap; stereo processing may cost more. Final billing can differ. An internal safety guard is calculated before upload; it is not a provider billing cap.","Sprawdzanie klucza i odświeżanie cen nie wysyłają audio. Szacunki uwzględniają aktualne ceny dostawców, długość źródeł i nakładanie się fragmentów; przetwarzanie stereo może kosztować więcej. Końcowe rozliczenie może się różnić. Wewnętrzne zabezpieczenie kosztu jest obliczane przed wysłaniem; nie jest blokadą rozliczeń po stronie dostawcy."],
  ["I agree to upload the staged cloud audio to OpenRouter and its model provider, with paid API usage. This consent is not saved.","Zgadzam się na wysłanie audio z zadań chmurowych do OpenRouter i dostawcy modelu oraz płatne użycie API. Zgoda nie jest zapisywana."],
  ["Set the shared OpenRouter key before checking the connection","Ustaw wspólny klucz OpenRouter przed sprawdzeniem połączenia."],
  ["OpenRouter key check returned an invalid response","Sprawdzenie klucza OpenRouter zwróciło nieprawidłową odpowiedź."],
  ["OpenRouter model list is unavailable","Lista modeli OpenRouter jest niedostępna."],
  ["Choose an audio stream before estimating cloud ASR","Wybierz strumień audio przed oszacowaniem kosztu ASR w chmurze."],
  ["Recording duration is unavailable for the ASR estimate","Nie można odczytać długości nagrania do oszacowania kosztu ASR."],
  ["ASR estimate expects up to 50 recordings","Można oszacować koszt najwyżej 50 nagrań naraz."],
  ["ASR estimate recording is invalid","Nieprawidłowe nagranie do oszacowania kosztu ASR."],
  ["ASR estimate sources are invalid","Nieprawidłowe źródła do oszacowania kosztu ASR."],
  ["ASR estimate stream selection is invalid","Nieprawidłowy wybór strumienia do oszacowania kosztu ASR."],
  ["Estimated cloud ASR workload exceeds the internal safety ceiling; use a smaller batch","Szacowany koszt ASR w chmurze przekracza wewnętrzny pułap bezpieczeństwa; wybierz krótsze nagrania."],
  ["Transcription failed unexpectedly. Open failure technical details to identify the failed operation.","Transkrypcja nie powiodła się. Otwórz szczegóły techniczne błędu, aby ustalić, która operacja się nie udała."],
  ["Transcription failed unexpectedly. Use Test local dependencies and inspect retained job state.","Transkrypcja nie powiodła się. Otwórz szczegóły techniczne błędu i sprawdź zachowany stan zadania."]
])guiPolish.set(en,pl);
guiPolishErrorDescriptions.set("MULTIPLE_AUDIO_STREAMS","Plik ma kilka strumieni audio. Wybierz strumień pod nagraniem, a następnie ponownie zaplanuj przetwarzanie.");

// Native workflow acceptance follow-up; final EN–PL terminology approval stays separate.
for(const [en,pl] of [
  ["Add files","Dodaj pliki"], ["process","przetwórz"],
  ["There is no earlier block in this recording.", "To pierwszy blok tego nagrania."],
  ["The speakers differ. Assign the joined text to the previous speaker?", "Bloki mają różnych mówców. Przypisać połączony tekst poprzedniemu mówcy?"],
  ["OpenRouter checks and authorized jobs use the saved key when no session or environment key is available. Clearing the session disables automatic use until you activate a key or restart.", "Sprawdzenie połączenia i zatwierdzone zadania OpenRouter korzystają z zapisanego klucza, gdy nie ma klucza sesji ani zmiennej środowiskowej. Wyczyszczenie sesji wyłącza automatyczne użycie do aktywacji klucza lub restartu."],
  ["Enter a session key or choose Use saved key.", "Wprowadź klucz sesji lub wybierz Użyj zapisanego klucza."],
  ["The active key changed. Try again.", "Aktywny klucz się zmienił. Spróbuj ponownie."],
  ["Selected:", "Wybrano:"],
  ["Review the processing plan before adding these jobs to the queue.","Sprawdź plan przetwarzania przed dodaniem zadań do kolejki."],
  ["Drop recordings or saved results here, or click to choose files.","Upuść tu nagrania lub zapisane wyniki albo kliknij, aby wybrać pliki."],
  ["Could not select the files. Try Add files again.","Nie udało się wybrać plików. Spróbuj ponownie użyć przycisku Dodaj pliki."],
  ["Automatically","automatycznie"], ["Automatically **","automatycznie **"],
  ["Close window","Zamknij okno"], ["Check API key","Sprawdź klucz API"],
  ["Refresh and estimate cost","Odśwież i oszacuj koszt"],
  ["Download a file. Exports are also saved in the selected destination folder.","Pobierz plik. Eksporty są także zapisane w wybranym folderze docelowym."],
  ["Refreshing checks whether exports already exist in the selected directory.","Odświeżanie sprawdza czy w wybranym katalogu już istnieją eksporty."],
  ["Translations are saved in the exports folder.","Tłumaczenia są zapisane w folderze exports."],
  ["OpenRouter key is active for this session.", "Klucz OpenRouter jest aktywny w tej sesji."],
  ["OpenRouter API key is missing; enter it or load a previously saved key","Brak klucza API OpenRouter; wprowadź lub wczytaj wcześniej zapisany klucz."],
  ["OpenRouter API key is missing; set the shared provider key","Brak klucza API OpenRouter; wprowadź lub wczytaj wcześniej zapisany klucz."],
  ["Set the shared OpenRouter key before checking the connection","Brak klucza API OpenRouter; wprowadź lub wczytaj wcześniej zapisany klucz."],
  ["Confirm audio upload and paid API usage before starting cloud ASR.","Zaznacz zgodę na wysłanie audio i płatne użycie API przed uruchomieniem ASR w chmurze."],
  ["Confirm the API disclosure and manual review requirements before generating a candidate.","Zaznacz potwierdzenie zasad użycia API i wymaganej ręcznej weryfikacji przed wygenerowaniem propozycji."],
  ["Consent confirmed. Continue with the selected action.","Zgoda potwierdzona. Możesz kontynuować wybrane działanie."],
  ["I agree to upload the staged cloud audio to OpenRouter and its model provider, with paid API usage. This consent is not permanently saved.","Zgadzam się na wysłanie audio z zadań chmurowych do OpenRouter i dostawcy modelu oraz płatne użycie API. Zgoda nie jest trwale zapisywana."],
  ["Cloud ASR failed. Check the shared key, credits, selected model, timed-word support and current cost estimate; retry explicitly.","ASR w chmurze nie powiodło się. Sprawdź wspólny klucz, środki, wybrany model, obsługę czasów słów i aktualne oszacowanie kosztu; ponów ręcznie."]
])guiPolish.set(en,pl);

guiPolish.set("Next step: translation review","Następny krok: weryfikacja tłumaczenia");
guiPolish.set("Cloud ASR failed. Check the shared key, credits, selected model, timed-word support and job cost limit; retry explicitly.","ASR w chmurze nie powiodło się. Sprawdź wspólny klucz, środki, wybrany model, obsługę czasów słów i aktualne oszacowanie kosztu; ponów ręcznie.");

// Restored-work and wide-screen follow-up.
for(const [en,pl] of [
  ["Output directory","Katalog wyników"],
  ["Key checks and price refresh do not upload audio. Estimates use current prices and source duration. Final billing can differ. Estimating does not incur provider charges.","Sprawdzanie klucza i odświeżanie cen nie wysyłają audio. Oszacowanie uwzględnia aktualne ceny i długość źródeł. Końcowe rozliczenie może się różnić. Oszacowanie nie powoduje naliczeń po stronie dostawcy."],
  ["Whisper models need one speaker per track. Scribe and MAI handle mixed-speaker audio better.","Modele Whisper wymagają jednego mówcy na ścieżce. Zmiksowane audio wielu mówców lepiej obsługują Scribe i MAI."],
  ["Choose a directory for saved-work files and backups. Leave blank to use the managed workstate folder.","Wybierz katalog dla plików zapisu obszaru pracy i kopii zapasowych. Puste pole oznacza zapis w folderze workstate."],
  ["Choose an output directory or a saved-work directory before saving.","Przed zapisem wybierz katalog wyników lub katalog zapisów pracy."],
  ["Cloud queue changed; review it and select upload consent again","Kolejka chmurowa uległa zmianie. Sprawdź ją i ponownie zaznacz zgodę na wysłanie audio."],
  ["Select fresh cloud audio upload and paid-usage consent before starting","Przed uruchomieniem ponownie zaznacz zgodę na wysłanie audio do chmury i płatne użycie API."],
  ["Cloud queue selection is invalid","Wybór zadań chmurowych jest nieprawidłowy."]
])guiPolish.set(en,pl);

// Pending-media and recovery feedback.
for(const [en,pl] of [
  ["Saved work file:","Plik zapisu pracy:"],
  ["These files are already in the list.","Te pliki są już na liście."],
  ["Workspace pending media selection is invalid","Lista oczekujących plików w zapisie pracy jest nieprawidłowa."],
  ["A pending source changed since this workspace was saved","Plik oczekujący na przetwarzanie zmienił się od zapisu obszaru pracy."],
  ["A pending source changed while preserving it","Plik oczekujący na przetwarzanie zmienił się podczas zachowywania kopii."],
  ["Choose an output directory before saving pending media","Wybierz katalog wyników przed zapisaniem oczekujących plików."],
  ["No word-timing-capable OpenRouter endpoint is available for this model","Brak dostępnego dostawcy OpenRouter z obsługą czasów słów dla tego modelu."],
  ["OpenRouter returned a provider error response; no automatic retry was made","OpenRouter zwrócił błąd dostawcy; nie wykonano automatycznej ponownej próby."],
  ["Saved job state is too large","Zapis stanu zadania jest zbyt duży."],
  ["Retained transcription failure","Zachowany błąd transkrypcji"]
])guiPolish.set(en,pl);

// Short credential actions and pre-start key feedback.
for(const [en,pl] of [
  ["Set session only","Ustaw tylko na sesję"],
  ["Save key","Zapisz klucz"],
  ["Use saved key","Użyj zapisanego klucza"],
  ["Remove saved key","Usuń zapisany klucz"],
  ["OpenRouter key check failed before queue start. Check the key and connection; no audio was sent.","Sprawdzenie klucza OpenRouter przed uruchomieniem kolejki nie powiodło się. Sprawdź klucz i połączenie; nie wysłano audio."],
  ["OpenRouter key changed during the start check; check it again before starting","Klucz OpenRouter zmienił się podczas sprawdzania. Sprawdź go ponownie przed uruchomieniem."],
  ["Saved workspace has duplicate identity files","Istnieją różne pliki zapisu z tym samym ID obszaru pracy."],
  ["Saved workspace identity does not match its file","ID zapisu pracy nie odpowiada jego plikowi."],
  ["Saved workspace must not be a symbolic link","Zapis pracy nie może być dowiązaniem symbolicznym."],
  ["Saved state must not be a symbolic link","Plik zapisanego stanu nie może być dowiązaniem symbolicznym."]
])guiPolish.set(en,pl);

// Final save-name and key-dialog wording for owner terminology review.
guiPolish.set("A workspace with this name already exists; try a different name", "Taki zapis już istnieje, spróbuj innej nazwy");
guiPolish.set("Key and connection are ready.\nNo audio was uploaded.", "Klucz i połączenie działają.\nNie wysłano audio.");
guiPolishErrorDescriptions.set("GUI_WORKSPACE_NAME_EXISTS", "Taki zapis już istnieje, spróbuj innej nazwy");

// Owner-reviewed copy; stable IDs and original/applied text are in docs/ui-language.
for (const [en, pl] of [
  [
    "This saved workspace references unavailable paths. It can be removed or overwritten.",
    "Ten zapis pracy wskazuje niedostępne ścieżki. Można go usunąć lub zastąpić."
  ],
  [
    "This saved workspace references unavailable paths. It can still be removed or overwritten.",
    "Ten zapis pracy wskazuje niedostępne ścieżki. Można go usunąć lub zastąpić."
  ],
  [
    "GUI_WORKSPACE_REVIEW_SAVE_FAILED: The open translation draft could not be saved.",
    "GUI_WORKSPACE_REVIEW_SAVE_FAILED: Nie udało się zapisać otwartego szkicu."
  ],
  [
    "Legend:",
    "Opis:"
  ],
  [
    "Auto-save active. The next check runs within 60 seconds.",
    "Autozapis aktywny. Kolejne sprawdzenie nastąpi w ciągu 60 sekund."
  ],
  [
    "Auto-save active. The next change-sensitive check runs within 60 seconds.",
    "Autozapis aktywny. Kolejne sprawdzenie nastąpi w ciągu 60 sekund."
  ],
  [
    "Auto-save checked: no tracked changes to save.",
    "Sprawdzono autozapis: brak zmian do zapisania."
  ],
  [
    "Auto-save checked: no tracked workflow-field changes to save.",
    "Sprawdzono autozapis: brak zmian do zapisania."
  ],
  [
    "Choose one canonical result to reopen its optional correction stage. Selection lasts only for this page and does not start provider work.",
    "Wybierz wynik kanoniczny, aby otworzyć opcjonalną korektę. Zaznaczenie obowiązuje tylko na tej stronie i nie uruchamia dostawcy."
  ],
  [
    "Open one recording's saved review or prepare its own editable review. This never changes another recording's draft.",
    "Otwórz zapisaną weryfikację nagrania lub przygotuj jego szkic. Nie zmienia to szkicu innych nagrań."
  ],
  [
    "Choose one verified source to reopen its optional translation stage. Selection lasts only for this page and does not start provider work.",
    "Wybierz źródło, aby otworzyć opcjonalne tłumaczenie. Zaznaczenie obowiązuje tylko na tej stronie i nie uruchamia dostawcy."
  ],
  [
    "Completed canonical transcription loaded; configure optional correction before generating a candidate.",
    "Wczytano ukończoną transkrypcję. Skonfiguruj opcjonalną korektę przed wygenerowaniem szkicu."
  ],
  [
    "Next step: translation review",
    "Następny krok: korekta tłumaczenia"
  ],
  [
    "Completed",
    "Ukończone"
  ],
  [
    "Next step: manual review",
    "Następny krok: ręczna korekta"
  ],
  [
    "Workflow completed",
    "Zadanie ukończone"
  ],
  [
    "No completed canonical results are available in this GUI queue yet.",
    "W tej kolejce nie ma jeszcze podstawowych wyników."
  ],
  [
    "Only the configured temporary root is inspected. Active jobs, referenced paths, legacy workdirs and unknown artifacts are protected. Durable media copies are separate; use Managed source copies to remove unreferenced sources. References cover the current queue and the default and selected workspace catalogs; check other catalogs separately.",
    "Sprawdzany jest tylko skonfigurowany katalog tymczasowy. Aktywne zadania, używane ścieżki, starsze katalogi i nieznane pliki są chronione. Trwałe kopie nagrań są osobne; nieużywane kopie usuwa się w sekcji \"Zarządzane kopie plików źródłowych\". Sprawdzane są odwołania w bieżącej kolejce oraz domyślnym i wybranym katalogu obszarów roboczych; pozostałe katalogi sprawdź osobno."
  ],
  [
    "No verified exports found for this applied version. Export it first. Legacy exports with a custom palette may require their original settings.",
    "Brak sprawdzonych eksportów tej zapisanej wersji. Najpierw wykonaj eksport. Starsze eksporty z własną paletą kolorów mogą wymagać wcześniejszych ustawień."
  ],
  [
    "This restores locked TorchCodec and pyannote packages. If compatible FFmpeg libraries are missing, it downloads and builds private FFmpeg 7 audio libraries. Internet access and build tools are needed; missing tools are listed with their install command. System FFmpeg and model caches are preserved.",
    "Przywraca przypięte wersje TorchCodec i pyannote. Jeśli brakuje zgodnych bibliotek FFmpeg, pobiera i kompiluje prywatne biblioteki audio FFmpeg 7. Wymaga dostępu do sieci i narzędzi; brakujące narzędzia są wypisane wraz z komendą ich instalacji. Zachowuje systemowy FFmpeg i pamięć podręczną modeli."
  ],
  [
    "Test the environment to enable Doctor and dependency repair. These tools are optional maintenance actions.",
    "Przetestuj środowisko, aby włączyć doctor i naprawę zależności. To opcjonalne narzędzia naprawy."
  ],
  [
    "Testing local dependencies… This can take a minute. No models are downloaded.",
    "Testowanie lokalnych zależności… Może to potrwać. Modele nie są pobierane."
  ],
  [
    "Native Windows setup and repair instructions",
    "Instrukcje konfiguracji i naprawy instalacji na Windows"
  ],
  [
    "Clear EWP browser state and reload? This removes browser-stored paths, active review pointers, and display choices. It does not delete saved reviews, revisions, exports, dictionaries, queued server jobs, or any other files on disk. Unsaved changes will be lost.",
    "Wyczyścić stan EWP w przeglądarce i odświeżyć stronę? Usunięte zostaną zapamiętane ścieżki, otwarte przeglądy i ustawienia wyświetlania. Zapisane szkice, eksporty, słowniki, zadania serwera i pliki na dysku pozostaną bez zmian. Niezapisane zmiany zostaną utracone."
  ],
  [
    "Clear EWP browser state and reload? This removes browser-stored paths, active review pointers, and display choices. It does not delete saved reviews, revisions, exports, dictionaries, queued server jobs, or any other files on disk. Unsaved editor changes will be lost.",
    "Wyczyścić stan EWP w przeglądarce i odświeżyć stronę? Usunięte zostaną zapamiętane ścieżki, otwarte przeglądy i ustawienia wyświetlania. Zapisane szkice, eksporty, słowniki, zadania serwera i pliki na dysku pozostaną bez zmian. Niezapisane zmiany zostaną utracone."
  ],
  [
    "Transcription failed.",
    "Transkrypcja nie powiodła się."
  ],
  [
    "* Recording language: selected processing value; media metadata does not provide it. Auto-detect requests detection during processing.",
    "* Język nagrania: wartość z listy; metadane pliku jej nie podają. Opcja automatyczna oznacza wykrywanie podczas przetwarzania."
  ],
  [
    "* Recording language: selected processing value because media metadata does not provide it. Auto-detect requests detection during processing.",
    "* Język nagrania: wartość z listy; metadane pliku jej nie podają. Opcja automatyczna oznacza wykrywanie podczas przetwarzania."
  ],
  [
    "All completed queue outputs have verified translated exports or an explicitly skipped translation. Return to the transcription queue.",
    "Wszystkie zakończone wyniki z kolejki mają zatwierdzone eksporty tłumaczeń bądź pominięte tłumaczenia. Wróć do kolejki transkrypcji."
  ],
  [
    "Return to the transcription queue to continue the next output.",
    "Wróć do kolejki transkrypcji, aby przejść do kolejnego wyniku."
  ],
  [
    "Inspection",
    "Przegląd"
  ],
  [
    "The local service returned no result.",
    "Lokalna usługa nie zwróciła wyniku."
  ],
  [
    "** Number of speakers: selected processing value because media metadata does not provide it. Auto-detect requests detection during processing.",
    "** Liczba mówców: wartość z listy; metadane pliku jej nie podają. Opcja automatyczna oznacza wykrywanie podczas przetwarzania."
  ],
  [
    "Confirm audio upload and paid API usage before starting cloud ASR.",
    "Zaznacz zgodę na wysłanie audio i użycie płatnego API przed uruchomieniem ASR w chmurze."
  ],
  [
    "GUI_CORRECTION_OUTPUT_ROOT_REQUIRED: Choose a correction output root before skipping correction.",
    "GUI_CORRECTION_OUTPUT_ROOT_REQUIRED: Wybierz katalog wyników przed pominięciem korekty."
  ],
  [
    "LLM-assisted correction skipped; this output is now ready for manual review.",
    "Pominięto korektę z LLM. Tekst jest gotowy do ręcznego sprawdzenia."
  ],
  [
    "LLM-assisted correction skipped; this output is now open in manual review.",
    "Pominięto korektę z LLM. Tekst jest gotowy do ręcznego sprawdzenia."
  ],
  [
    "Model ID",
    "ID modelu"
  ],
  [
    "Manual model ID",
    "ID modelu"
  ],
  [
    "This makes an external request to the selected provider to read current model availability and listed input/output prices. It does not send transcript text and never runs automatically.",
    "Ta czynność wysyła zapytanie do wybranego dostawcy o dostępne modele i ceny wejścia/wyjścia. Nie wysyła transkrypcji i nie uruchamia się automatycznie."
  ],
  [
    "Set a key for the active process or save it on local server. The key is shared with browsers connected to that process, but is never written to project files, saved workspaces, or browser storage.",
    "Ustaw klucz dla bieżącej pracy lub zapisz klucz na lokalnym serwerze. Klucz jest dostępny dla przeglądarek połączonych z tym procesem, ale nie trafia do plików projektu, zapisów pracy ani pamięci przeglądarki."
  ],
  [
    "Use the server environment or set a key for the active GUI server process. The key is shared with browsers connected to that process, but is never written to project files, saved workspaces, or browser storage.",
    "Ustaw klucz dla bieżącej pracy lub zapisz klucz na lokalnym serwerze. Klucz jest dostępny dla przeglądarek połączonych z tym procesem, ale nie trafia do plików projektu, zapisów pracy ani pamięci przeglądarki."
  ],
  [
    "The key is saved only to this local server. Session-only keys are erased when server stops. You can explicitly save a key in the OS credential store and use it after a restart. ASR, correction and translation share this key; profiles and browser storage never contain it.",
    "Klucz trafia wyłącznie do tego lokalnego serwera. Klucz sesji znika po zatrzymaniu serwera. Możesz zapisać klucz w magazynie systemowym i użyć go po restarcie. ASR, korekta i tłumaczenia korzystają z tego samego klucza; profile i pamięć przeglądarki go nie zapisują."
  ],
  [
    "The key is sent only to this loopback server. Session-only keys are erased when it stops. You can explicitly save a key in the OS credential store and use it after a restart. ASR, correction and translation share this key; profiles and browser storage never contain it.",
    "Klucz trafia wyłącznie do tego lokalnego serwera. Klucz sesji znika po zatrzymaniu serwera. Możesz zapisać klucz w magazynie systemowym i użyć go po restarcie. ASR, korekta i tłumaczenia korzystają z tego samego klucza; profile i pamięć przeglądarki go nie zapisują."
  ],
  [
    "Treat API keys as secrets. Use a dedicated key with a low spending limit. Our testing on LLM correction of 20 podcast episodes used substantially less than a $2 limit.",
    "Traktuj klucze API jak hasła. Używaj klucza z niskim limitem wydatków. Nasze testy korekty LLM 20 odcinków podkastu użyły znacznie poniżej limitu $2."
  ],
  [
    "Treat API keys as secrets. Use a dedicated key with a low spending limit; the project's 20-episode testing used substantially less than a USD $2 limit.",
    "Traktuj klucze API jak hasła. Używaj klucza z niskim limitem wydatków. Nasze testy korekty LLM 20 odcinków podkastu użyły znacznie poniżej limitu $2."
  ],
  [
    "One OpenRouter key is available for ASR, correction and translation on this server. Session memory is cleared on exit; an explicitly saved OS entry remains until removed.",
    "Na serwerze jest dostępny jeden klucz OpenRouter do ASR, korekty i tłumaczeń. Pamięć sesji jest czyszczona po zakończeniu; zapisany klucz systemowy pozostaje dostępny do momentu ręcznego usunięcia."
  ],
  [
    "Checking…",
    "Sprawdzanie…"
  ],
  [
    "Listed input",
    "Lista wejść"
  ],
  [
    "Listed output",
    "Lista wyników"
  ],
  [
    "Changes",
    "Zmiany"
  ],
  [
    "GUI_TRANSLATION_OUTPUT_REQUIRED: Choose a translation output root before starting manual translation.",
    "GUI_TRANSLATION_OUTPUT_REQUIRED: Wybierz katalog wyników przed rozpoczęciem ręcznego tłumaczenia."
  ],
  [
    "Direction",
    "Kierunek"
  ],
  [
    "Units",
    "Jednostki"
  ],
  [
    "Non-final translation candidate generated; semantic manual review is required.",
    "Wygenerowano propozycję tłumaczenia. Wymaga ręcznej weryfikacji."
  ],
  [
    "Saved review restored; preview is required again",
    "Przywrócono tekst; zatwierdź go ponownie"
  ],
  [
    "Revision file",
    "Plik przeglądu"
  ],
  [
    "Review check",
    "Sprawdzenie korekty"
  ],
  [
    "Planned revision",
    "Planowany przegląd"
  ],
  [
    "Revision tokens",
    "Tokeny przeglądu"
  ],
  [
    "Immutable revision written",
    "Zapisano niezmienną wersję"
  ],
  [
    "Candidates",
    "Propozycje"
  ],
  [
    "Pending",
    "Oczekujące"
  ],
  [
    "confirmation is required",
    "Wymagane jest potwierdzenie"
  ],
  [
    "Choose a server-visible folder; no folder contents are uploaded.",
    "Wybierz katalog dostępny dla serwera. Zawartość katalogu nie jest przesyłana."
  ],
  [
    "Ask this deployment's operating system for a server-visible folder; no folder contents are uploaded.",
    "Wybierz katalog dostępny dla serwera. Zawartość katalogu nie jest przesyłana."
  ],
  [
    "Choose 1–6 speakers when known. Speaker attribution usually becomes less accurate as the number of speakers increases. You can add more speakers during verification later.",
    "Wybierz 1–6 mówców, jeśli znasz ich liczbę. Większa liczba mówców zwykle utrudnia poprawne przypisanie. Później można dodać kolejnych mówców podczas ręcznej weryfikacji."
  ],
  [
    "Choose 1–6 speakers when known. Speaker attribution usually becomes less accurate as the number of speakers increases.",
    "Wybierz 1–6 mówców, jeśli znasz ich liczbę. Większa liczba mówców zwykle utrudnia poprawne przypisanie. Później można dodać kolejnych mówców podczas ręcznej weryfikacji."
  ],
  [
    "Automatically replace the active saved workspace every 60 seconds when changes occur.",
    "Automatycznie zastępuj aktywny zapis pracy co 60 sekund, gdy pojawią się zmiany."
  ],
  [
    "Automatically replace the active saved workspace every 60 seconds when its non-secret fields or queue change.",
    "Automatycznie zastępuj aktywny zapis pracy co 60 sekund, gdy pojawią się zmiany."
  ],
  [
    "Save or restore workflow fields and durable queue sources across browsers and program restarts. Saving current work state first saves dirty review drafts in the chosen output folder; the workspace JSON does not embed transcript text, API keys, or confirmations.",
    "Zapisz lub przywróć ustawienia i źródła kolejki po zmianie przeglądarki lub ponownym uruchomieniu programu. Zapis najpierw utrwala zmienione szkice w wybranym katalogu. JSON obszaru pracy nie zawiera tekstu transkrypcji, kluczy API ani potwierdzeń."
  ],
  [
    "Save or restore non-secret workflow fields and durable queue sources across browsers and program restarts. Saving current work state first saves dirty review drafts in the chosen output folder; the workspace JSON does not embed transcript text, API keys, or confirmations.",
    "Zapisz lub przywróć ustawienia i źródła kolejki po zmianie przeglądarki lub ponownym uruchomieniu programu. Zapis najpierw utrwala zmienione szkice w wybranym katalogu. JSON obszaru pracy nie zawiera tekstu transkrypcji, kluczy API ani potwierdzeń."
  ],
  [
    "Changes pending for auto-save. They will be validated at the next 60-second check.",
    "Zmiany oczekują na autozapis. Zostaną sprawdzone podczas kolejnej kontroli co 60 sekund."
  ],
  [
    "Inventory has not been loaded.",
    "Lista nie została wczytana."
  ],
  [
    "Refresh source inventory",
    "Odśwież listę źródeł"
  ],
  [
    "Inventory browser-selected copies under the shared output directory. Cleanup audits the current queue, the default workspace catalog, the selected custom workspace catalog, and workflow lineage in this output directory. Workspace catalogs stored elsewhere are unknown and must be checked separately.",
    "Sprawdź kopie w przeglądarce we wspólnym katalogu wyników. Porządkowanie uwzględnia bieżącą kolejkę, domyślny i wybrany katalog obszarów pracy oraz pochodzenie plików. Katalogi obszarów pracy w innych miejscach należy sprawdzić oddzielnie."
  ],
  [
    "Inventory durable browser-selected copies under the shared output directory. Cleanup audits the current queue, the default workspace catalog, the selected custom workspace catalog, and workflow lineage in this output directory. Workspace catalogs stored elsewhere are unknown and must be checked separately.",
    "Sprawdź kopie w przeglądarce we wspólnym katalogu wyników. Porządkowanie uwzględnia bieżącą kolejkę, domyślny i wybrany katalog obszarów pracy oraz pochodzenie plików. Katalogi obszarów pracy w innych miejscach należy sprawdzić oddzielnie."
  ],
  [
    "No managed source copies exist under this output directory.",
    "Brak zarządzanych kopii źródeł w tym folderze wyników."
  ],
  [
    "File",
    "Plik"
  ],
  [
    "Retention",
    "Czas zachowania"
  ],
  [
    "Select",
    "Wybierz"
  ],
  [
    "Size",
    "Rozmiar"
  ],
  [
    "Type",
    "Typ"
  ],
  [
    "Media",
    "Audio"
  ],
  [
    "Stored/session key cleared. The server environment still supplies a key.",
    "Usunięto zapisany klucz lub klucz sesji. Środowisko serwera nadal zawiera klucz."
  ],
  [
    "Save key in OS credential store",
    "Zapisz klucz w systemie"
  ],
  [
    "One key is shared by ASR, correction and translation. OS storage is optional. If no secure store is available, use a session-only key. After restarting, choose Use saved OpenRouter key.",
    "Jeden klucz służy do ASR, korekty i tłumaczeń. Zapis systemowy jest opcjonalny. Po restarcie wybierz Użyj zapisanego klucza OpenRouter jeśli klucz został zapisany w systemie."
  ],
  [
    "1. Choose dictionary library",
    "1. Wybierz bibliotekę słowników"
  ],
  [
    "2. View and compare versions",
    "2. Wyświetl i porównaj wersje"
  ],
  [
    "3. Edit a new version",
    "3. Edytuj nową wersję"
  ],
  [
    "4. Save new dictionary version",
    "4. Zapisz nową wersję słownika"
  ],
  [
    "Save new dictionary version",
    "Zapisz nową wersję słownika"
  ],
  [
    "Choosing EN for Polish recordings had sometimes produced readable English text. This is not a guaranteed translation mode; the result still needs review and correction.",
    "Wybranie EN dla polskiego nagrania czasem dawało sensowny tekst po angielsku. To nie jest gwarantowany tryb tłumaczenia — wynik nadal wymaga sprawdzenia i korekty."
  ],
  [
    "Choosing EN for Polish recordings has sometimes produced readable English text. This is not a guaranteed translation mode; the result still needs review and correction.",
    "Wybranie EN dla polskiego nagrania czasem dawało sensowny tekst po angielsku. To nie jest gwarantowany tryb tłumaczenia — wynik nadal wymaga sprawdzenia i korekty."
  ],
  [
    "2. Speaker names and colors",
    "2. Imiona i kolory mówców"
  ],
  [
    "Add a speaker available only in this editable review and its descendant revision.",
    "Dodaj mówcę do tego tekstu i utworzonej z niego rewizji."
  ],
  [
    "Complete episode (mixed audio)",
    "Cały odcinek (połączone ścieżki)"
  ],
  [
    "OpenRouter is a cloud API. Use the session-only key control; the key is never written to a project, workspace, browser storage, or translation artifact.",
    "OpenRouter jest API w chmurze. Klucz ustawiony na czas sesji nigdy nie jest zapisywany w projekcie, obszarze pracy, pamięci przeglądarki ani pliku tłumaczenia, chyba, że wybierzesz opcję zapisania klucza w systemie."
  ],
  [
    "I understand that OpenRouter is a separately operated cloud API: transcript text leaves this application, and EWP Transcriber cannot control how the provider logs, retains, uses, or forwards it. The translation remains non-final and requires semantic manual review.",
    "Rozumiem, że OpenRouter to niezależne API w chmurze: tekst opuszcza aplikację, która nie kontroluje jego logowania, przechowywania, wykorzystania ani przekazywania przez dostawcę. Tłumaczenie pozostaje propozycją wymagającą ręcznej weryfikacji."
  ],
  [
    "I understand that transcript text is sent to a separately operated LM Studio API whose logging, retention, or forwarding EWP Transcriber cannot control. The translation remains non-final and requires semantic manual review.",
    "Rozumiem, że tekst transkrypcji trafia do API LM Studio. EWP Transcriber nie kontroluje jego rejestrowania, przechowywania ani przekazywania danych. Tłumaczenie przez LLM nadal wymaga ręcznej weryfikacji."
  ],
  [
    "Saved translation draft restored for this output; preview is required again.",
    "Przywrócono szkic tłumaczenia wyniku; ponownie zastosuj tłumaczenie."
  ],
  [
    "Saved applied translation review restored from disk.",
    "Przywrócono zapisane zweryfikowane tłumaczenie z dysku."
  ],
  [
    "Preview passed: intentional empty units were recorded and will be omitted from exports. No translation was published.",
    "Sprawdzenie zakończone: zapisano puste jednostki, które zostaną pominięte w eksporcie. Tłumaczenie nie zostało jeszcze zapisane do eksportu."
  ],
  [
    "Profile loaded. Open Saved work & cleanup to select a restored workspace. Missing recordings or outputs must be restored before loading that workspace. The active queue and editor are unchanged.",
    "Profil wczytany. W sekcji \"Zapisana praca i porządkowanie\" wybierz przywrócony obszar pracy. Brakujące nagrania i wyniki trzeba przywrócić przed jego wczytaniem. Aktywna kolejka i edytor pozostają bez zmian."
  ],
  [
    "ETA is off by default. Estimates become available after 3 successful transcriptions with comparable language, models and track configuration on this computer. Timing history stays on this computer and is not transferred with a profile.",
    "ETA jest domyślnie wyłączone. Oszacowanie będzie dostępne po 3 udanych transkrypcjach z porównywalnym językiem, modelami i układem ścieżek na tym komputerze. Historia czasów przetwarzania pozostaje na tym komputerze i nie jest przenoszona z profilem."
  ],
  [
    "One JSON file contains preferences, current workflow settings, saved workspace manifests, custom palettes, project references and optionally dictionaries from the selected library and referenced workspaces. Media, transcripts, API keys, permissions and running jobs are excluded. Other workspace catalogs must be selected before saving. Referenced recordings and outputs must be transferred separately.",
    "Jeden plik JSON zawiera preferencje, ustawienia workflow, manifesty zapisanej pracy, własne palety kolorów, odwołania do projektów i opcjonalnie słowniki. Nie zawiera plików audio, transkrypcji, kluczy API, zgód ani uruchomionych zadań. Inne katalogi zapisanej pracy wybierz przed zapisem. Nagrania i wyniki przenieś osobno."
  ],
  [
    "Artwork: Cyryl. Creator URL is a placeholder (blogcyryla.pl); TODO replace when supplied.",
    "Grafika: Cyryl. Adres twórcy jest adresem zastępczym (blogcyryla.pl); TODO: zastąpić po otrzymaniu właściwego adresu."
  ],
  [
    "Artwork: Cyryl. Creator URL is an unverified placeholder (blogcyryla.pl); TODO replace when supplied.",
    "Grafika: Cyryl. Adres twórcy jest adresem zastępczym (blogcyryla.pl); TODO: zastąpić po otrzymaniu właściwego adresu."
  ],
  [
    "Open EwP Transcripts",
    "Otwórz EwP Transcripts"
  ],
  [
    "· Close this tab to return to your existing work.",
    "· Zamknij tę kartę aby powrócić do swojej pracy."
  ],
  [
    "Workflow instructions",
    "Instrukcje pracy z programem"
  ],
  [
    "Other workflow guides",
    "Inne instrukcje"
  ],
  [
    "Checks and price refresh do not upload audio. Estimates use current endpoint prices, source duration and chunk overlap; stereo processing may cost more. Final billing can differ. An internal safety guard is calculated before upload; it is not a provider billing cap.",
    "Sprawdzanie klucza i odświeżanie cen nie wysyłają audio. Szacunki uwzględniają aktualne ceny dostawców, długość źródeł i nakładanie się fragmentów. Końcowe rozliczenie może się różnić. Obliczenie kosztu nie powoduje rozliczeń po stronie dostawcy."
  ],
  [
    "Existing custom colors are retained. Brand colors require a new YouTube check; existing exports are never recolored.",
    "Zachowujemy własne kolory. Nowa paleta wymaga testu w YouTube; istniejące eksporty nie są zmieniane."
  ],
  [
    "Finding media by content…",
    "Rozpoznawanie plików na podstawie zawartości…"
  ],
  [
    "I agree to upload the staged cloud audio to OpenRouter and its model provider, with paid API usage within each job's cost guard. This consent is not saved.",
    "Zgadzam się na wysłanie audio z zadań chmurowych do OpenRouter i dostawcy modelu oraz płatne użycie API. Zgoda nie jest trwale zapisywana."
  ],
  [
    "I agree to upload the staged cloud audio to OpenRouter and its model provider, with paid API usage. This consent is not saved.",
    "Zgadzam się na wysłanie audio z zadań chmurowych do OpenRouter i dostawcy modelu oraz płatne użycie API. Zgoda nie jest trwale zapisywana."
  ],
  [
    "I understand that using this API is not a local operation: transcript text leaves this application, and EWP Transcriber cannot control how the provider logs, retains, uses, or forwards it. The result is still a non-final candidate requiring manual review.",
    "Rozumiem, że użycie tego API nie jest operacją lokalną: tekst opuszcza aplikację, która nie kontroluje jego logowania, przechowywania, wykorzystania ani przekazywania przez dostawcę. Wynik pozostaje propozycją wymagającą ręcznej korekty."
  ],
  [
    "Whisper models work better with one speaker per track. Mixed-speaker audio works better with Scribe or MAI. Shared audio context helps keep speakers tags consistent. Provider word times are the base for subtitles.",
    "Modele Whisper najlepiej działają, gdy w pliku jest jeden mówca. Zmiksowane audio wielu mówców lepiej obsługują Scribe i MAI. Wspólny kontekst audio pomaga zachować oznaczenia mówców. Napisy opierają się na określeniu czasów słów zwróconych przez dostawcę."
  ],
  [
    "Whisper models need one speaker or separate synchronized speaker tracks. Mixed-speaker audio uses Scribe or MAI. Long recordings are split automatically into bounded requests and merged on the original timeline. Shared audio context helps keep speakers consistent; uncertain assignments are flagged for manual review. Provider word times are required for subtitles.",
    "Modele Whisper najlepiej działają, gdy w pliku jest jeden mówca. Zmiksowane audio wielu mówców lepiej obsługują Scribe i MAI. Wspólny kontekst audio pomaga zachować oznaczenia mówców. Napisy opierają się na określeniu czasów słów zwróconych przez dostawcę."
  ]
]) guiPolish.set(en, pl);

// Owner startup feedback and requested product subtitle.
guiPolish.set("Local-first transcript workflow", "Lokalne narzędzie do transkrypcji");
guiPolishErrorDescriptions.set("GUI_INITIALIZATION_FAILED", "Nie udało się zainicjalizować interfejsu. Odśwież stronę i sprawdź szczegóły techniczne.");

// Owner 2026-11-24: automatic startup recovery. Stable IDs retained in en-pl.csv.
for (const [en, pl] of [
  [
    "Automatically save changes and restore the last work state at startup.",
    "Automatycznie zapisuj zmiany i przywracaj ostatni stan pracy przy uruchomieniu."
  ],
  [
    "Automatic recovery is preparing. Work is saved locally, including before choosing an output directory.",
    "Przygotowywanie odzyskiwania pracy. Stan jest zapisywany lokalnie, także przed wyborem katalogu wyników."
  ],
  [
    "Auto-save active. Changes are saved within a few seconds.",
    "Autozapis aktywny. Zmiany są zapisywane w ciągu kilku sekund."
  ],
  [
    "Changes pending for auto-save. They will be validated within a few seconds.",
    "Zmiany oczekują na autozapis. Zostaną sprawdzone w ciągu kilku sekund."
  ],
  [
    "Startup recovery paused because current work changed. Save or load a workspace to continue.",
    "Wstrzymano odzyskiwanie, ponieważ bieżąca praca uległa zmianie. Zapisz lub wczytaj stan pracy, aby kontynuować."
  ],
  [
    "The last work state is unavailable. Its recovery file was preserved; restore missing paths or load another workspace.",
    "Ostatni stan pracy jest niedostępny. Zachowano jego zapis; przywróć brakujące ścieżki lub wczytaj inny stan pracy."
  ]
]) guiPolish.set(en, pl);

guiPolishErrorDescriptions.set("GUI_LOCAL_ASR_MODEL_REQUIRED", "Wybrany model nie został zainstalowany. Doinstaluj model, zrestartuj program i spróbuj ponownie.");
guiPolishErrorDescriptions.set("GUI_SOURCE_UNAVAILABLE", "Nagranie jest niedostępne lub zablokowane. Przywróć plik albo zamknij program, który go edytuje, i spróbuj ponownie.");
guiPolishErrorDescriptions.set("GUI_SOURCE_FINGERPRINT_MISMATCH", "Nagranie zmieniło się po zaplanowaniu. Sprawdź bieżący plik i zaplanuj jego przetwarzanie ponownie.");
guiPolish.set("Choose a non-empty recording.", "Wybierz nagranie, które nie jest pustym plikiem.");
guiPolish.set("A pending source changed while it was being read", "Zawartość wybranego pliku zmieniła się podczas odczytu.");

for (const [en,pl] of [
  ["Existing saved work was preserved.", "Zachowano istniejącą zapisaną pracę."],
  ["Distinct workspaces with the same name received a unique name.", "Niezależne zapisy o tej samej nazwie otrzymały unikalną nazwę."]
]) guiPolish.set(en,pl);
guiPolishErrorDescriptions.set("GUI_PROFILE_BUSY", "Poczekaj na zakończenie zapisu lub wczytywania pracy i spróbuj ponownie.");

guiPolishErrorDescriptions.set("GUI_WORKSPACE_BUSY", "Poczekaj na zakończenie bieżącego zapisu i spróbuj ponownie.");

for(const [en,pl] of [
 ["Saved processing plans are available. Review them before adding jobs.","Zapisane plany przetwarzania są dostępne. Sprawdź je przed dodaniem zadań do kolejki."],
 ["Some recordings have no current plan. Plan the remaining recordings before adding jobs.","Niektóre nagrania nie mają aktualnego planu. Zaplanuj je przed dodaniem zadań do kolejki."]
]) guiPolish.set(en,pl);
guiPolishErrorDescriptions.set("GUI_PLAN_CHANGED_REVIEW_REQUIRED","Zapisany plan nie jest już aktualny. Zaplanuj to nagranie ponownie i sprawdź nowy plan.");

// Ollama setup/discovery copy; model IDs and server content are never translated.
for (const [en, pl] of [
  [
    "Ollama (local)",
    "Ollama (lokalny)"
  ],
  [
    "Exact Ollama model ID",
    "Dokładny identyfikator modelu Ollama"
  ],
  [
    "Ollama server address",
    "Adres serwera Ollama"
  ],
  [
    "Installed Ollama models",
    "Zainstalowane modele Ollama"
  ],
  [
    "Load local models",
    "Wczytaj modele lokalne"
  ],
  [
    "Choose an installed local model",
    "Wybierz zainstalowany model lokalny"
  ],
  [
    "Local model list not loaded",
    "Lista modeli lokalnych nie została wczytana"
  ],
  [
    "Reading local model metadata",
    "Odczytywanie metadanych modeli lokalnych"
  ],
  [
    "Local model list loaded; choose a model and check connection",
    "Lista modeli lokalnych wczytana. Wybierz model i sprawdź połączenie"
  ],
  [
    "No local models found. Download a text model in Ollama, then reload this list.",
    "Nie znaleziono modeli lokalnych. Pobierz model tekstowy w Ollama, a następnie odśwież tę listę."
  ],
  [
    "Install and configure Ollama",
    "Zainstaluj i skonfiguruj Ollama"
  ],
  [
    "Allow a non-loopback local API endpoint.",
    "Zezwól na adres lokalnego API poza tym komputerem."
  ],
  [
    "Ollama must be installed and running separately. This check reads model metadata only; it sends no transcript and downloads no model.",
    "Ollama musi być osobno zainstalowane i uruchomione. Ten test odczytuje tylko metadane modeli; nie wysyła transkrypcji ani nie pobiera modeli."
  ],
  [
    "I understand that transcript text is sent to a separately operated Ollama server. I must review its privacy settings and manually verify the correction.",
    "Rozumiem, że tekst transkrypcji trafia do osobno uruchomionego serwera Ollama. Muszę sprawdzić jego ustawienia prywatności i ręcznie zweryfikować korektę."
  ],
  [
    "I understand that transcript text is sent to a separately operated Ollama server. I must review its privacy settings and manually verify the translation.",
    "Rozumiem, że tekst transkrypcji trafia do osobno uruchomionego serwera Ollama. Muszę sprawdzić jego ustawienia prywatności i ręcznie zweryfikować tłumaczenie."
  ]
]) guiPolish.set(en, pl);
guiPolishErrorDescriptions.set("OLLAMA_UNAVAILABLE", "Uruchom Ollama i sprawdź adres serwera.");
guiPolishErrorDescriptions.set("OLLAMA_MODEL_MISSING", "Wybrany model nie jest zainstalowany. Pobierz go w Ollama i sprawdź ponownie.");
guiPolishErrorDescriptions.set("OLLAMA_CLOUD_MODEL", "Wybierz pobrany lokalnie model Ollama. Ten adapter nie obsługuje modeli chmurowych.");
guiPolishErrorDescriptions.set("OLLAMA_MODEL_INVALID", "Sprawdź model. Wymagany jest zainstalowany model generujący tekst.");
guiPolishErrorDescriptions.set("OLLAMA_MODEL_CHANGED", "Model zmienił się podczas pracy. Rozpocznij operację ponownie.");
guiPolishErrorDescriptions.set("OLLAMA_RESPONSE_TRUNCATED", "Ollama nie zakończyło odpowiedzi. Wynik nie został przyjęty.");
guiPolishErrorDescriptions.set("OLLAMA_RESPONSE_INVALID", "Ollama zwróciło nieprawidłową odpowiedź.");
guiPolishErrorDescriptions.set("OLLAMA_TIMEOUT", "Upłynął czas oczekiwania na odpowiedź Ollama.");
guiPolishErrorDescriptions.set("OLLAMA_PREFLIGHT_REQUIRED", "Sprawdź połączenie i model lokalny przed rozpoczęciem operacji.");
guiPolishErrorDescriptions.set("OLLAMA_HTTP_REJECTED", "Ollama odrzuciło żądanie. Sprawdź model i konfigurację.");
guiPolishErrorDescriptions.set("GUI_OLLAMA_ENDPOINT_INVALID", "Nieprawidłowy adres serwera Ollama.");

for (const [en,pl] of [
  ["Available local models", "Dostępne modele lokalne"],
  ["Refresh model list", "Odśwież listę modeli"],
  ["Start Ollama", "Uruchom Ollama"],
  ["Starting Ollama…", "Uruchamianie Ollama…"],
  ["Repeated workspace snapshots were merged using the latest save.", "Powtarzające się kopie obszaru pracy scalono według najnowszego zapisu."],
  ["Different snapshots with the same save time were preserved as separate workspaces.", "Różne kopie z tą samą datą zapisu zachowano jako osobne obszary pracy."],
  ["Local model list loaded; check connection", "Lista modeli wczytana. Sprawdź połączenie"],
  ["No local models found. Install or load a text model in the selected server, then refresh this list.", "Brak modeli lokalnych. Zainstaluj lub wczytaj model tekstowy w wybranym serwerze i odśwież listę."],
  ["The model returned the text unchanged; manual review is still required.", "Model zwrócił tekst bez zmian. Nadal wymaga on ręcznego sprawdzenia."]
]) guiPolish.set(en, pl);
guiPolishErrorDescriptions.set("GUI_LOCAL_ENDPOINT_INVALID", "Nieprawidłowy adres lokalnego serwera modeli.");
for (const [code, text] of [
  ["OLLAMA_NOT_INSTALLED", "Nie znaleziono Ollama w standardowym folderze instalacji. Zainstaluj ją lub uruchom ręcznie."],
  ["OLLAMA_START_PLATFORM", "Na tym systemie uruchom Ollama ręcznie."],
  ["OLLAMA_START_ADDRESS", "Aby uruchomić Ollama, wybierz domyślny adres lokalny."],
  ["OLLAMA_START_BUSY", "Trwa uruchamianie Ollama. Poczekaj."],
  ["OLLAMA_START_FAILED", "Nie udało się uruchomić Ollama. Uruchom ją ręcznie i odśwież listę modeli."],
  ["OLLAMA_START_TIMEOUT", "Ollama jeszcze nie odpowiada. Za chwilę odśwież listę modeli."]
]) guiPolishErrorDescriptions.set(code, text);

for (const [en,pl] of [
  ["Start a new correction attempt without saved model responses.", "Rozpocznij nową próbę korekty bez zapisanych odpowiedzi modelu."],
  ["Saved model responses were reused; no new model response was requested. Select a new correction attempt to call the model again.", "Użyto zapisanych odpowiedzi — nie wywołano modelu ponownie. Zaznacz nową próbę korekty, aby ponownie wysłać tekst do modelu."],
  ["New API responses", "Nowe odpowiedzi API"]
]) guiPolish.set(en, pl);
guiPolishErrorDescriptions.set("GUI_CORRECTION_STATE_INVALID", "Nieprawidłowy zapis próby korekty. Rozpocznij nową próbę.");
for (const [en, pl] of [
  ["Pause after this recording", "Wstrzymaj po tym nagraniu"],
  ["Resume queue", "Wznów kolejkę"],
  ["Pausing after the current recording. EwP will finish and validate it first.", "EwP najpierw zakończy i sprawdzi bieżące nagranie, a potem wstrzyma kolejkę."],
  ["Queue paused and saved. You can close EwP and resume after restarting.", "Kolejka jest wstrzymana i zapisana. Możesz zamknąć EwP i wznowić pracę po restarcie."],
  ["Queue paused. Waiting for a successful save before it is safe to close.", "Kolejka jest wstrzymana. Poczekaj na poprawny zapis przed zamknięciem programu."],
  ["Some queue entries could not be saved. Check their media and result paths.", "Nie udało się zapisać części kolejki. Sprawdź ścieżki nagrań i wyników."],
  ["Select completed recording", "Zaznacz ukończone nagranie"],
  ["Select completed recordings", "Zaznacz ukończone nagrania"],
  ["Select all", "Zaznacz wszystko"],
  ["Deselect all", "Odznacz wszystko"],
  ["Export without manual review", "Eksport bez ręcznej korekty"],
  ["Batch export after review", "Eksport zbiorczy po korekcie"],
  ["Use the latest LLM correction for each recording if available, otherwise use ASR. Manual edits are excluded.", "Dla każdego nagrania zostanie użyta ostatnia korekta LLM, a jeśli jej nie ma, wynik ASR. Ręczne poprawki zostaną pominięte."],
  ["Export the latest saved, verified revision of each recording. Drafts are excluded.", "Eksport obejmie ostatnią zapisaną i zatwierdzoną wersję każdego nagrania. Szkice zostaną pominięte."],
  ["Ready for this export", "Gotowe do tego eksportu"],
  ["Other selected recordings will be skipped.", "Pozostałe zaznaczone nagrania zostaną pominięte."],
  ["GUI_BATCH_REVIEW_MISSING", "Brak zapisanej i zatwierdzonej wersji po ręcznej korekcie"],
  ["Clear completed selection", "Odznacz ukończone nagrania"],
  ["Selected recordings", "Zaznaczone nagrania"],
  ["Choose completed recordings for export or optional correction, or open one recording to work on it individually.", "Zaznacz ukończone nagrania do eksportu lub korekty albo otwórz jedno nagranie do osobnej pracy."],
  ["Send to LLM correction", "Wyślij do korekty LLM"],
  ["Export ASR results", "Eksport wyników ASR"],
  ["Export LLM-corrected results", "Eksport wyników po korekcie LLM"],
  ["Export recordings", "Eksport nagrań"],
  ["Export formats", "Formaty eksportu"],
  ["Segments JSON", "Segmenty JSON"],
  ["Skip correction for this export", "Pomiń korektę dla tego eksportu"],
  ["Export selected recordings", "Eksportuj zaznaczone nagrania"],
  ["Export the selected ASR results without correction. You can still correct these recordings later.", "Wyeksportuj zaznaczone wyniki ASR bez korekty. Nadal możesz później poprawić te nagrania."],
  ["Export the selected LLM correction drafts to the unreviewed correction folder.", "Wyeksportuj zaznaczone propozycje po korekcie LLM do katalogu wyników bez ręcznej weryfikacji."],
  ["Choose at least one export format.", "Wybierz co najmniej jeden format eksportu."],
  ["Exporting selected recordings…", "Trwa eksport zaznaczonych nagrań…"],
  ["Batch export finished. Check the report for each recording.", "Eksport zbiorczy zakończony. Sprawdź wynik dla każdego nagrania."],
  ["Written", "Zapisano"],
  ["Correction batch", "Korekta wsadowa"],
  ["Recording results", "Wynik dla każdego nagrania"],
  ["Resume correction batch", "Wznów korektę wsadową"],
  ["Discard pending corrections", "Pomiń oczekujące korekty"],
  ["Discard the pending corrections in this batch? Existing candidates stay available.", "Pominąć oczekujące korekty w tej partii? Dotychczasowe propozycje pozostaną dostępne."],
  ["Correction batch is running.", "Trwa korekta wsadowa."],
  ["Pausing after the current correction.", "EwP wstrzyma korektę po bieżącym nagraniu."],
  ["Correction batch is paused.", "Korekta wsadowa wstrzymana."],
  ["PENDING", "OCZEKUJE"],
  ["INTERRUPTED", "PRZERWANO"],
  ["Correction batch finished. Check the results for each recording.", "Korekta wsadowa zakończona. Sprawdź wynik każdego nagrania."],
  ["Correction batch started. Follow progress above.", "Korekta wsadowa rozpoczęta. Postęp jest widoczny powyżej."],
  ["Select recordings still eligible for correction.", "Zaznacz nagrania dostępne do korekty."],
  ["Resume correction with the displayed provider and model? Selected pending text will be sent to that provider. Remote or cloud processing may be billable.", "Wznowić korektę z pokazanym dostawcą i modelem? Oczekujący tekst trafi do tego dostawcy. Przetwarzanie zdalne lub chmurowe może być płatne."],
  ["External correction (fallback)", "Korekta zewnętrzna (opcja dodatkowa)"],
  ["Use this when the transcript was edited outside EwP. Choose one UTF-8 TXT file for the open recording.", "Użyj tej opcji, gdy tekst został poprawiony poza EwP. Wybierz jeden plik TXT UTF-8 dla otwartego nagrania."],
  ["Only text is imported. EwP uses its original speaker blocks, speaker assignments and time anchors. Long edits, repeated phrases and moved passages may need manual placement.", "Import obejmuje tylko tekst. EwP zachowuje własne bloki, przypisania mówców i kotwice czasu. Dłuższe zmiany, powtórzenia i przesunięte fragmenty mogą wymagać ręcznego dopasowania."],
  ["Compare external correction", "Porównaj korektę zewnętrzną"],
  ["Open the review for the recording you want to correct first.", "Najpierw otwórz weryfikację nagrania, które chcesz poprawić."],
  ["Comparing external text…", "Trwa porównywanie tekstu zewnętrznego…"],
  ["Choose a UTF-8 TXT file of up to 750 kB.", "Wybierz plik TXT UTF-8 o rozmiarze do 750 kB."],
  ["Choose a valid UTF-8 TXT file.", "Wybierz poprawny plik TXT UTF-8."],
  ["The active review changed. Open the comparison again.", "Bieżąca weryfikacja uległa zmianie. Otwórz porównanie ponownie."],
  ["Transcript section", "Sekcja transkrypcji"],
  ["EwP text (editable)", "Tekst EwP (do edycji)"],
  ["External text (reference)", "Tekst zewnętrzny (do porównania)"],
  ["Text differences", "Różnice w tekście"],
  ["I checked the unresolved differences", "Sprawdziłem nierozstrzygnięte różnice"],
  ["Save text to review draft", "Zapisz tekst w szkicu weryfikacji"],
  ["Some edits could not be placed safely. Inspect the differences and edit the EwP blocks on the left.", "Nie udało się jednoznacznie dopasować części zmian. Sprawdź różnice i popraw bloki EwP po lewej."],
  ["Review the suggested changes on the left before saving.", "Przed zapisem sprawdź proponowane zmiany po lewej."],
  ["No text differences were detected.", "Nie wykryto różnic w tekście."],
  ["Show section", "Pokaż sekcję"],
  ["Speaker headings differ. Place the text manually within EwP’s blocks.", "Nagłówki mówców się różnią. Dopasuj tekst ręcznie do bloków EwP."],
  ["Exact placement is unclear. The external text was left for manual review.", "Miejsce zmiany jest niejednoznaczne. Sprawdź tekst i dopasuj go ręcznie."],
  ["Check the unresolved differences before saving.", "Przed zapisem sprawdź nierozstrzygnięte różnice."],
  ["External correction saved to the review draft. Preview and verify it before applying a revision.", "Korekta zewnętrzna zapisana w szkicu. Wyświetl podgląd i sprawdź tekst przed zapisaniem rewizji."],
  ["GUI_BATCH_INTERRUPTED", "Przerwano korektę. Sprawdź wynik przed ponowieniem."],
  ["GUI_BATCH_CANDIDATE_MISSING", "Brak zgodnej propozycji korekty LLM"],
  ["GUI_BATCH_SOURCE_UNAVAILABLE", "Wynik źródłowy jest niedostępny"],
  ["GUI_BATCH_SOURCE_CHANGED", "Wynik zmienił się po rozpoczęciu partii"],
  ["GUI_BATCH_DICTIONARY_CHANGED", "Słownik zmienił się po rozpoczęciu partii"],
  ["GUI_BATCH_STATE_SAVE_FAILED", "Nie udało się zapisać stanu korekty wsadowej"],
]) guiPolish.set(en, pl);
guiPolishErrorDescriptions.set("GUI_SOURCE_BATCH_INVALID", "Sprawdź zaznaczenie, dostępność wyników i stan partii.");
guiPolishErrorDescriptions.set("GUI_EXTERNAL_REVIEW_STRUCTURE", "Korekta zewnętrzna zachowuje kolejność i mówców w blokach EwP.");

guiPolish.set("Check the ASR result and the export details before retrying.", "Przed ponowieniem sprawdź wynik ASR i szczegóły eksportu.");
guiPolish.set("Cannot resolve transcript for export", "Nie udało się przygotować tekstu transkrypcji do eksportu.");

for (const [en,pl] of [
  ["Stereo channels differ. Automatic speaker detection was used for this recording.", "Kanały stereo różnią się. W tym nagraniu zastosowano automatyczne wykrywanie mówców."],
  ["The output path is too long. Choose a shorter folder before processing.", "Ścieżka wyniku jest zbyt długa. Przed przetwarzaniem wybierz krótszą ścieżkę do katalogu wyników."],
  ["Remove project", "Usuń projekt"],
  ["Some project files are unavailable.", "Część plików projektu jest niedostępna."],
  ["Pause task", "Wstrzymaj zadanie"],
  ["ON HOLD", "WSTRZYMANO"],
  ["Keep this recording on hold until you choose Retry.", "Zadanie pozostanie wstrzymane do wybrania opcji „Ponów”."],
  ["The recording path changed. Check the original files.", "Ścieżka nagrania zmieniła się. Sprawdź pliki źródłowe."],
  ["Job settings", "Ustawienia zadania"],
  ["Save settings", "Zapisz ustawienia"],
  ["Grouped tracks use one speaker per file.", "W odcinku wielościeżkowym każdy plik odpowiada jednemu mówcy."],
  ["Save the settings, then choose Retry for this job.", "Zapisz ustawienia, a następnie wybierz „Ponów” przy tym zadaniu."],
  ["The queue is running. Changes apply only if this job is still waiting.", "Kolejka działa. Zmiany można zapisać tylko przed rozpoczęciem tego zadania."],
  ["Saving these settings does not start the queue.", "Zapisanie ustawień nie uruchomi kolejki."],
  ["Checking the sources and output…", "Sprawdzam źródła i plik wynikowy…"],
  ["This job has changed or already started. Refresh the queue.", "Zadanie zostało zmienione lub już się rozpoczęło. Odśwież kolejkę."],
  ["Pause this cloud job before changing its settings.", "Wstrzymaj zadanie chmurowe przed zmianą ustawień."],
  ["Could not verify the new settings. Check the original files and plan again.", "Nie udało się potwierdzić nowych ustawień. Sprawdź pliki źródłowe i ponownie zaplanuj zadanie."],
  ["The sources or output changed. Remove this job and plan it again.", "Zmieniły się źródła lub wynik. Usuń zadanie z kolejki i zaplanuj je ponownie."],
  ["Retry with the saved settings. Local jobs rejoin an active queue. Otherwise start or resume the queue.", "Ponów z zapisanymi ustawieniami. Lokalne zadanie wróci do aktywnej kolejki. W pozostałych przypadkach uruchom lub wznów kolejkę."]
]) guiPolish.set(en,pl);
