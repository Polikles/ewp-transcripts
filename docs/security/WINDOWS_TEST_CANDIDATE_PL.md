# Testy Windows — EwP 0.26.4

To lokalny, niepodpisany kandydat do sprawdzenia poprawek bezpieczeństwa i pracy offline.
Nie jest wydaniem publicznym. Nie było push ani GitHub Actions. Raport i polityka pozostają
niezatwierdzone; kolejny raport EN powstanie po wynikach tych testów. Modele/rodzina ML są te same.

## Po potwierdzonym działaniu 0.26.4 — 2026-12-01

Aktualizacja, przycisk telemetrii, rzeczywista transkrypcja lokalna large-v2 i zamknięcie/ponowne
otwarcie zostały potwierdzone przez właściciela. Raport instalacji potwierdza przygotowanie danych
językowych i wykonanie syntetycznych testów ASR, wyrównania PL/EN i diarizacji. Powtórzenie
`-SetupOnly` nie jest potrzebne do kontynuacji tych sprawdzeń.

| Punkt w WYNIKI-RECZNE.txt | Jak sprawdzamy / co pozostało |
|---|---|
| 2 — FFmpeg | Automatycznie: poprzedni raport potwierdził wszystkie11 sum plików7.1.5. Raport aktualizacji0.26.4 nie pokazuje nowego pobierania; gotowe środowisko zostało zachowane. Podstawowy probe może ponownie sprawdzić aktualne sumy. Nie wymuszamy pobierania przez kasowanie plików. |
| 3 — dane językowe / modele | Automatycznie w instalatorze; najnowszy raport potwierdza przygotowanie i zakończenie testów po etapach ASR, alignment_pl, alignment_en, diarization. Nie trzeba powtarzać ciężkiego testu ani ręcznie interpretować jego logu. Ocena wyglądu wskaźnika postępu jest osobną obserwacją GUI. |
| 7 — połączenia | Skrypt z `-ObserveSeconds 180` + jedna uruchomiona przez Ciebie lokalna transkrypcja. Internet pozostaje włączony. Prześlij ZIP, a adresy/procesy przeanalizujemy na VM. |
| 6 — odłączona sieć | NIE WYKONANO; odłożone, ponieważ odłączenie koliduje z bieżącą pracą. Syntetyczny test modeli nie zastępuje pełnej pracy aplikacji po odłączeniu internetu. |

Dla punktu7 otwórz EwP i przygotuj krótki materiał z lokalnym ASR (bez chmurowej korekty/tłumaczenia).
W PowerShell w folderze rozpakowanej paczki0.26.4 uruchom — zmień ścieżkę, jeśli jest inna:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\testy\Invoke-EwPWindowsChecks.ps1 -InstallRoot 'D:\tranzkribtz' -ObserveSeconds 180
```

Po komunikacie `Now start the local transcription` kliknij Uruchom kolejkę. Skrypt najpierw
wykona lekki probe plików, potem obserwuje TCP przez3 minuty i zapisze ZIP wyników. Nie uruchamia
instalatora, nie zmienia zapory/sieci i bez `-TestLocalWorkflow` nie powtarza ciężkiego testu modeli.
Nie musisz sam klasyfikować adresów; zapisz tylko, czy transkrypcja trwała podczas obserwacji.
Raport z zerem widzianych procesów nie będzie uznany za pomyślną obserwację. Próbkowanie ma
ograniczenia dotyczące krótkich połączeń, UDP i niezależnych usług systemowych.

Użyj istniejących niezmienionych skryptów z paczki; nie podmieniaj plików wewnątrz niej, bo kontrola
sum to wykryje. Ta aktualizacja instrukcji i skrócenie komunikatu UI są w kodzie na następną paczkę;
już zainstalowana0.26.4 zachowuje dotychczasowe brzmienie komunikatu.

## Wyjaśniony wyjątek self-testu 0.26.4 — 2026-12-01

Przesłany wynik `HF gate initially closed` został przeanalizowany: test zakładał brak modelu,
ale korzystał z rzeczywistego cache komputera. Przy kompletnym pobranym pyannote poprawnie nie
potrzeba tokenu, co przeczyło założeniu testu. To **ten konkretny wyjaśniony błąd testu**:
można kontynuować przez **Aktualizuj0.26.4**, zachowując istniejącą instalację i modele. Nie
instaluj od zera ani nie czyść cache w celu naprawienia tego testu. Inne wyniki FAIL nadal
wymagają przeglądu. Poprawka izolacji testu jest w kodzie Unreleased, nie w starej paczce;
nie należy oczekiwać PASS po ponownym uruchomieniu tego samego EXE z tym samym cache.

## Poprawki po Twoich wynikach 0.26.3

Poprzedni test instalatora miał **FAIL**, a syntetyczny test modeli miał **PASS**. Wyniki dotyczą
różnych warstw. Poprawiono inicjalizację GUI (backend odpowiadał, ale skrypt strony przerywał pracę),
izolację testu instalatora od istniejącej instalacji, jawny wynik w terminalu oraz rozmiar/retencję.

Zacznij od krótkiego testu instalatora. Jeśli jest PASS, **zaktualizuj istniejącą0.26.3 do0.26.4**;
nie odinstalowuj i nie pobieraj modeli ponownie. Sprawdź przede wszystkim nawigację, wersję,
ustawienia telemetrii i normalne zamknięcie. Dopiero gdy GUI działa, kontynuuj kroki4–6.
Ciężkiego testu syntetycznego z kroku3 nie trzeba powtarzać: na Twojej RTX3090 przeszedł,
a rodzina ML i zasoby są niezmienione. Wystarczy skrypt bez `-TestLocalWorkflow`.

Aktualizacja zachowuje bieżące środowisko i jedną poprzednią wersję do rollbacku. Usuwa starsze
zarządzane środowiska, zachowując dopisane pliki użytkownika. Modele i wyniki są odrębne.
Szacowany rozmiar w Windows uwzględnia rollback/cache/modele, ale liczy hardlinki tylko raz;
właściwości folderu mogą nadal sumować te same pliki przy każdej ich nazwie.

## Co pobrać

Pobierz **EwP-Windows-security-tests-0.26.4.zip** i rozpakuj całość. W środku są instalator EXE,
folder `testy`, instrukcja, sumy SHA-256, dane kompilacji i techniczny materiał EN do raportu.
Nie uruchamiaj skryptów wewnątrz podglądu ZIP. Nie potrzeba konta GitHub ani ręcznego pobierania kodu.
Skrypt przed testem sprawdza pliki paczki według SHA256SUMS.txt; pozostaw je w oryginalnym układzie.
Instalacja zależności/modeli wymaga internetu; późniejsze lokalne przetwarzanie ma działać offline.

Zwykły terminal PowerShell wystarczy. Administrator nie jest domyślnie potrzebny do skryptów.
`-ExecutionPolicy Bypass` dotyczy pojedynczego uruchomienia; nie zmienia trwałej polityki systemu.
Skrypty nie zmieniają zapory, sieci, ustawień diagnostyki Windows ani praw dostępu.

## 1. Krótki test instalatora

W terminalu otwartym w rozpakowanym folderze:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\testy\Invoke-EwPWindowsChecks.ps1 -SetupOnly
```

Pojawią się okna testowe instalatora, które powinny same się zamknąć. Test nie instaluje aplikacji
ani modeli. Wynik powinien mieć `PASS`. Przy `FAIL` zachowaj ZIP wyników i prześlij go do przeglądu;
nie trzeba wtedy przeprowadzać pozostałych testów za wszelką cenę.

## 2. Aktualizacja lub instalacja

Uruchom **EwP-Setup-0.26.4.exe**. Przy istniejącej instalacji wybierz **Aktualizuj** i tę samą lokalizację.
Program powinien zachować pracę i istniejące modele. Po aktualizacji zachowuje jedną poprzednią wersję programu do przywrócenia. Nie odinstalowuj poprzedniej wersji tylko na
potrzeby tego testu. Świeżą instalację sprawdź, jeśli akurat wykonujesz ją na osobnym środowisku.

Sprawdź:

- automatyczny test komputera, prawidłowe wykrycie instalacji;
- aktualizację starszego FFmpeg do 7.1.5 i przygotowanie Python3.12.16;
- zachowanie kompletnych modeli, brak zbędnego HF tokenu/redownloadu;
- przygotowanie danych językowych, a następnie osobny test modeli offline z postępem per model.
  Ten etap może potrwać kilka minut. Używa ciszy syntetycznej, nie Twoich nagrań.
  To świadomy kompromis: dłuższa instalacja zwiększa szansę pracy w pełni offline po jej zakończeniu;
  nie gwarantuje wszystkich ścieżek bibliotek producentów;
- możliwość zapisania raportu instalacji z datą w nazwie. Zachowaj go osobno.

Błąd testowanego modelu powinien zatrzymać etap z instrukcją naprawy. Brak opcjonalnego modelu ma
być opisany jako nietestowany, bez automatycznego pobierania w kolejce. Instalacja wyłącznie chmurowa
powinna pomijać wykonanie modeli lokalnych; to opcjonalny test osobnej instalacji, nie wymóg usuwania
Twojego działającego środowiska.

## 3. Program i dane kontrolne

Uruchom program, sprawdź wersję **0.26.4** i użyj przycisku sprawdzenia telemetrii w ustawieniach.
W natywnym oknie powinien pojawić się także wynik WebView2 oraz informacja, że część diagnostyki
Windows zależy od systemu. Wyłączenie raportów awarii WebView2 nie oznacza wyłączenia całej diagnostyki
Windows. Potem zamknij aplikację, aby nie uruchamiać dwóch prac GPU jednocześnie.

Podstaw swoją rzeczywistą lokalizację instalacji:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\testy\Invoke-EwPWindowsChecks.ps1 -InstallRoot 'D:\TWOJA-INSTALACJA' -TestLocalWorkflow -TestCredentialStore
```

Skrypt sprawdzi tożsamość/wersję kandydata, pliki FFmpeg, syntetyczne dekodowanie, blokadę protokołu
HTTP w parserze mediów oraz test modeli. Test magazynu poświadczeń zapisuje i usuwa losowy **sztuczny**
wpis; nie odczytuje Twojego prawdziwego klucza. Raport nie pobiera nagrań, transkrypcji ani stanu pracy.
Modelowy test syntetyczny nie jest testem jakości rozpoznawania — pełna próba jest w kolejnym kroku.

## 4. Pełna transkrypcja i obserwacja połączeń

Uruchom program i przygotuj krótki własny/dozwolony materiał, z lokalnym ASR, wyrównaniem słów i
mówcami. Wyłącz wybory chmurowych korekt/tłumaczeń. W drugim terminalu:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\testy\Invoke-EwPWindowsChecks.ps1 -InstallRoot 'D:\TWOJA-INSTALACJA' -ObserveSeconds 180
```

Gdy skrypt wyświetli komunikat o obserwacji, uruchom kolejkę. Próbkowanie obejmuje procesy aplikacji
i jej rozpoznane dzieci, także WebView2 poza katalogiem programu. Obejmuje TCP; może przeoczyć krótkie
połączenia, UDP, usługi aktualizacyjne i procesy, których nie udało się przypisać. Brak wpisów nie jest
dowodem braku wszystkich prób połączeń. Adresy w raporcie traktuj jako dane prywatne.

## 5. Rzeczywista praca offline

Po przygotowaniu wszystkich plików zamknij program, odłącz zewnętrzny internet (pozostawiając lokalny
loopback), ponownie go uruchom i przetwórz drugi krótki materiał lokalnie. Sprawdź transkrypcję,
wyrównanie, mówców, odsłuch i eksport. Nie odłączaj maszyny używanej akurat przez Ciebie zdalnie.
Skrypt nie zmieni połączenia ani zapory za Ciebie.

Nie powinno być pobierania brakujących plików. Jeśli czegoś brakuje, oczekiwany jest jasny błąd i
wskazanie naprawy po powrocie online. Zachowaj kod błędu; nie przesyłaj audio/transkrypcji.
Po teście przywróć połączenie. Ten test potwierdza wybrany workflow na Twoim sprzęcie, nie wszystkie
możliwe ścieżki kodu producentów.

## 6. Krótkie regresje i odesłanie wyników

Sprawdź zapis/odtworzenie pracy, kolejkę pozostającą zatrzymaną po przywróceniu i poprawne zamknięcie.
Przy ustawieniach chmurowej korekty/tłumaczenia sprawdź wymaganie wyboru dostawcy i reset tego wyboru
po zmianie modelu. Nie musisz wykonywać płatnej operacji ani wysyłać audio/tekstu w tym teście.
Naprawę/doinstalowanie sprawdź z zachowaniem modeli, jeśli nie wystąpił wcześniejszy błąd.

Na Pulpicie powstaje folder **EwP-Windows-tests-0.26.4**. Uzupełnij tam **WYNIKI-RECZNE.txt** wpisami
PASS / FAIL / NIE WYKONANO i krótkimi uwagami. Nie wpisuj kluczy, nazw nagrań ani tekstu transkrypcji.
Po uzupełnieniu uruchom jeszcze raz skrypt bez ciężkich flag, aby spakował aktualne wyniki:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\testy\Invoke-EwPWindowsChecks.ps1 -InstallRoot 'D:\TWOJA-INSTALACJA'
```

Prześlij na VM **najnowszy EwP-Windows-results-0.26.4-DATA-CZAS.zip** oraz raport instalacji.
ZIP zawiera tylko nazwane raporty testów i ręczną checklistę. Nie zawiera profilu przeglądarki,
zrzutów pamięci, nagrań, transkrypcji ani work-state. Wyniki przejrzę lokalnie przed ewentualnym
włączeniem do raportu. Nie publikuj ich automatycznie w repo.
