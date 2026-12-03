# EwP Transcripts 0.27.0 — propozycja pierwszego publicznego wydania

**SZKIC. Nie opublikowano.** Wersję0.27.0 przygotowano zgodnie z polityką wersjonowania przed1.0.
Publikacja wymaga osobnej decyzji właściciela po sprawdzeniu końcowej paczki. Dokładne źródła,
przebieg CI i sumy plików zapisuje wygenerowany indeks; ten opis nie zastępuje attestacji.

## Co zawiera program

- Własne okno Windows i instalator: instalacja, aktualizacja, naprawa, opcjonalne modele lokalne,
  przywracanie wersji i usuwanie. Program zachowuje położenie okna, personalizację i zapisaną pracę.
  Zainstalowana aplikacja nadal udostępnia CLI do terminala i pipeline'ów.
- Lokalne ASR, rozpoznawanie mówców i wyrównywanie słów oraz kolejkę z różnymi modelami.
  Opcjonalne ASR przez OpenRouter. Domyślny model lokalny to large-v2; large-v3 i large-v3-turbo
  można doinstalować osobno.
- Weryfikacja źródła, poprawki ręczne, opcjonalna korekta/tłumaczenie przez dostawcę, słowniki,
  zapisy pracy i eksport TXT/SRT/VTT. Wyniki automatyczne nadal wymagają sprawdzenia przez człowieka.
- Interfejs PL/EN, motyw jasny/ciemny/systemowy i pomoc offline. Ilustrowana dokumentacja oraz
  nowe grafiki od artysty pozostają odłożone i nie blokują wydania.

## Sprzęt i instalacja

Zalecane do pracy w pełni lokalnej: zgodna karta NVIDIA z **12+ GB VRAM**, **32 GB RAM**,
wielordzeniowy procesor x64 i SSD. Sprawdzona konfiguracja: RTX3090/24GB. Mniej VRAM może
wystarczyć, ale tego nie sprawdzono i nie gwarantujemy działania; poniżej12GB zalecamy ASR
chmurowe. Zablokowany zestaw CUDA12.8 Update1 wymaga obsługiwanej architektury Compute
Capability7.0+ oraz sterownika co najmniej572.61 dla Windows/WSL lub570.124.06 dla natywnego
Linuksa. Maxwell/Pascal, w tym GTX1070, nie obsługuje tego lokalnego pipeline'u. Sama pojemność
VRAM nie potwierdza zgodności bibliotek. Osobny CUDA Toolkit nie jest wymagany.

Bieżące ścieżki to Windows11 x64 i Ubuntu24.04/26.04, także w WSL2. Windows wymaga WebView2
Evergreen; runtime .NET jest dołączony. Potrzeba25GB oraz miejsca na dodatkowe modele,
nagrania i wyniki. Instalacja wymaga internetu; EXE nie zawiera modeli. Przygotowanie zasobów
językowych/modeli i syntetyczny test nieco wydłużają instalację, aby ograniczyć późniejsze
pobieranie. ASR na AMD pozostaje **eksperymentalne**, z wyrównywaniem/diarization na CPU,
bez sprawdzenia na fizycznej karcie AMD.

## Prywatność, bezpieczeństwo i ograniczenia

Zatwierdzona polityka prywatności została pierwszy raz publicznie opublikowana i obowiązuje
od **2026-12-03**, niezależnie od wydania aplikacji: [PL](../../docs/security/privacy-policy-PL-v2.txt) /
[EN](../../docs/security/privacy-policy-EN-v2.txt). Szczegóły zawiera samowystarczalny
[raport bezpieczeństwa PL](../../docs/security/2026-12-03-security-privacy-review-PL-v20.md).

Obsługiwane ustawienia telemetrii są domyślnie wyłączone, sprawdzane przed lokalną pracą
i dostępne do kontroli w Ustawieniach. Przygotowanie zasobów i adaptery korzystające z cache
ograniczają pobieranie podczas pracy. **Nie gwarantujemy pełnej pracy offline ani braku
połączeń zależności/systemu z usługami zewnętrznymi.** Aplikacja nie szyfruje nagrań, tekstów,
zapisanej pracy ani profili. Opcjonalny zapis kluczy korzysta z magazynu bieżącego użytkownika
systemu; jego ochrona nie obejmuje nagrań ani wyników.

Żądania OpenRouter wymagają `data_collection=deny` na podstawie deklaracji dostawców;
nie gwarantujemy niezależnie retencji ani obowiązkowego ZDR. Chmurowe ASR może zmieniać
dostawcę w tle. Korekta i tłumaczenie tekstu wymagają jawnego wyboru dostawcy dla modelu i zgody.

Opcjonalny filtr sieciowy jest **eksperymentalny, włączany ręcznie i domyślnie wyłączony**.
Włączenie wymaga UAC tego samego konta i restartu EwP. Obejmuje oznaczony główny proces okna
na komputerze, a nie wszystkie procesy pomocnicze, Python, operacje chmurowe ani usługi systemu.
Nie zapewnia pełnej izolacji sieciowej. Kod, modele i runtime dostawców pozostają granicą
zaufania mimo wykonanych rozsądnych sprawdzeń.

EXE jest **niepodpisane** — bez certyfikatu Windows Authenticode. Attestacje GitHub wiążą
bajty pliku z tożsamością procesu budowania; nie potwierdzają bezpieczeństwa ani reputacji
w Windows. Nie wyłączaj zabezpieczeń systemu, aby je zainstalować. Weryfikacja:
[PL](../../docs/VERIFY_DOWNLOADS_PL.md) / [EN](../../docs/VERIFY_DOWNLOADS.md).

## Sprawdzenia i granica publikacji

Testy właściciela na Windows dla0.26.9 obejmują lokalną transkrypcję large-v2, odtwarzanie,
odzyskiwanie/zamykanie, sterowanie filtrem oraz zwykłą naprawę i deinstalację z włączonym
filtrem i zachowaniem danych.0.27.0 zachowuje to działanie aplikacji, lecz wymaga własnego
zapisu nowych kontroli instalatora/okna bez modeli i weryfikacji pochodzenia. Testy jednostkowe
nie zastępują prób GPU. Pełne odłączenie sieci, niedostępne GPU i wszystkie awarie nie zostały
sprawdzone. Próba profilu w Windows0.27.0 potwierdziła import personalizacji, ale wykryła
błędy stanu pracy: zapis przy zamykaniu po imporcie może zakończyć się
`GUI_WORKSPACE_NAME_EXISTS`, a ponowny import po zapisie — `GUI_PROFILE_INVALID`.
Mogą także pojawić się zdublowane nazwy obszarów pracy. Poprawki są zaplanowane po pierwszym
wydaniu. Zachowuj osobne kopie ważnych zapisów pracy; import profilu nie jest pełną kopią pracy.
Powiększanie okna natywnego działa przy nieustalonej wartości; dokładne200% w przeglądarce
pozostaje niezmierzone. Pełnej migracji profilu i mediów między systemami nie przetestowano.

Pierwsze publiczne wydanie będzie punktem odniesienia do późniejszych testów przywracania
publicznych wersji; przejścia do wewnętrznych wersji sprzed filtra pomijamy zgodnie z planem.
To wydanie nie dodaje Store/MSIX, automatycznego publikowania ani obietnicy uzyskania podpisu
czy nowej kwalifikacji AMD. Pages, szybka aktualizacja, research MSIX/Store i dalsze funkcje
pozostają w planie po wydaniu.
