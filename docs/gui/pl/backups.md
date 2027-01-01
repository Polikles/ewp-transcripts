# Kopie zapasowe i przenoszenie pracy

Profil, słownik i zapisany stan pracy zawierają różne dane. Eksport profilu przydaje się do przenoszenia ustawień, ale nie jest kopią nagrań ani wyników transkrypcji.

## Profile

Lokalny profil znajduje się w `profiles/<nazwa profilu>.json` obok katalogu instalacji `outputs`. Nazwa `Profil_DS` daje plik `profiles/Profil_DS.json`. Domyślna nazwa korzysta z `user-profile.json`. Zapis pod inną nazwą zachowuje osobny profil; zapis pod tą samą nazwą aktualizuje ten plik, więc nie tworzy historii kopii. Znaki niedozwolone w nazwach Windows są zastępowane, a w razie potrzeby krótki przyrostek zapobiega kolizjom nazw. Nazwa wewnątrz dokumentu pozostaje bez zmian.

Profil zawiera preferencje, własne palety, nazwane lokalizacje, wpisy katalogu zapisanej pracy i ustawienia workflow. Przy zaznaczonym **Dołącz słowniki do profilu** zawiera też dostępne lub wskazane wersje słowników. Nie zawiera nagrań, plików transkrypcji i wyników, kluczy API, zgód na przetwarzanie ani działających procesów. Wpisy katalogu nadal odwołują się do plików, które trzeba skopiować osobno.

Jeśli kilka katalogów zawiera ten sam obszar pracy, profil obejmuje jego najnowszy zapis.
Różne kopie o identycznej dacie zapisu pozostają osobnymi, rozróżnialnymi pozycjami.
Import starszego profilu tak samo porządkuje powtarzające się kopie. Pliki w katalogach lokalnych
nie są usuwane, a istniejący lokalny zapis jest zachowywany zamiast nadpisywany.

Aby przenieść profil:

1. Zapisz pracę. W Ustawienia i informacje podaj nazwę profilu, wybierz dołączenie słowników i użyj **Eksportuj profil**. Zachowaj pobrany JSON z nazwą profilu w folderze kopii z datą.
2. Na drugim komputerze zainstaluj EwP i wybierz ten JSON przez **Importuj profil**. Zostanie on również wybrany jako lokalnie zapisany profil. Aby zmienić używany profil, zaimportuj inny nazwany JSON; **Wczytaj zapisany profil** przywraca ostatnio wybrany zapis.
3. Sprawdź preferencje i dostępność słowników. Klucze skonfiguruj osobno dla docelowego konta Windows, a zgody na przetwarzanie potwierdź ponownie. Przed wczytaniem powiązanej pracy skopiuj jej nagrania i wyniki.

Możesz też skopiować cały katalog `profiles` przy zamkniętym EwP. Potem zaimportuj wybrany JSON; samo skopiowanie folderu nie wybiera profilu do wczytania. Po migracji może pozostać wcześniejszy `user-profile.json`, żeby nie usuwać istniejących kopii.

## Słowniki

Domyślna biblioteka to `dictionaries` obok `outputs`. Przykład: `dictionaries/ethics-in-the-loop/correction-pl/ethics-in-the-loop-pl-v2.json`. Wersje do tłumaczenia używają katalogu np. `translation-pl-en`. Nazwa pliku zachowuje ID wersji. Krótki przyrostek odróżnia zachowane wersje o kolidujących nazwach; pełne hashe pozostają w metadanych.

JSON słownika zawiera zakres projektu i języka, zatwierdzone terminy oraz, zależnie od formatu, odrzucone decyzje lub konwencje ręczne. Nie zawiera nagrań ani kluczy API. Przy przenoszeniu istniejącej wersji zachowaj dokładną treść pliku i ID; przy edycji nadaj nowy ID.

Aby przenieść jedną wersję, wybierz ją w Słownikach, użyj **Eksportuj słownik**, a na drugim komputerze **Dodaj plik słownika**. Możesz też przy zamkniętym EwP skopiować całą bibliotekę, włącznie z `.edits` i wcześniejszymi podkatalogami, do docelowej biblioteki. Uruchom EwP ponownie lub odśwież listę. Zachowaj także osobno skonfigurowaną bibliotekę. Identyczna wersja pojawia się na liście raz; stare katalogi hashy mogą pozostać, bo zapisana praca nadal odwołuje się do ich ścieżek. Nie usuwaj ich, dopóki korzystasz z tych odwołań. Słownik wybierz jawnie w korekcie lub tłumaczeniu; import nie włącza go globalnie.

## Zapisana praca, nagrania i wyniki

Plik zapisu ma nazwę np. `zadanie--<UUID>.workspace.json`. Wiersz **Plik zapisanej pracy** w Zapisana praca i porządkowanie pokazuje jego rzeczywistą lokalizację. Skopiuj `workstate/` i `intermediate/` z folderu stanu aplikacji oraz własne katalogi zapisów. Początkowy stan odzyskiwania i lokalne katalogi mogą też znajdować się w `work-state/gui-workspaces`.

Jeśli używasz opcji **Nowy projekt**, uwzględnij katalog `workstate/` w folderze stanu aplikacji (zwykle `work-state/workstate/` w zarządzanej instalacji Windows). Skopiuj też folder wyników i oryginalne nagrania. Po wybraniu plików w oknie Windows program zapisuje odwołania do oryginałów.

Stan pracy zapisuje wejścia, grupowanie i opcje, plany przed dodaniem do kolejki, odwołania do zadań oraz punkty zapisu weryfikacji. Nie jest samodzielnym archiwum nagrań i wyników. Aby kontynuować na drugim komputerze, skopiuj:

- JSON stanu pracy lub cały wybrany katalog zapisów.
- Kompletne powiązane foldery wyników, w tym ukryty `.ewp-gui-sources`, katalogi weryfikacji i punktów zapisu, propozycje korekty/tłumaczenia oraz stan wznawiania odpowiedzi modeli.
- Oryginalne nagrania i zewnętrzne canonical JSON lub rewizje, do których nadal prowadzą odwołania spoza tych folderów.
- Osobno wybrane katalogi weryfikacji, eksportów i słowników.

W miarę możliwości zachowaj oryginalne ścieżki bezwzględne, włącznie z literą dysku. Po instalacji EwP odtwórz pliki, w razie potrzeby zaimportuj profil, wybierz skopiowany katalog zapisów i jawnie wczytaj pracę. Przed uruchomieniem czegokolwiek sprawdź listę nagrań, źródło i rewizję, katalogi wyników oraz słowniki. Brakujące lub zmienione ścieżki są zgłaszane zamiast cichej podmiany. Jeśli ścieżki muszą się zmienić, odtwórz oczekiwane lokalizacje albo ponownie wybierz pliki w GUI; import profilu nie przenosi automatycznie wszystkich odwołań do nagrań i wyników. Istniejący canonical JSON możesz zaimportować i kontynuować weryfikację bez ponownego ASR.

## Pełna kopia zapasowa

Zachowaj osobną kopię sprzed aktualizacji na wypadek powrotu do poprzedniej wersji. Starsze wersje bez obsługi formatu 6 nie otworzą zapisu w tym formacie, używanym dla wybranych grup ścieżek i niedokończonych identyfikatorów nagrań.

1. Zakończ lub zatrzymaj kolejkę, zapisz bieżącą pracę i edycję, zamknij EwP normalnie i poczekaj na zakończenie programu.
2. Skopiuj `profiles`, `dictionaries`, `work-state` i kompletne `outputs` do folderu kopii z datą. Uwzględnij pliki ukryte. Dodaj wybrane zewnętrzne katalogi zapisów, danych i bibliotek oraz nagrania i wyniki wskazywane spoza tych folderów.
3. Trzymaj te kopie razem. Przy odtwarzaniu na tej samej maszynie i pod tymi samymi ścieżkami najpierw zamknij EwP, potem skopiuj dane z powrotem. Na innej maszynie zainstaluj EwP osobno, zachowaj ścieżki i wykonaj opisane wyżej kroki importu i wczytania.
4. Otwórz przykładową zapisaną pracę i sprawdź powiązane audio, źródło, rewizje i słowniki, zanim usuniesz oryginalną kopię. Sam poprawny import profilu nie sprawdza kompletności całego backupu.

`work-state` zawiera lokalne informacje odzyskiwania i katalogów oraz wybór ostatniego profilu. Przydaje się do pełnego odtworzenia pod tymi samymi ścieżkami; import nazwanego profilu nie wymaga kopiowania tego selektora. Kluczy dostawców nie ma w tych przenośnych plikach — skonfiguruj je osobno. Modele, środowiska Pythona i foldery wersji programu można zainstalować ponownie, więc nie są wymagane w kopii danych pracy. Ollama i jej modele stanowią osobną instalację. Profile i dane pracy są zwykłymi, nieszyfrowanymi plikami i mogą ujawniać terminy projektu oraz lokalne ścieżki; odpowiednio przechowuj ich kopie.

Przy instalacji w chronionym katalogu dane znajdują się w dotychczasowej lokalizacji bieżącego użytkownika, zwykle `%LOCALAPPDATA%/ewp-transcripts/installations/<installation-hash>/`. Wersja przeglądarkowa bez instalatora przechowuje profile i słowniki w katalogu stanu EwP danego użytkownika. Korzystaj ze ścieżek biblioteki i zapisanej pracy pokazanych w GUI oraz sprawdź miejsce eksportu profilu, zamiast zakładać, że każda instalacja używa przykładowego dysku.
