# Transkrypcja

Używaj poniższych kroków razem z odpowiadającym im etapem GUI.

1. Wybierz katalog wyników i nagrania: Najpierw wybierz wspólny katalog wyników, a potem pliki audio, wideo lub zapisane wyniki canonical JSON. Pasujące ścieżki mówców jednego odcinka wybierz razem.
2. Zaplanuj i dodaj do kolejki: Ustaw język i liczbę mówców osobno dla nagrania. Planowanie sprawdza wszystkie pliki spoza kolejki. Sprawdź cały plan, zaznacz potwierdzenie i dodaj zadania do kolejki.
3. Uruchom kolejkę: Uruchom kolejkę przetwarza przygotowane odcinki po kolei. Po zakończeniu przejdź do opcjonalnej korekty lub weryfikacji źródła.

## 1. Wybierz katalog wyników i nagrania

Opcja **Zachowaj dźwięk z wideo do odsłuchu w folderze audio projektu** jest domyślnie
włączona. Wyłącz ją przed planowaniem, jeśli chcesz korzystać z oryginalnego wideo.
Zmiana dotyczy nowych planów. Nie zmienia zadań już dodanych do kolejki ani zapisanych
plików. Po transkrypcji wideo w folderze `audio/` obok `asr/` pozostaje plik WAV mono.
Zarezerwuj około 115 MB na godzinę każdej ścieżki 16 kHz. Jeśli kolejka zgłasza problem
z zachowaniem dźwięku, zachowaj oryginalne nagranie.

Kliknij **Dodaj pliki** w lewej kolumnie albo przeciągnij pliki z Eksploratora na dowolne
miejsce od nagłówka **Kolejka nagrań** do końca listy. Program sprawdzi pliki i przed
planowaniem zapyta o połączenie pasujących ścieżek.

Obok zębatki widać numer pliku i liczbę plików w bieżącym kroku. Długie nazwy są
skrócone w środku. Najedź na nazwę, żeby zobaczyć ją w całości.

Aplikacja Windows odczytuje wybrane nagrania z ich pierwotnej lokalizacji. Pozostaw je
na miejscu i wykonaj osobną kopię zapasową. Sprawdzenie dużych plików może potrwać.
Przesyłanie plików przez przeglądarkę nadal tworzy lokalną kopię.

Podczas przetwarzania Windows pozwala innym programom czytać używane ścieżki i blokuje
ich modyfikację. Jeśli pliku brakuje, przywróć oryginał w tym samym miejscu. Zamknij
programy, które do niego zapisują. Zmienione nagranie wybierz i zaplanuj ponownie.

Najpierw wybierz jeden trwały wspólny katalog wyników. Główny przycisk wyboru plików i Dodaj pliki w lewej kolumnie przyjmują obsługiwane audio, wideo oraz canonical `*_results.json`. Zsynchronizowane ścieżki mówców jednego odcinka dodaj razem. Program wyodrębnia audio z wideo; nie zmienia oryginalnego filmu. Canonical JSON jest importowany do sprawdzenia bez ponownego ASR. JSON błędu, plik częściowy i dowolny inny JSON nie są gotowym wynikiem.

Domyślnie obsługiwane są WAV, MP3, FLAC, M4A, OGG, OPUS oraz MP4, MKV, MOV, WEBM, AVI, M4V. Faktyczne odczytanie zależy od FFmpeg i kodeka źródła. Zamiast wyboru pliku można wpisać ścieżkę widoczną dla serwera. Obsługiwane są ścieżki użytkownika Windows i WSL; katalogi systemowe, dowiązania symboliczne i cele junction są blokowane.

Każdy plik jest początkowo osobnym nagraniem. Przy wspólnym początku nazw, np. `s0e01-Szymon.wav`
i `s0e01-Damian.wav`, EwP pyta, czy to ścieżki jednego odcinka. Dla różnych nagrań wybierz
**Pozostaw oddzielnie**. Jeśli pasują więcej niż dwa pliki, zaznacz od 2 do 6 ścieżek tego
samego odcinka i kliknij **Połącz w jeden odcinek**. Każdy niezaznaczony plik pozostanie osobnym
nagraniem. Sprawdź podział w planie przed dodaniem nagrań do kolejki. Zapis pracy z grupą
oczekującą na dodanie do kolejki używa formatu 6. Przed powrotem do starszej wersji zrób kopię.

Przy nagrywaniu podkastu możesz zapisać każdego mówcę w oddzielnym pliku mono. W przykładzie
powyżej wspólny początek `s0e01` oznacza jeden odcinek. Po połączeniu EwP użyje końcówek
`Szymon` i `Damian` jako etykiet mówców w napisach. Etykiety możesz zmienić podczas korekty.
Dwa wykłady o podobnych tytułach pozostaw oddzielnie, nawet jeśli program rozpozna wspólny początek.

Przed połączeniem zmontuj wszystkie ścieżki na wspólnej osi czasu. Zachowaj ciszę, gdy dana
osoba nie mówi. Łącz tylko ścieżki o wspólnym początku i jednakowej częstotliwości próbkowania.
EwP korzysta ze wspólnej osi czasu bez automatycznej korekty dryfu. Różnica długości powyżej
100 ms daje ostrzeżenie, a powyżej 500 ms blokuje przetwarzanie bez jawnego wyjątku. Przy wielu
strumieniach audio w jednym pliku wybierz właściwy strumień przed planowaniem.

Język i liczba mówców dotyczą konkretnego nagrania, a nie całej kolejki. Wybierz PL, EN lub automatyczne rozpoznanie języka oraz automatyczne wykrywanie lub znaną liczbę mówców. Gdy brak metadanych, wybrane wartości są opisane gwiazdkami `*`/`**`; to ustawienia użytkownika, nie wykryte fakty. Wybranie EN dla polskiej mowy czasem dawało sensowny tekst angielski, ale poprawność nie jest gwarantowana. Do sprawdzonego tłumaczenia użyj osobnego etapu tłumaczenia.

## 2. Zaplanuj i dodaj do kolejki

Zaplanuj przetwarzanie sprawdza i planuje wszystkie wybrane nagrania, które nie są już w kolejce. Nie ma osobnego przycisku sprawdzania pliku w GUI. Dla każdego wiersza przejrzyj grupowanie źródeł, język, liczbę mówców, działanie i ostrzeżenia. Usuń błędy, potwierdź konkretny plan i jednym kliknięciem Dodaj do kolejki dodaj całą partię. Zmiana źródła, katalogu lub opcji wymaga ponownego planowania i potwierdzenia. Samo planowanie nie uruchamia ASR. Usuń z listy usuwa tylko pozycję z wyboru wejściowego.

Domyślnym dostawcą jest lokalne GPU. ASR w chmurze jest opcjonalne; rozwiń ustawienia silnika, wybierz OpenRouter i model. Kolejka może łączyć zadania lokalne i chmurowe. Wszystkie aktywne zadania przygotowane lub przetwarzane muszą korzystać z jednego katalogu wyników. Przed zmianą katalogu zakończ lub usuń aktywne wiersze. Sama historia zakończonych zadań nie blokuje poprzedniego katalogu.

## Modele chmurowe i koszty

Dostępne ustawienia modeli to `openai/whisper-large-v3`, `openai/whisper-large-v3-turbo`, `elevenlabs/scribe-v2` i `microsoft/mai-transcribe-2`. Dostępność i ceny mogą się zmieniać. Odśwież i oszacuj koszt sprawdza bieżące dane dostawcy i długość wybranych źródeł. Sprawdzanie klucza i odświeżanie cen nie wysyłają audio i nie naliczają kosztu transkrypcji. Ostateczny rachunek może się różnić. Wewnętrzne zabezpieczenie nie stanowi limitu rozliczeń dostawcy.

Whisper wymaga jednego mówcy na ścieżce; zmiksowane audio wielu mówców lepiej obsługują Scribe i MAI. Punkt końcowy musi zwracać czasy słów, nie tylko tekst. Długie nagrania są automatycznie dzielone na żądania poniżej 24 MB, z uwzględnieniem narzutu kodowania. Nakładający się kontekst jest łączony na oryginalnej osi czasu. Niepewna ciągłość oznaczeń mówców wymaga sprawdzenia. Program nie wymyśla czasów słów i nie wykonuje po błędzie ukrytej kolejnej płatnej próby.

Użyj [wspólnego klucza OpenRouter](settings.md). Zgoda na wysłanie audio dotyczy obecnie przygotowanych zadań i nie jest zapisywana. Wczytanie pracy, ponowienie albo zmiana zadań wymaga nowej zgody. Program sprawdza zgodę i aktywny klucz przed uruchomieniem jakiegokolwiek zadania w kolejce mieszanej. Wczytanie zapisu pracy nie daje zgody na wysłanie.

## 3. Uruchom kolejkę i przejdź dalej

**Wstrzymaj po tym nagraniu** zatrzymuje uruchamianie kolejnych zadań. EwP kończy i sprawdza
będące w toku nagranie, zapisuje oczekującą kolejkę i pokazuje, kiedy można zamknąć program. Przy
długim pliku może to wymagać poczekania do końca przetwarzania. Ten wybór pozwala dokończyć ASR,
wyrównanie czasów i przypisanie mówców w jednym przebiegu, co chroni spójność wyniku. Po restarcie
programu lub komputera otwórz zapisaną pracę i wybierz **Wznów kolejkę**. Dla zadań chmurowych
ponownie potwierdź wysyłkę oczekującego audio. Po awaryjnym przerwaniu sprawdź stan bieżącego
nagrania przed jego ponowieniem.

Nad kolejką przycisk **Zaznacz ukończone nagrania** wybiera pozycje gotowe w danej chwili. Możesz
też kliknąć pole po lewej stronie stanu pojedynczego nagrania, gdy EwP przetwarza pozostałe.
**Eksport wyników ASR** wyświetla potwierdzenie pominięcia korekty i wybór formatów.
Aby skorzystać z modelu, przejdź do **Opcjonalnej korekty** i kliknij **Wyślij do korekty LLM**,
żeby otworzyć ustawienia. [Pliki i eksporty](outputs.md).

Uruchom kolejkę przetwarza przygotowane zadania po kolei, pomijając ukończone ASR. Procent i etapy są orientacyjnymi wskaźnikami aktywności; czas, który upłynął, jest widoczny bez ETA. Obracająca się zębatka oznacza pracę w toku. Po zakończeniu ASR przejdź do korekty lub weryfikacji źródła. Nie oznacza to jeszcze zakończenia całego procesu pracy.

### Wstrzymywanie i zmiana ustawień

Wybierz **Wstrzymaj zadanie**, aby nagranie zaczekało na swoją kolej do czasu wybrania **Ponów**.
Otwórz **Ustawienia zadania**, zmień język lub liczbę mówców i wybierz **Zapisz ustawienia**.
Zadanie lokalne możesz też edytować bez wstrzymywania, dopóki jeszcze się nie rozpoczęło.
Zapis sprawdza ścieżki bez ponownego analizowania dźwięku. Przy starcie EwP jeszcze raz sprawdzi
zgodność plików z planem. W połączonym odcinku każda ścieżka odpowiada jednemu mówcy.

**Ponów** przywraca zadanie lokalne do działającej kolejki. Jeżeli kolejka stoi, uruchom ją lub
wznów. Zadanie chmurowe wstrzymaj przed edycją. Przed startem ponownie potwierdź wysyłkę i koszty.
**Anuluj zadanie** dotyczy trwającego przetwarzania. Zatrzymanie nastąpi w bezpiecznym punkcie.

### Jeden mówca i dwa kanały

Dla wykładu jednej osoby wybierz **1**. Przy lokalnym ASR EwP porównuje kanały stereo.
Dla mono i dwóch niemal identycznych kanałów (dual mono) przetwarza jeden kanał bez rozdzielania
mówców. Dla różnych lub niejednoznacznych kanałów używa obu i przełącza to nagranie na tryb
automatyczny. Informację o zmianie znajdziesz przy zadaniu. Pozostałe nagrania zachowują swoje ustawienia.

### Dwóch mówców na jednej ścieżce mono

Dla dwóch osób nagranych jednym mikrofonem wybierz liczbę mówców **2**. W trybie lokalnym EwP
rozpoznaje, kiedy mówi każda z osób, i na tej podstawie przypisuje słowa do mówców. Odsłuchaj
krótkie odpowiedzi i fragmenty, w których obie osoby mówią jednocześnie. W ręcznej korekcie
możesz zmienić oznaczenia mówców.

### Nieustalony mówca

Gdy słowo nie ma przypisanej osoby, EwP sprawdza oznaczenie fragmentu i listę aktywnych mówców.
Jeśli nie da się ustalić jednej osoby, zachowuje tekst i czas pod etykietą **Nieustalony mówca**.
To sygnał do sprawdzenia fragmentu. Liczbę takich słów znajdziesz przy wyniku w kolejce.
W korekcie ręcznej odtwórz blok i wybierz właściwą osobę. Sam brak etykiety nie świadczy o błędzie rozpoznania słów.

Pole wyboru do zbiorczego eksportu surowych wyników znajdziesz w kolumnie **Stan**.
Zobacz też [regułę dla końcowego dopisku o napisach](outputs.md).

**Surowy tekst jest gotowy od razu po zakończeniu ASR.** Domyślnie w folderze `asr/` znajdziesz `*_transcript.txt`, `*_results.json` i `*_segments.json`. Jeśli wybierzesz **TXT** także w oknie **Eksport wyników ASR**, drugi plik tekstowy trafi do `exports/asr/`. Zobacz [Pliki i eksporty](outputs.md).

Przejdź do [Opcjonalnej korekty](optional-correction.md) albo od razu do [Weryfikacji i eksportu źródła](source-review.md). Przed zatrzymaniem zapisz stan. Wznowienie opisuje [Zapisana praca](saved-work.md).

## Opcjonalne lokalne modele ASR

Lista lokalnych modeli zawiera model skonfigurowany (domyślnie large-v2), Whisper Large v3 i
Whisper Large v3 Turbo. Dwa ostatnie zainstalujesz w instalatorze o tej samej wersji programu
przez Doinstaluj modele lokalne; są opcjonalne i domyślnie niezaznaczone. Wybierz model przed
planowaniem każdego nagrania. Kolejka pokazuje model zadania, a zapis pracy zachowuje wybór.
Lokalny wybór nie przełącza na API i nie pobiera wag podczas transkrypcji. Brakujący model trzeba
zainstalować jawnie. Modele korzystają z dotychczasowego przetwarzania GPU, wyrównania i diaryzacji.
Scribe v2 i MAI pozostają w tej aplikacji dostępne tylko w chmurze: nie ustalono publicznych wag
tych modeli do zwykłej instalacji na PC. Lokalne warianty Whisper odpowiadają ich wariantom
chmurowym, lecz nie zastępują wszystkich zamkniętych modeli dostawców.

Planowanie sprawdza, czy wybrany lokalny model ASR został zainstalowany. Gdy go brakuje lub
pobranie jest niekompletne, doinstaluj ten model odpowiednim instalatorem, zrestartuj program
i ponów planowanie. Dodanie do kolejki oraz jej start sprawdzają model ponownie; brak modelu
pozostawia zadania oczekujące. Program nie pobiera modelu automatycznie i nie przełącza na chmurę.
Kolejka pokazuje model w osobnym wierszu od nazwy i ustawień nagrania.
