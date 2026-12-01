# Testy Windows — EwP 0.26.6: poprawka self-testu instalatora

Lokalna, niepodpisana paczka. Bez push/Actions/public release. Nie trzeba teraz aktualizować
działającego programu0.26.5 ani ponownie pobierać modeli. Następny krok to tylko punkt1.

## 1. Powtórz krótki self-test

Rozpakuj cały nowy ZIP do osobnego katalogu; zachowaj SHA256SUMS.txt i podkatalog testy.
Nie kopiuj pojedynczego skryptu do starszej paczki. W nowym katalogu uruchom:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\testy\Invoke-EwPWindowsChecks.ps1 -SetupOnly
```

Nie uruchamiaj go jako administrator. Test ma działać na zwykłych uprawnieniach i nie powinien
wyświetlać UAC ani instalować/usuwać programu lub modeli. Tymczasowe okna kreatora są normalne.
Prześlij wynikowy ZIP do incoming/windows-0.26.6 na VM, także przy FAIL. Nowy raport podaje etap
self-testu; błędy startu brokera zawierają kod zakończenia i ograniczony kod diagnostyczny, bez sekretów.
Nie odinstalowuj aplikacji ani nie czyść modeli z powodu FAIL.

Przyczyna wcześniejszego błędu: syntetyczny test uruchamiał proces bez UAC, lecz przygotowywał
katalog z uprawnieniami administratora. Test używa teraz prywatnego katalogu użytkownika i sprawdza
jego ACL w uwierzytelnionym procesie. Rzeczywista operacja administratora nadal używa chronionego
katalogu systemowego. Sam PASS tego testu nie potwierdza przejścia przez UAC.

## 2. Czego nie trzeba powtarzać

- Aktualizacja do0.26.5 została zgłoszona jako udana; brak zapisanego raportu instalacji nie wymaga
  ponownej instalacji. Nie mamy jednak z niej dodatkowego potwierdzenia etapów przygotowania modeli.
- Probe0.26.5: PASS; zgodne wersje Pythona/bibliotek i wszystkie11 sum FFmpeg7.1.5.
- Pomiar sieci0.26.5:34 rundy,182,32s,15 procesów,444 zapytania,0 błędów odczytu. Nie wymaga
  kolejnej transkrypcji z identycznym pomiarem, bo konfiguracja aplikacji/WebView2 nie została zmieniona.
- Nie trzeba ponownie uruchamiać ciężkiego TestLocalWorkflow ani testu magazynu kluczy.

Nowy pomiar potwierdza: publiczne HTTPS należały do WebView2 uruchomionego przez EwP. To nie jest
wniosek o Slacku ani Office. Cel i treść połączeń pozostają nieznane. Python i natywne okno miały
tylko loopback w zapisanych próbkach; próbkowanie może pominąć krótkie TCP, UDP i odrębne usługi.
Znane opt-outy nie są zaporą dla całego runtime. Nie obiecujemy braku ruchu ani wycieku/nie-wycieku.

## 3. Zapis pracy — tylko jeśli jeszcze nie sprawdzony

W działającym0.26.5 potwierdź zamknięcie/ponowne otwarcie bez ręcznego „Zapisz bieżący stan pracy”.
Jeśli trzeba powtórzyć przypadek usunięcia zapisu, użyj OSOBNEGO katalogu testowego; po zamknięciu
usuwaj tylko testowy *.workspace.json, nigdy dane prawdziwej pracy. Dodaj krótki plik bez uruchamiania
transkrypcji, zamknij/otwórz i zanotuj, czy stan wrócił bez błędu. Nie usuwaj prawdziwego outputs.
Nie trzeba instalować0.26.6 do sprawdzenia poprawki obecnej już w0.26.5.

## 4. Prywatność wyników i odłożona próba offline

Wyniki są prywatne. Nie dołączaj nagrań, transkrypcji, sekretów, work-state, profili ani dumpów.
Jeśli Pulpit jest synchronizowany z OneDrive, dodaj np. -ReportDirectory 'D:\EwP-prywatne-wyniki'.
Pełna próba po odłączeniu sieci pozostaje NIE WYKONANA/odłożona podczas bieżącej pracy.
Nie odłączaj komputera potrzebnego do pracy. Raport EN v6 pozostaje szkicem: akceptacja EN
poprzedza PL i politykę EN/PL, a dopiero później attestations/przygotowanie publikacji.
