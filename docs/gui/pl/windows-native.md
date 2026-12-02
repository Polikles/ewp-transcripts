# Natywny Windows: instalacja i naprawa

## Uruchamianie instalacji zarządzanej

### AMD (experimental)

Instalacja Windows z kartą AMD może używać eksperymentalnego profilu ROCm dla ASR. Wyrównanie słów
i rozpoznawanie mówców działa wtedy na CPU. Obsługa AMD nie została przetestowana na fizycznej karcie.
Po wykryciu karty AMD podczas instalacji lub aktualizacji pojawia się ostrzeżenie z przyciskiem
„Rozumiem, kontynuuj”, również na komputerze z kartami obu producentów. Zaktualizuj sterownik AMD
i sprawdź automatyczną diagnostykę przed lokalną transkrypcją. Instalator pobiera zweryfikowane
biblioteki AMD i zachowuje obecne modele. [Zakres zgodności i testów AMD](https://github.com/Polikles/ewp-transcripts/blob/main/docs/AMD_EXPERIMENTAL.md).

Okno pamięta ostatnią pozycję, rozmiar i maksymalizację. Przy braku poprawnego zapisu używa
domyślnego położenia na środku. Windows przenosi zapisaną pozycję spoza dostępnych ekranów
na dostępny monitor. Kolor belki zmienia Personalizacja w Ustawieniach i informacjach → Profil
użytkownika. Postęp zapisu i zamykania pojawia się na środku, w przeciwnym motywie dla kontrastu.

Od wersji0.25.0 skrót instalacji zarządzanej otwiera własne okno EwP Transcripts, bez terminala
PowerShell i bez osobnej przeglądarki. Ponowne kliknięcie skrótu przywołuje istniejące okno.
Zamknięcie zapisuje dodane pliki, stan pracy i edycję transkrypcji przed zatrzymaniem programu.
Podczas aktywnej pracy wybierz kontynuowanie, oczekiwanie na zakończenie albo zatrzymanie i zamknięcie.
Błąd zapisu pozostawia okno otwarte. Ponowne uruchomienie przywraca pracę bez automatycznego
planowania ani uruchamiania kolejki. Aktualizacja i deinstalacja proszą okno o zapis i zamknięcie;
nieudany zapis blokuje usuwanie.

Okno wymaga Microsoft WebView2 Evergreen Runtime. Jeśli go brakuje, komunikat zawiera odnośnik do
strony Microsoft. Biblioteki .NET są częścią aplikacji. Ustawienia okna i jego profil znajdują się
w `%LOCALAPPDATA%\EwPTranscriptsState\desktop`; stan pracy zachowuje dotychczasowe położenie.
Tryb przeglądarkowy można jawnie uruchomić przez `launch.ps1 -Browser`; wtedy zamknięcie samej
przeglądarki pozostawia serwer włączony i zatrzymuje się go przez Ctrl+C w terminalu.
Powrót do zachowanej wersji sprzed0.25.0 korzysta z jej trybu przeglądarkowego.


Ta strona opisuje instalację i naprawę z repozytorium. Nowy kreator i paczki zarządzane opisuje [Instalacja i aktualizacja](installation.md). Ich prywatny FFmpeg jest pod katalogiem instalacji, a nie w osobnej domyślnej lokalizacji checkoutu. Program był sprawdzony przez właściciela na Windows 11; nowa instalacja zarządzana ma osobne zatwierdzenie.

1. Wykonaj [Instalację i aktualizację](installation.md): Git, uv, sterownik NVIDIA Windows i Microsoft Visual C++ x64.
2. W osobnym repozytorium Windows uruchom `powershell -ExecutionPolicy Bypass -File scripts/setup-windows.ps1 -Install`.
3. Do lokalnego ASR po przyjęciu warunków modelu wykonaj `uv run --locked --no-sync python scripts/setup-models.py`.
4. Wykonaj `uv run --locked transcriber doctor --test-speech-runtime`, a potem `uv run --locked transcriber gui`.

Obejście polityki PowerShell działa tylko dla tego uruchomienia. Skrypt używa zarządzanego Pythona 3.12.16, przypiętych pakietów CUDA 12.8 i współdzielonych plików FFmpeg 7.1.5 sprawdzanych SHA-256. Nie zmienia globalnego PATH, nie instaluje sterownika i domyślnie nie pobiera modeli. `-SetupModels` uruchamia osobny etap modeli, a `-PublicOnly` pomija snapshot chroniony. Nie współdziel środowiska wirtualnego z WSL.

Prywatny FFmpeg zwykle znajduje się w `%LOCALAPPDATA%\ewp-transcripts\ffmpeg-7`. Program przygotowuje wyszukiwanie DLL audio i Torch dla własnego procesu. Jawne `EWP_FFMPEG_PREFIX` może wskazywać inny zgodny katalog współdzielonej wersji z podkatalogiem `bin`. Sam systemowy FFmpeg lub kompilacja statyczna nie zapewniają DLL potrzebnych TorchCodec 0.7.

W repozytorium źródłowym AMD przed przygotowaniem lub naprawą ustaw
`$env:EWP_LOCAL_ACCELERATOR='amd'`. Diagnostykę, przygotowanie modeli i program uruchamiaj przez
`uv run --locked --no-sync`. Zwykła synchronizacja uv może zastąpić biblioteki HIP bazowym pakietem
NVIDIA; wtedy ponów przygotowanie lub naprawę AMD. Powyższe polecenia bez tej zmiany opisują
bazowy wariant NVIDIA. [Procedura AMD](https://github.com/Polikles/ewp-transcripts/blob/main/docs/AMD_EXPERIMENTAL.md).

Przy pierwszym uruchomieniu tło pustego okna odpowiada jasnemu/ciemnemu motywowi Windows.
Potem używa zapisanego motywu programu; wybór systemowy nadal podąża za Windows. Tło ładowania
i pustego okna przy zamykaniu pozostaje w tym motywie. Wyśrodkowany komunikat zapisu/zamykania
zachowuje kontrastowy wygląd. Przywracanie lewej i prawej połowy ekranu jest potwierdzone w pracy.

## Naprawa

Zapisz pracę i zatrzymaj GUI, a następnie uruchom:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup-windows.ps1 -Repair
uv run --locked transcriber doctor --test-speech-runtime
```

Przywraca to przypięte TorchCodec i pyannote oraz prywatny FFmpeg. Przy błędach CUDA, cuDNN i Visual C++ zachowaj diagnostykę zamiast losowo wymieniać pakiety. Nie zastępuj przypiętych współdzielonych bibliotek wersją FFmpeg 8 lub nowszą. Zwykła aktualizacja to `git pull` i `uv sync --locked`. Działająca instalacja nie wymaga regularnej reinstalacji.

Modele zwykle są w `%USERPROFILE%\.cache\huggingface`. Ścieżki typu `C:\Users\name\Podcast files\Żółć.wav` pozostają natywne. Wybieraj zwykłe katalogi użytkownika; katalogi systemowe i cele dowiązań są blokowane. Profil nie kopiuje nagrań: przenoś katalogi mediów i wyników osobno i sprawdzaj brakujące ścieżki.

Przy błędzie starego przygotowania modeli `Blocked import of regex` zaktualizuj kod i powtórz to samo polecenie. Obecny etap danych językowych działa w izolowanym procesie poza repozytorium. Nie trzeba wyłączać zabezpieczeń NLTK. Właściciel przetestował instalację, pracę lokalną i chmurową oraz ponowne uruchomienie na Windows 11 x64 z RTX 3090. To nie jest kwalifikacja każdego komputera.

## Eksperymentalny filtr prywatności głównego okna

W Ustawienia i informacje > Prywatność i telemetria okno Windows ma przełącznik blokowania
połączeń zewnętrznych głównego procesu przeglądarki. Ta paczka testowa uruchamia się z filtrem
wyłączonym. Zmiana wymaga uprawnień administratora z TEGO SAMEGO konta Windows. Po włączeniu
zapisz pracę i uruchom EwP ponownie; wyłączenie najpierw usuwa własną blokadę połączeń.
Przycisk Sprawdź stan filtra sprawdza konfigurację. Jeśli stanu nie można potwierdzić, użyj
Spróbuj wyłączyć filtr. Wersja przeglądarkowa nie ma tego przełącznika.

Ustawienie dotyczy pasujących okien EwP na tym komputerze. Procesy pomocnicze, usługi Windows
i połączenia Pythona/chmury pozostają poza zakresem; to nie gwarancja zerowego ruchu sieciowego.
Kandydat wymaga Windows11 24H2+ i zgodnych składników oraz ustawień zabezpieczeń systemu.
Zachowuje zwykły profil oraz aktualizacje Evergreen. Aktualizacja i naprawa zachowują ustawienie.
Odinstalowanie oraz przywrócenie wersji bez tej funkcji najpierw usuwają własny filtr i mogą
prosić o UAC z tego samego konta. Anulowana lub nieudana procedura zatrzymuje usuwanie przed
skasowaniem pliku programu umożliwiającego ponowienie sprzątania.

Zwykły odczyt sprawdza własną regułę, profile zapory i plik polityki. Jeśli Windows odmawia
odczytu aktywnych polityk, program informuje o ograniczeniu i pokazuje przycisk „Sprawdź
politykę z uprawnieniami administratora”. Jest to dobrowolny odczyt z UAC, bez zmiany filtra.
Zwykłe uruchomienie nie podnosi uprawnień. Wynik pełnej kontroli dotyczy chwili jej wykonania;
późniejsze odświeżenie ponownie pokazuje zakres odczytu zwykłego użytkownika.

Po zaakceptowaniu uprawnień Windows wyświetla się okno postępu zgodne z motywem EwP.
Przy zmianie filtra pokazuje „Stosowanie zmian, proszę czekać…”, a przy samym sprawdzeniu
„Sprawdzanie filtra, proszę czekać…”. Okno zamyka się po zakończeniu operacji lub błędzie
i przywraca dostęp do programu. Anulowanie UAC zachowuje dotychczasowe ustawienie.
