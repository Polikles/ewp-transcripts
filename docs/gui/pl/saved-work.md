# Zapisana praca i porządkowanie

Pełną procedurę opisuje [Kopie zapasowe i przenoszenie pracy](backups.md).


Używaj poniższych kroków razem z odpowiadającym im etapem GUI.

1. Wybierz katalog wyników i zapisu: Pozostaw pole puste, aby używać folderu workstate, lub wybierz osobny katalog zapisów i kopii zapasowych.
2. Zapisz bieżący stan pracy: Zapisz bieżący stan pracy przed zatrzymaniem programu. Domyślna nazwa zadania zawiera datę i czas; własna nazwa jest opcjonalna. Zmienione szkice są najpierw zapisywane.
3. Wczytaj zapisaną pracę: Ostatni stan wczytuje się automatycznie. Wybierz inny projekt nad kolejką lub wczytaj zapis z listy. OpenRouter może użyć klucza zapisanego w systemie. Osobno potwierdź zgodę na wysłanie danych do chmury.
4. Sprawdź porządkowanie przed usunięciem: Odśwież spis zarządzanych źródeł i przeczytaj przyczyny zachowania plików przed jawnym porządkowaniem.

## 1. Wybierz katalog wyników i zapisu

Kliknij **Projekt** nad kolejką nagrań, aby otworzyć zapisany projekt. Wybierz
**Nowy projekt**, podaj nazwę i wybierz katalog wyników. Używaj oddzielnego katalogu
wyników dla każdego projektu. Program umieszcza zapisy utworzonych tu projektów
w katalogu `workstate/` w folderze stanu aplikacji. W kopii zapasowej uwzględnij
ten katalog, nagrania źródłowe i katalog wyników. Starsze zapisy pozostają
w dotychczasowych lokalizacjach.

Przed zmianą projektu EwP zapisuje bieżący wybór i otwarte szkice. Jeśli zapis się
nie powiedzie, usuń przyczynę błędu przed zmianą projektu. Program wczyta kolejkę
wybranego projektu bez uruchamiania zadań. Przed zmianą zakończ albo wstrzymaj
przetwarzanie. Ustawienia aplikacji i zapisane pliki zostają zachowane.

Wybierz katalog wyników przed pracą. Przy pustym polu nowe zapisy trafiają do `workstate/` w katalogu stanu aplikacji. Możesz wybrać inny katalog zapisów i kopii zapasowych. Aktualizacja wybranego starszego zapisu zachowuje jego faktyczny katalog. Wiersz pliku zapisu pokazuje rzeczywistą ścieżkę manifestu. Serwer lokalnie pamięta dostępne ostatnie lokalizacje wyników i zapisów. Lista odświeża się przy otwarciu sekcji. Zapamiętanie katalogów nie uruchamia pracy i nie przywraca zgód.

Instalacja zarządzana domyślnie wypełnia katalog wyników folderem `outputs` obok programu. Przy chronionej instalacji używa zapisywalnego folderu użytkownika. Możesz pozostawić tę ścieżkę albo wskazać inną; poprzedni własny wybór ma pierwszeństwo. Dodanie plików uruchamia zapis od razu po wyborze, a inne zmiany zapisują się po krótkiej pauzie. Dodatkowa kontrola działa co15 sekund.

## 2. Zapisz bieżący stan pracy

Jeśli planowanie odrzuci ID nagrania, możesz zapisać wybór, zamknąć program i wrócić
do edycji ID w zapisie w formacie 6. Nadaj nagraniom różne ID bez znaków zastrzeżonych
albo usuń błędną pozycję z listy. Przed dodaniem nagrań do kolejki zaplanuj je ponownie.
Jeśli nie uda się zapisać pracy na dysku, okno pozostanie otwarte.

Zaznaczenie pozycji na liście wybiera cel jawnego zapisu lub wczytania. Nie zmienia aktywnego
obszaru pracy. Autozapis i zapis przy zamykaniu nadal używają jego nazwy oraz katalogu,
aż jawnie zapiszesz lub wczytasz inny obszar. Dotyczy to też opcji „Zapisz jako nowy obszar pracy”.
Zmiana proponowanej nazwy zaczyna obowiązywać po użyciu „Zapisz bieżący stan pracy”.

Pozostaw proponowaną nazwę `zadanie + data i czas` albo wprowadź własną, unikalną nazwę i zapisz bieżący stan. Zmienione szkice źródła i tłumaczenia są najpierw zapisywane. Nowe nazwy plików zaczynają się nazwą i kończą `--<UUID>.workspace.json`. Znaki niedozwolone w nazwach Windows są zastępowane; polskie litery mogą pozostać. Nie trzeba rozpoznawać zapisu po samym UUID.

Własna nazwa wczytanego obszaru wypełnia się automatycznie i jest chroniona przed przypadkową zmianą. Nazwa domyślna jest wyszarzona i można ją zastąpić. Aktualizacja zapisuje ten sam obszar. Zapisz jako nowy obszar wymaga innej nazwy i zachowuje oryginał. Powtórzona nazwa w znanych katalogach jest odrzucana. Wielkość liter, spacje na brzegach i równoważne zapisy Unicode nie tworzą odrębnych nazw. Puste pole używa nazwy domyślnej; zajęta własna nazwa podświetla pole.

Autozapis jest aktywny od uruchomienia i zapisuje zmiany oraz szkice edycji w ciągu kilku sekund.
Podczas zapisu możesz dalej pisać w tym samym polu. Kursor i zaznaczenie pozostają na miejscu.
Zmiany wprowadzone w trakcie zapisu trafią do kolejnego autozapisu.
Ostatni aktywny stan pracy wczytuje się automatycznie, także w nowej sesji przeglądarki.
Przed wyborem katalogu wyników instalacja zarządzana zapisuje stan w `work-state` obok programu.
Przy instalacji w chronionym folderze, np. Program Files, używa prywatnego katalogu użytkownika.
Wybór katalogu wyników wiąże z nim początkowy zapis odzyskiwania. Wiersz pliku zapisu pokazuje
rzeczywistą ścieżkę. Nazwane zapisy nadal służą do świadomego tworzenia punktów powrotu.
Przed zatrzymaniem serwera poczekaj na zakończenie zapisu. Brakujące ścieżki nie powodują
zastąpienia ostatniego zapisu pustym stanem.

Plany wybranych nagrań sprzed dodania do kolejki są zapisywane osobno dla każdego odcinka.
Dodanie innego odcinka zachowuje wcześniejsze plany. Zmiana składu odcinka, języka, liczby
mówców, modelu, strumienia lub katalogu wyników wymaga ponownego planu danego odcinka.
Po otwarciu programu zobaczysz zapisany podgląd; program nie uruchamia planowania ani kolejki.
Potwierdzenie sprawdzenia planu i zgoda chmurowa pozostają odznaczone. Przy jawnym dodaniu do
kolejki przywrócony plan jest lokalnie sprawdzany względem bieżących plików i wyników.
Jeśli się zmienił, trzeba ponownie go zaplanować i sprawdzić. Wszystkie dodawane odcinki
muszą mieć aktualny plan; nowo dodane nagrania nie otrzymują go automatycznie.

Zapis planów wymaga co najmniej formatu 4, a wstrzymanej kolejki co najmniej formatu 5.
Wybrane grupy ścieżek lub niedokończone ID nagrań wymagają formatu 6. EwP wczytuje też
starsze zapisy. Przed powrotem do starszej wersji zachowaj osobne kopie zapisów,
ponieważ może ona nie odczytać nowego formatu.

Wyniki kolejki są zapisywane również po zamknięciu przeglądarki. Niedokończone zadania wracają
do stanu oczekującego i wymagają jawnego uruchomienia. Zamknięcie karty nadal pozostawia serwer
włączony; po zakończeniu pracy zatrzymaj go przez Ctrl+C. Zarządzana instalacja Windows ma własne okno: zamknięcie zapisuje stan i szkice oraz zatrzymuje
własny serwer. Aktywna praca pozwala wybrać czekanie lub zatrzymanie; błąd zapisu pozostawia okno otwarte.


Jeśli w wybranym folderze brakuje pliku stanu pracy, automatyczne odzyskiwanie tworzy zapis
bieżącej pracy, także przy zamykaniu natywnego okna. Nie trzeba wcześniej klikać ręcznego zapisu.
Istniejący uszkodzony lub niedostępny zapis pozostaje nietknięty, a bieżąca praca dostaje osobny
identyfikator. Nie odtwarza to skasowanych nagrań ani wyników. Autozapis pomija nieaktualne odwołania
odrzucone przez backend, ale nie czyści pola zmienionego w czasie żądania zapisu. Błędy uprawnień,
niedozwolonych ścieżek i zapisu nadal pozostawiają okno otwarte. Domyślne datecode zadania zawiera
milisekundy, aby odróżniać szybkie ponowne uruchomienia.

## 3. Wczytaj zapisaną pracę

Po wybraniu **Wstrzymaj po tym nagraniu** poczekaj na komunikat o zapisaniu kolejki. Po otwarciu
zapisanej pracy kliknij **Wznów kolejkę**. Oczekujące korekty LLM korzystają z partii zapisanej na
tym komputerze. Wznów ją jawnie w etapie **Opcjonalna korekta**. Sprawdź pozycję oznaczoną jako
przerwana przed ponowieniem. Zapis kolejki obejmuje ścieżki, ustawienia i stan pracy. Klucz oraz
zgoda na kolejne wywołania dotyczą bieżącej sesji.

Wybierz obszar z listy i wczytaj stan albo otwórz jego plik manifestu. Okno postępu pokazuje liczbę wczytanych i wszystkich zadań podczas sprawdzania ścieżek, źródeł i edytorów. Poczekaj do końca. Przywracane są zadania ukończone, nieudane i anulowane oraz oczekujące z indywidualnymi opcjami. Przerwane przetwarzanie nigdy nie wznawia się samo. Ponowienie jest jawne i rozpoczyna pracę od początku.

Nowe zapisy przechowują również pliki wybrane przed planowaniem, w tym wiele ścieżek mówców jednego odcinka. Wczytanie przywraca pliki i ustawienia bez planowania. Kliknij jawnie Zaplanuj przetwarzanie, a potem sprawdź i potwierdź plan przed dodaniem. Ponowny wybór pliku o tej samej nazwie i treści nie tworzy duplikatu. Inna treść może wymagać odrębnego ID. Starsze zapisy bez trwałych danych wyboru mogą wymagać ponownego wskazania oryginałów.

Klucze i zgody na wysłanie lub ręczną weryfikację nie są zapisywane. Program może użyć klucza OpenRouter zapisanego w systemie. Zaznacz nową zgodę dla chmury. Klucz nadal obecny w tej samej sesji serwera jest niezależny od wczytania pracy. Brakujące ścieżki trzeba odtworzyć; sam manifest nie zawiera wszystkich plików.

## Kopia zapasowa i przenoszenie projektu

Kopiuj cały katalog wyników RAZEM z ukrytymi katalogami, np. `.ewp-gui-sources`, oraz osobno ustawione katalogi weryfikacji, rewizji, tłumaczeń, słowników i zapisów pracy. Zrób osobną kopię nagrań źródłowych. Przy wyborze plików w aplikacji Windows zapis obejmuje ścieżki do oryginałów. Pliki przesłane z przeglądarki i starsze zapisy mogą nadal wymagać kopii w katalogu wyników.

JSON obszaru zawiera odwołania, hashe, opcje i tożsamość etapów, a nie bajty nagrań, klucze ani zgody. Gotowy wynik można edytować i eksportować bez audio, ale odsłuch wymaga niezmienionych mediów. Przeniesienie na inny komputer wymaga skopiowania plików i sprawdzenia ścieżek. [Profil użytkownika](settings.md) przenosi preferencje, wpisy katalogów i opcjonalne słowniki, a nie nagrania i transkrypcje. Nie zmieniaj hashy, aby obejść zmienione źródło.

## 4. Sprawdź porządkowanie przed usunięciem

Kliknij nazwę projektu nad kolejką i wybierz **Usuń projekt** przy właściwym wpisie. Możesz
usunąć również wpis niedostępny z powodu brakujących nagrań. **Usuń projekt i jego pliki**
obejmuje też nieużywane przez inne zapisy kopie w katalogu `.ewp-gui-sources/media`, jeśli
EwP potwierdzi ich położenie i zawartość. Pliki wskazane bezpośrednio w Eksploratorze pozostają na dysku.

Przed usunięciem zapisu wykonaj kopie wyeksportowanych transkrypcji i tłumaczeń. Sprawdź nazwę projektu w oknie potwierdzenia. Po zatwierdzeniu program usuwa zapis, powiązane z nim pliki pośrednie (także szkice i rewizje) oraz dźwięk wyodrębniony z wideo. Zachowuje źródła, wyniki ASR i eksporty. Jeśli usuwasz otwarty projekt, zobaczysz tę informację przed potwierdzeniem. Usunięcie projektu zamyka jego kolejkę. Kliknij **Otwórz pusty projekt**, aby rozpocząć nową pracę.

Raport potwierdza usunięcie pliku zapisu z dysku. Jeśli część katalogów zapisów jest niedostępna, EwP podaje ich liczbę, gdy można ją ustalić. Zachowuje wtedy pliki robocze i kopie nagrań, które mogą być potrzebne innym projektom.

Program sprawdza powiązania w znanych katalogach zapisów. Przy współdzielonym pliku wyświetla jego nazwę i nazwę innego zapisu. Gdy nie może sprawdzić wszystkich zapisów, pozostawia pliki robocze na dysku. Usuwa tylko rozpoznane, niezmienione pliki programu. Pliki w starszych i własnych lokalizacjach pozostają na dysku. Kopie zapisów poza znanymi katalogami sprawdź samodzielnie.

Opcja **Wyczyść bieżący stan pracy** czyści bieżącą kolejkę i formularze po potwierdzeniu. Zachowuje zapisane projekty i ich pliki. Przed jej użyciem zakończ przetwarzanie.

Spis zarządzanych kopii źródeł pokazuje trwałe kopie programu i powód ich zachowania. Przygotuj podgląd usuwania tylko nieużywanych kopii, sprawdź plan i jawnie potwierdź. Bieżąca praca, znane katalogi zapisów i odwołania etapów chronią pliki. Inne katalogi poza znanymi tej operacji trzeba sprawdzić osobno. To osobna funkcja od czyszczenia tymczasowych katalogów w Ustawieniach. Nie kasuje zewnętrznych oryginałów ani modeli.

## Projekty i lokalizacje

Ostatnie projekty otwierają odwołania wyniku i katalogu. Nazwane lokalizacje wypełniają pola wejścia i wyjścia bez uruchamiania ASR. Zmiana wejścia zastępuje oczekujący wybór, nie zadania w kolejce. Wyszukiwanie zapisanych wyników sprawdza canonical JSON we wskazanym katalogu i pozwala dodać je bez ASR. Skan obejmuje do 500 wpisów, a pojedynczy import do 50 wyników. Niedostępna ścieżka wymaga odtworzenia pliku, a nie automatycznego generowania go od nowa.
