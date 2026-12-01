# Testy Windows — EwP 0.26.6: self-test potwierdzony

Wynik z Windows otrzymano i sprawdzono 2026-12-01: PASS, kod0, zweryfikowane sumy paczki,
50 opisanych grup zgodnych z kodem buildu. Nie trzeba powtarzać self-testu ani aktualizować
działającego programu0.26.5. Raport EN v7 pozostaje szkicem do przeglądu, bez push/Actions.

## 1. Wykonany self-test — odniesienie do procedury

Polecenie użyte przez właściciela, zachowane jako dokumentacja wykonanej próby:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\testy\Invoke-EwPWindowsChecks.ps1 -SetupOnly
```

ZIP wyników trafił do incoming/windows-0.26.6; raport potwierdza pełny self-test natywnego
kreatora, komunikację uwierzytelnionego procesu i sprawdzenie uprawnień katalogu testowego.
Test używa syntetycznych scenariuszy i nie instaluje programu ani modeli. Nie potwierdza
rzeczywistego przejścia przez UAC, pełnej pracy aplikacji offline ani braku ruchu WebView2.
Brakujące potwierdzenie zapisu przy zamykaniu nie wynika z pustej checklisty — punkt3 poniżej.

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
Nie odłączaj komputera potrzebnego do pracy. Raport EN v7 pozostaje szkicem: akceptacja EN
poprzedza PL i politykę EN/PL, a dopiero później attestations/przygotowanie publikacji.
