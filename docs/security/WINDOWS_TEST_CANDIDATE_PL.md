# Testy Windows — EwP 0.26.5

Lokalna, niepodpisana paczka z poprawką zapisu po opróżnieniu outputs i dokładniejszą diagnostyką
procesów WebView2. Bez push/Actions/public release. Raport/polityka pozostają niezatwierdzone.
Wersje bibliotek ML i modeli są niezmienione; wcześniejsze testy zachowują swoje wyniki.

## Co już sprawdzono

- 0.26.4: aktualizacja, przycisk telemetrii, rzeczywiste lokalne large-v2 i zamknięcie/restart działają
  według właściciela. Raport instalacji potwierdził dane językowe i syntetyczne ASR/PL+EN/mówcy.
- FFmpeg7.1.5: wszystkie11 sum potwierdzone w poprzednim probe; instalator sprawdza sumy przed
  ponownym użyciem. Nie kasuj plików, by wymuszać ponowne pobieranie.
- Pomiar180s:15 procesów; Python/native host tylko loopback w próbkach; WebView2 miał publiczne
  połączenia HTTPS. Oba adresy są w rejestracji Microsoft. Cel/treść i konkretna instancja pozostają
  niewyjaśnione. Stary raport nie zawierał drzewa procesów/identyfikatora przeglądarki EwP.
- Pełna aplikacja po odłączeniu internetu: NIE WYKONANO, odłożone z powodu bieżącej pracy.

## 1. Instalator / aktualizacja

Rozpakuj cały ZIP, zachowując pliki i SHA256SUMS.txt. Opcjonalny krótki self-test kreatora:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\testy\Invoke-EwPWindowsChecks.ps1 -SetupOnly
```

W0.26.5 poprawiono także modelowe fixtures: test nie powinien zależeć od Twojego cache HF.
Przy FAIL prześlij ZIP z dokładnym komunikatem do przeglądu; nie usuwaj instalacji ani modeli.
Nie powtarzaj self-testu starszego0.26.4 w oczekiwaniu innego wyniku.

Uruchom EwP-Setup-0.26.5.exe i wybierz **Aktualizuj**, zachowując dotychczasową lokalizację.
Nie trzeba odinstalowywać ani pobierać modeli ponownie. Automatyczny etap modeli w instalatorze
pozostaje; nie powtarzaj dodatkowo ciężkiego `-TestLocalWorkflow`. Zachowaj raport instalacji.
Przygotowanie językowe i syntetyczny test wydłużają instalację, zwiększając gotowość offline;
nie są gwarancją wszystkich zachowań bibliotek producentów.

## 2. Zapis przy zamykaniu

Sprawdź wersję0.26.5. Brak pliku stanu pracy w wybranym folderze nie powinien wyłączać autozapisu
ani wymuszać ręcznego „Zapisz bieżący stan pracy”. Aplikacja odtwarza brakujący checkpoint;
istniejący, lecz niewczytywalny zapis zachowuje i tworzy osobny zapis bieżącej pracy.
Usunięte nagrania/transkrypcje nie zostaną odtworzone z niczego. Brakujące stare odwołania są
pomijane w nowym zapisie; nie omijamy błędów uprawnień, niedozwolonych ścieżek ani błędów zapisu.

Nie czyść ponownie swojego rzeczywistego outputs na potrzeby testu. Użyj osobnego pustego katalogu
testowego, dodaj krótki materiał i zamknij/otwórz bez ręcznego zapisu. Jeśli chcesz powtórzyć przypadek
usunięcia, usuń tylko testowy plik `*.workspace.json` w tym katalogu po zamknięciu programu, następnie
uruchom ponownie. Nie usuwaj zapisów prawdziwej pracy. Zanotuj jedynie PASS/FAIL i komunikat.

## 3. Powtórzenie obserwacji połączeń z lepszym przypisaniem

Pozostaw internet włączony. Otwórz EwP0.26.5 i przygotuj krótki lokalny materiał, bez chmurowej
korekty/tłumaczenia. W PowerShell w rozpakowanej paczce uruchom (podstaw aktualny folder):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\testy\Invoke-EwPWindowsChecks.ps1 -InstallRoot 'D:\tranzkribtz' -ObserveSeconds 180
```

Po `Now start the local transcription` uruchom kolejkę. Skrypt nie odłącza sieci, nie zmienia zapory,
nie wysyła płatnych zapytań i bez ciężkiej flagi nie ładuje modeli po raz drugi. Zapisuje prywatne
metadane procesów/relacji/czasów oraz adresy TCP; native probe dodaje PID hosta i przeglądarki EwP.
Nie pobiera command lines, profilu przeglądarki, dumpów, kluczy, audio ani tekstu transkrypcji.
Rozdziela brak połączeń od błędów odczytu. Próbkowanie nadal może przeoczyć krótkie TCP/UDP/usługi.
Nie musisz sam interpretować adresów — prześlij ZIP do przeglądu na VM.

## 4. Wyniki i odłożona próba offline

Wyślij najnowszy ZIP wyników i raport instalacji do incoming/windows-0.26.5 na VM. Uzupełniaj tylko
wykonane obserwacje; punkty2/3 starej checklisty analizujemy automatycznie z raportów. Checklistę
edytuj W FOLDERZE WYNIKOW, nie w oryginalnym testy/ (kontrola sum). Skrypt można uruchomić ponownie
bez ObserveSeconds/heavy flags, aby spakować uzupełnioną checklistę.

Jeśli Pulpit jest synchronizowany z OneDrive, dodaj np. `-ReportDirectory 'D:\EwP-prywatne-wyniki'`.
Wyniki są prywatne; nie dołączaj nagrań, transkrypcji, kluczy, work-state, profili ani dumpów.
Pełny test po odłączeniu sieci pozostaje odłożony. Nie odłączaj komputera potrzebnego do pracy;
nie zamieniamy tego braku testu w PASS. Wersja EN raportu jest nadal pierwsza; PL/polityka EN+PL
powstaną po akceptacji EN, a attestations/release później.
