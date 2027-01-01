# Pliki i eksporty

## Surowe pliki ASR

1. `episode_results.json` to canonical JSON, czyli główne wersjonowane źródło danych: hashe źródeł, modele, słowa z czasami, mówcy i pochodzenie. Zachowaj go bez zmian.
2. `episode_segments.json` to pochodny eksport segmentów do dalszego przetwarzania, domyślnie włączony.
3. `episode_transcript.txt` to czytelny surowy tekst, domyślnie włączony. Ani on, ani segmenty nie oznaczają ręcznego zatwierdzenia.

Po zakończeniu transkrypcji EwP domyślnie zapisuje te trzy pliki w folderze `asr/` w katalogu wyników projektu. Jeśli potrzebujesz tylko surowego tekstu, otwórz `asr/episode_transcript.txt`. Jest gotowy bez dodatkowego eksportu.

### Dlaczego mam dwa pliki TXT?

**Eksport wyników ASR** w kolejce tworzy pliki w wybranych formatach w osobnym folderze `exports/asr/`. EwP korzysta z zapisanego wyniku JSON bez ponownego rozpoznawania mowy. Domyślnie zaznaczone są **TXT** i **SRT**, więc w `exports/asr/` może powstać drugi, identyczny TXT. Jeśli potrzebujesz tylko napisów, odznacz **TXT** i wybierz format napisów. Plik w `asr/` pozostanie bez zmian.

Konfiguracja może wyłączyć automatyczny zapis plików pochodnych albo dodać surowe SRT/VTT. Ukończony wynik z pasującą sygnaturą źródeł jest pomijany, chyba że jawnie wymusisz nową wersję. Wymuszenie nie nadpisuje poprzednich wyników i nie omija sprawdzeń źródeł.

`*_results.partial.json`, `*_results.running.json` i `*_results.failed.json` opisują stan przetwarzania lub błąd, a nie gotową transkrypcję. USER_CANCELLED oznacza anulowanie. Zachowaj szczegóły awarii do diagnostyki; usunięcie tych plików nie naprawia dostawcy ani bibliotek. Jawne ponowienie zaczyna przerwane przetwarzanie od początku.

## Katalogi weryfikacji i publikacji

Zaznacz ukończone nagrania w kolumnie **Stan**. Zaznaczenie pozostaje po zmianie etapu.
W **Opcjonalnej korekcie** i **Weryfikacji** możesz użyć przycisku **Zaznacz wszystko** lub **Odznacz wszystko**.

- **Eksport wyników ASR** w etapie 1 i 2 wymaga potwierdzenia pominięcia korekty i wyboru formatów. Pliki trafiają do `exports/asr`.
- **Eksport wyników po korekcie LLM** w etapie 2 jest dostępny, gdy przynajmniej jedno zaznaczone nagranie ma zapisaną propozycję LLM. Pliki trafiają do `exports/unverified`.
- **Eksport bez ręcznej korekty** w etapie 3 korzysta z ostatniej korekty LLM dla każdego nagrania, które ją ma. W pozostałych przypadkach korzysta z ASR. Raport wskazuje źródło dla każdego nagrania.
- **Eksport zbiorczy po korekcie** w etapie 3 korzysta z ostatniej zatwierdzonej wersji każdego nagrania. Potwierdź ręczną weryfikację i kliknij **Zapisz i przygotuj do eksportu**. Sam szkic lub podgląd nie odblokuje pierwszego eksportu. Pliki trafiają do `exports`.

Gdy tylko część zaznaczonych nagrań ma wymaganą korektę, przed eksportem zobaczysz, ile z nich jest gotowych.
Pozostałe nagrania zachowają zaznaczenie. W raporcie sprawdź zapisane pliki, pominięcia i błędy.

Program umieszcza szkice, rewizje, propozycje i audyty w `intermediate/` w katalogu stanu aplikacji, także przy własnym folderze wyników. Zweryfikowane eksporty transkrypcji i tłumaczeń trafiają do wspólnego `exports/` w folderze wyników. Ścieżki zaawansowane i wcześniejsze kolejki mogą nadal korzystać z poprzednich lokalizacji.

Edytowalny szkic jest punktem zapisu. Zatwierdź lub Zastosuj w GUI zapisuje i sprawdza go. Zapisz i przygotuj do eksportu tworzy niezmienną rewizję lub tłumaczenie po ręcznej weryfikacji. Dopiero osobna czynność eksportu generuje pliki końcowe. Istniejące publikacje pozostają niezmienne; kolejne wersje otrzymują odrębne ID i nazwy.

## Formaty

W transkrypcji TXT pusta linia oddziela akapity po pauzie co najmniej 2,5 sekundy, po pięciu
zdaniach lub przy granicy 120 słów. EwP zachowuje kolejność słów i oznacza zmianę mówcy.
Przy długich nazwach skraca część nazwy pliku wynikowego i dodaje krótki identyfikator.
Jeśli sam katalog jest zbyt głęboki, wybierz krótszą ścieżkę przed uruchomieniem kolejki.

### Dopisek na końcu nagrania

Model może dopisać zdanie „Napisy stworzone przez społeczność Amara.org”. EwP pomija je
w surowych eksportach tylko wtedy, gdy jest to cały ostatni fragment bez mówcy i bez nakładania
głosów, oddzielony co najmniej pięcioma sekundami od poprzedniego tekstu. Komunikat w kolejce
wskazuje czas. Oryginalny plik `*_results.json` i tekst do korekty zachowują ten fragment.
Odsłuchaj go i usuń dopisek z korekty, jeżeli go nie słychać. Eksport zatwierdzonej wersji
zawsze uwzględnia Twoją decyzję.

### Wybór pliku

TXT zawiera czytelny tekst. SRT i VTT to napisy z czasami; wybierz format wymagany przez miejsce publikacji. YTT to YouTube srv3 z kolorami mówców z wybranej palety. HTML udostępnia dostępny zsynchronizowany eksport transkrypcji; prezentacja na platformie i opcjonalne podłączenie mediów są osobne od rozpoznania. Wybieraj formaty oferowane dla obecnego źródła, rewizji lub tłumaczenia. Nie każdy format ma zastosowanie do każdego polecenia.

Podział sekcji i bloków edytora służy ręcznej korekcie. Generator napisów korzysta z czasów słów i reguł układu, a nie z zasady jeden blok edytora = jeden napis. Eksport nie wymyśli czasów dla odpowiedzi chmurowej bez znaczników słów. Przed publikacją sprawdź rzeczywiste wyświetlanie, zwłaszcza palety, na docelowej platformie.

## Pobieranie, odświeżanie i kopia zapasowa

Pobieranie zapisanych eksportów zwraca dokładny zapisany plik ze sprawdzeniem tożsamości i hashy. Eksporty pozostają też w wybranym katalogu docelowym. Odświeżanie sprawdza, czy już istnieją. Nie generuje ich ponownie i nie wywołuje ASR ani LLM. Tłumaczenia znajdują się w `exports`. Eksport zmienionej palety tworzy nowy YTT i nie zmienia wcześniej pobranego pliku.

W kopii zapasowej zachowaj canonical JSON, zweryfikowane rewizje i tłumaczenia, audyty, słowniki oraz eksporty, razem z ukrytymi trwałymi źródłami i manifestem pracy zapisanym osobno. Sam profil lub obszar pracy nie jest pełną kopią projektu.
