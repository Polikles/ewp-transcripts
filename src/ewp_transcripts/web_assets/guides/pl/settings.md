# Ustawienia i informacje

Pełną procedurę opisuje [Kopie zapasowe i przenoszenie pracy](backups.md).


Lokalnie zapisany profil to `profiles/<nazwa profilu>.json` obok katalogu instalacji `outputs`. Słowniki mają osobny katalog `dictionaries`; zapisana praca korzysta zwykle z folderu wyników albo wybranego katalogu zapisów, a początkowe odzyskiwanie z `work-state`. Te pliki pozostają po usunięciu wyników i zwykłych operacjach utrzymania programu. Instalacje w chronionych folderach korzystają z danych bieżącego użytkownika. Eksport profilu nadal pobiera przenośną kopię do miejsca wybranego w oknie lub przeglądarce; nie przenosi nagrań ani wyników.


## Powiększenie interfejsu

Przyciski w prawym dolnym rogu pokazują bieżące powiększenie. Kliknij procent, aby wrócić do 100%;
zmieniaj skalę przez −/+ lub Ctrl+−/Ctrl++, a resetuj przez Ctrl+0. Okno Windows pokazuje rzeczywiste
powiększenie, także po Ctrl+kółko myszy. W wersji przeglądarkowej przyciski skalują stronę EwP;
powiększenie wybrane w menu samej przeglądarki działa niezależnie.

Przyciski powiększenia zachowują stały widoczny rozmiar, gdy zmieniasz skalę reszty interfejsu.
Gdy brakuje miejsca, przyciski etapów i czynności edytora przechodzą do kolejnych wierszy.

Od 175% panele nagrań i kroki pracy przewijają się razem ze stroną. Poniżej 175% wraca ich
dotychczasowe zachowanie. Przyciski powiększenia nadal pozostają w stałym miejscu.

Używaj poniższych kroków razem z odpowiadającym im etapem GUI.

1. Preferencje i profil: Pozostaw ETA wyłączone lub włącz je po kalibracji. Zapisz, wczytaj lub przenieś jeden plik JSON profilu z preferencjami, obszarami pracy i słownikami.
2. Przetestuj lokalne zależności: Uruchom opcjonalny test środowiska, aby włączyć doctor i naprawę zależności.
3. Przeczytaj raport doctor: Uruchom doctor i sprawdź błędy oraz szczegóły techniczne. Brak HF_TOKEN nie przeszkadza przy kompletnych modelach offline.
4. Napraw w razie potrzeby: Ponowna instalacja zależności pokazuje kroki w terminalu. Zapisz pracę i zatrzymaj GUI przed zmianą środowiska.
5. Sprawdź informacje o programie: Sprawdź wersję, przetwarzanie lokalne, opcjonalnych dostawców, licencje i informacje o zasobach.

## 1. Preferencje i profil

Przycisk **Personalizacja** pod nagłówkiem **Profil użytkownika** otwiera wybór motywu interfejsu
(systemowy/jasny/ciemny), języka, domyślnej palety barw mówców, szybkości odtwarzania, układu
weryfikacji źródła i tłumaczeń oraz ETA. Zmiany zapisują się od razu na tym urządzeniu; zapis
i eksport profilu także je uwzględniają. Skróty motywu i języka w nagłówku pozostają zsynchronizowane.
Domyślna paleta dotyczy nagrań bez zapisanych kolorów mówców; wcześniej zastosowane kolory pozostają.
W aplikacji Windows można dodatkowo wybrać belkę okna zgodną z motywem systemu, motywem programu
lub własnym kolorem. Wersja przeglądarkowa korzysta z belki swojej przeglądarki.

Motyw i język interfejsu wybiera się niezależnie od języka nagrania i tłumaczenia. Przy pierwszym uruchomieniu interfejs odczytuje język użytkownika Windows (polski lub angielski; poza Windows — język przeglądarki). Ręcznie zapisany wybór ma pierwszeństwo. Procent i czas, który upłynął, są zwykłymi wskaźnikami kolejki. ETA jest domyślnie wyłączone. Staje się dostępne po trzech udanych porównywalnych lokalnych transkrypcjach na tym komputerze: zgodny język, modele, układ ścieżek i mówców oraz etapy. Szacuje przetwarzanie, nie ręczną korektę, i nie musi być dokładne. Kalibracja czasu nie jest przenoszona z profilem.

Zapisz profil przechowuje lokalny snapshot, a wczytanie go przywraca. Eksport profilu pobiera jeden `<nazwa profilu>.json`; import przyjmuje ten pojedynczy JSON. Zawiera preferencje, własne palety, nazwane lokalizacje i ostatnie projekty, wpisy katalogów obszarów pracy oraz domyślnie dostępne wersje słowników. Wyłącz dołączanie słowników, jeśli chcesz mniejszy plik z odwołaniami; wtedy przenieś dokładne słowniki osobno.

Profil nie zawiera mediów, transkrypcji, aktywnych zadań, kluczy, zgód ani kalibracji czasu. Nie zastępuje zapisu szkiców i obszarów ani kopii ich plików. Import scala katalogi bez usuwania istniejących zapisów i słowników oraz bez uruchamiania kolejki. Dołączone słowniki zachowują treść i hash w prywatnym magazynie według treści. Obce lub brakujące ścieżki pozostają widocznie niedostępne. Limit profilu to 16 MiB.

Import zachowuje tożsamość zapisanej pracy. Ponowny import tego samego profilu nie tworzy
kolejnego wpisu ani nie zastępuje lokalnie zmienionego zapisu starszą kopią. Komunikat potwierdza
zachowanie istniejącej pracy. Niezależne zapisy o tej samej nazwie otrzymują rozróżniający przyrostek.
Import nie wczytuje automatycznie zapisanej pracy; wybierz ją i kliknij Wczytaj, gdy chcesz ją otworzyć.
Kopia profilu scala dane, a nie cofa całego stanu komputera do chwili eksportu.

## Wspólny klucz OpenRouter

Zarządzanie kluczem otwiera wspólne okno ASR, korekty i tłumaczeń. Wpisany klucz można ustawić tylko na sesję. Zapisz klucz jawnie umieszcza go w magazynie systemowym. Użyj zapisanego klucza od razu aktywuje go w obecnej sesji serwera. Przycisk ustawienia tylko na sesję jest nieaktywny przy pustym polu i nie trzeba go klikać po użyciu zapisanego klucza. Sprawdź klucz API sprawdza wpisany klucz bez aktywowania albo aktywny klucz przy pustym polu. Wynik pojawia się obok przycisku. Test nie wysyła audio ani transkrypcji.

Przy sprawdzaniu połączenia i wykonywaniu zatwierdzonych zadań OpenRouter program najpierw używa klucza sesji, następnie klucza ze środowiska serwera, a w dalszej kolejności klucza zapisanego w systemie. Dotyczy to ASR, korekty i tłumaczenia. Dla tekstu program automatycznie odczytuje zapisany klucz tylko dla wbudowanych adresów OpenRouter. Wysyłka do chmury nadal wymaga osobnej zgody.

**Wyczyść klucz sesji** wyłącza też automatyczne użycie zapisanego klucza do aktywacji klucza lub restartu. **Usuń zapisany klucz** kasuje wpis systemowy i czyści sesję. Klucz ze zmiennej `OPENROUTER_API_KEY` pozostaje dostępny do usunięcia go ze środowiska serwera. Zamknięcie okna usuwa niewysłany tekst. Wyczyszczenie pracy zachowuje aktywny klucz w pamięci. Restart usuwa klucze przechowywane tylko w pamięci.

Windows korzysta z Menedżera poświadczeń. Linux i WSL wymagają dostępnej usługi Secret Service; nie ma awaryjnego zapisu jawnym tekstem. Dostęp może wymagać odblokowania magazynu. Przeglądarki połączone z jednym lokalnym serwerem współdzielą aktywny klucz; to instalacja dla jednego użytkownika. Klucze nie trafiają do przenośnych profili, JSON obszarów, transkrypcji ani pamięci przeglądarki. Zgoda na przekazanie danych jest zawsze osobna.

## 2. Przetestuj lokalne zależności

Użyj testu po instalacji lub przy problemie lokalnych bibliotek, nie jako obowiązkowego kroku każdego zadania. Sprawdza Python i system, FFmpeg i ffprobe, GPU i CUDA, ładowanie bibliotek mowy i przypięte snapshoty w ograniczonych procesach. Nie pobiera modeli i nie transkrybuje. Ukończony test włącza doctor i naprawę. Działające polecenie FFmpeg nie dowodzi, że TorchCodec wczytuje biblioteki współdzielone.

## 3. Przeczytaj raport doctor

Przeczytaj nieudane sprawdzenia i rozwiń szczegóły techniczne w razie potrzeby. Akceptowane środowiska to natywny Windows 11 i WSL z Ubuntu 24.04/26.04. Brak HF_TOKEN jest nieszkodliwy przy kompletnych modelach offline. Raport terminala uruchamia `uv run --locked transcriber doctor --test-speech-runtime`. Zwykły doctor nie ładuje modeli. Pomyślne testy potwierdzają sprawdzone zależności, a nie jakość rozpoznania czy wszystkie kombinacje modeli i GPU.

## 4. Napraw w razie potrzeby

Zapisz pracę, zatrzymaj GUI i wykonaj instrukcję terminala dla swojego systemu. [Windows](windows-native.md) korzysta z `scripts/setup-windows.ps1 -Repair`, a [naprawa po aktualizacji Ubuntu](ubuntu-upgrade.md) z `bash scripts/repair-dependencies.sh`. Naprawa przywraca przypięte biblioteki Python i audio. Nie jest ponownym pobieraniem modeli ani usuwaniem wyników. Nie uruchamiaj instalatora tylko po to, aby sprawdzić zwykłą aktualizację, która już działa.

## Tymczasowe katalogi robocze

Odśwież spis, ustaw powód zachowania i minimalny wiek, zaznacz niechronione pozycje i przygotuj podgląd usuwania. Przeczytaj liczbę i rozmiar, a następnie potwierdź w ciągu pięciu minut. Zmiana wyboru lub odwołań wymaga nowego podglądu. Aktywne zadania, znane odwołania kolejki i zapisów, nieznane pliki i starsze katalogi bez określonego właściciela są chronione. Sprawdzany jest tylko skonfigurowany katalog tymczasowy. Inne katalogi zapisów sprawdź osobno. To inna funkcja niż porządkowanie źródeł; nie usuwa opublikowanych wyników ani modeli.

## 5. Sprawdź informacje o programie

Informacje pokazują wersję programu i API, zakres przetwarzania, licencje i autorstwo grafiki. Lokalne GPU po przygotowaniu działa lokalnie; opcjonalni dostawcy mają własne zasady i opłaty. Kody błędów i JSON są pomocą diagnostyczną, nie zwykłymi krokami pracy. Przed zgłoszeniem przeczytaj [Rozwiązywanie problemów](troubleshooting.md). Nie dołączaj kluczy ani prywatnej treści transkrypcji i audio.

## Prywatność i telemetria

Telemetria znanych zależności (pyannote, Hugging Face/Transformers, hf_xet i OpenTelemetry) jest domyślnie wyłączona dla procesów EwP i ich procesów potomnych przez oficjalnie obsługiwane ustawienia. **Sprawdź ustawienia telemetrii** w Ustawieniach i informacjach sprawdza i przywraca te ustawienia bez ładowania modeli ani połączenia z usługą. Kontrola odbywa się też przed uruchomieniem kolejki i przed każdym przetwarzaniem. Nieoczekiwana zmiana powoduje ostrzeżenie `TELEMETRY_REACTIVATED_DISABLED` w raporcie przetwarzania oraz komunikat bez treści nagrania. Nie jest to dowód braku wcześniejszego ruchu ani przegląd nieznanego kodu zewnętrznego. Program nie zmienia globalnych ustawień innych aplikacji.

Żądania OpenRouter wymagają `data_collection=deny`. Endpoint chmurowego ASR nie obsługuje przypięcia stałego dostawcy; dostawca realizujący żądanie może się zmieniać. Nie oznacza to ZDR ani niezależnie potwierdzonej retencji. Brak lokalnych danych tokenizera kończy się prośbą o jawną naprawę; program nie pobiera ich samoczynnie podczas przetwarzania.

Korekta i tłumaczenie tekstu wymagają użycia **Wczytaj dostawców tego modelu**, jawnego wyboru dostawcy i potwierdzenia przekazania danych. Program nie wybiera dostawcy automatycznie. Zmiana modelu unieważnia wybór. Powiązanie modelu i trasy trafia do ustawień obszaru/profilu oraz provenance; klucze i zgody nadal są wykluczone z tych zapisów. Odświeżenie listy wysyła tylko ID modelu, bez klucza ani transkrypcji. Jeśli nie da się spełnić deny lub wybranej trasy, żądanie kończy się błędem zamiast osłabienia polityki.
