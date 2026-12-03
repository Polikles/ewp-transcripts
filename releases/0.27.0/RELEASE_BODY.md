# EwP Transcripts 0.27.0

Windows x64: download **EwP-Setup-0.27.0.exe** from Assets. This EXE is **unsigned**.

The other archives/scripts support terminal installation. Models are downloaded during installation; the installer needs an internet connection.

## Included workflow

- Dedicated Windows application window and standalone installer, with install/update/repair,
  optional local models, rollback and uninstall. Window geometry, personalization and saved work
  persist. The installed CLI remains available for terminal use and pipelines.
- Local speech recognition, speaker/word alignment and a mixed-model queue; optional ASR through
  OpenRouter. Default local ASR is large-v2; large-v3 and large-v3-turbo are optional downloads.
- Source review, manual corrections, optional provider-based correction/translation, dictionaries,
  work checkpoints and TXT/SRT/VTT exports. Machine output still needs human verification.
- English/Polish interface, light/dark/system appearance and bundled offline help. Illustrated
  documentation/new artist artwork remains deferred without blocking this release.

## Hardware and installation

Recommended fully local configuration: compatible NVIDIA GPU with **12+ GB VRAM**, **32 GB RAM**,
multicore x64 CPU and SSD. Tested reference: RTX3090/24GB. Lower VRAM may work, but is untested
and not guaranteed; cloud ASR is recommended below12GB. The locked CUDA12.8 Update1 stack needs
supported Compute Capability7.0+ hardware and project driver baseline Windows/WSL572.61 or
native Linux570.124.06. Maxwell/Pascal, including GTX1070, cannot use this local pipeline.
VRAM capacity alone does not establish library compatibility. No separate CUDA Toolkit is needed.

Windows11 x64 and Ubuntu24.04/26.04, including WSL2, are the current paths. Windows needs WebView2
Evergreen; the .NET runtime is bundled. Allow25GB plus extra models/media/outputs. Installation
is online; models are not embedded in the EXE. Local language/model preparation and a synthetic
workflow check add installation time to reduce later downloads. AMD ASR remains **experimental**,
with CPU alignment/diarization and no physical AMD inference qualification.

## Privacy, security and known limits

The approved privacy policy was first publicly published/effective on **2026-12-03**, independently
of application release. Read [EN](https://github.com/Polikles/ewp-transcripts/blob/main/docs/security/privacy-policy-EN-v2.txt) /
[PL](https://github.com/Polikles/ewp-transcripts/blob/main/docs/security/privacy-policy-PL-v2.txt) and the self-contained
[security review](https://github.com/Polikles/ewp-transcripts/blob/main/docs/security/2026-12-03-security-privacy-review-EN-v20.md).

Supported telemetry controls default off, are checked before local work and can be checked in
Settings. Resource preparation/cache-only adapters reduce runtime downloading. **Fully offline
operation and absence of external dependency/OS connections cannot be guaranteed.** Local media,
transcripts, work and profiles are not encrypted by the app. Optional saved keys use the OS-user
credential store; its protection does not extend to recordings or outputs.

OpenRouter requests require `data_collection=deny` based on provider declarations; no independent
retention or mandatory ZDR guarantee is made. Cloud ASR can change underlying provider. Text
correction/translation requires an explicit provider selection bound to its model and consent.

The optional native network filter is **experimental, manual and OFF by default**. Enabling it
needs same-account UAC and restart. It covers the marked main EwP browser process on the computer,
not all helpers, Python, cloud traffic or OS brokers. It is not complete network isolation.
Third-party code/model/runtime behavior is a trust boundary, even after reasonable checks.

The EXE is **unsigned**: no Windows Authenticode certificate is included. GitHub attestations
check final bytes and build identity, not software safety or Windows reputation. Do not disable
system protections to install it. See [verification EN](https://github.com/Polikles/ewp-transcripts/blob/main/docs/VERIFY_DOWNLOADS.md) /
[PL](https://github.com/Polikles/ewp-transcripts/blob/main/docs/VERIFY_DOWNLOADS_PL.md).

## Validation and release boundary

Maintainer Windows testing of0.26.9 covers local large-v2 transcription, recovery/close, filter controls,
playback and normal filter-enabled repair/uninstall with data preservation.0.27.0 retains that
application behavior; its fresh model-free native/installer/provenance checks require their own
run evidence. Unit tests are not GPU tests. Full disconnected operation, unavailable GPUs and
every crash/failure path are not qualified. The0.27.0 Windows profile trial confirmed
personalization import, but found saved-work bugs: closing after import can fail with
`GUI_WORKSPACE_NAME_EXISTS`; reimport after saving can fail with `GUI_PROFILE_INVALID`
and duplicate workspace names can appear. Corrections are scheduled after the first release.
Keep separate copies of valuable saved work; importing a profile is not a full work backup.
Native zoom works at an unspecified scale; exact browser200% remains unmeasured. Full
cross-platform profile/media migration remains untested.

This first public release will become the reference for later public-version rollback tests;
pre-filter internal-version transitions are intentionally excluded. There is no Store/MSIX,
automatic publisher, free signing entitlement or newly promised AMD support in this release.
Pages, quick update, MSIX/Store research and further features follow the agreed post-release plan.


---

# Polski

Windows x64: pobierz **EwP-Setup-0.27.0.exe** z sekcji Assets. Plik jest **niepodpisany**.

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
od **2026-12-03**, niezależnie od wydania aplikacji: [PL](https://github.com/Polikles/ewp-transcripts/blob/main/docs/security/privacy-policy-PL-v2.txt) /
[EN](https://github.com/Polikles/ewp-transcripts/blob/main/docs/security/privacy-policy-EN-v2.txt). Szczegóły zawiera samowystarczalny
[raport bezpieczeństwa PL](https://github.com/Polikles/ewp-transcripts/blob/main/docs/security/2026-12-03-security-privacy-review-PL-v20.md).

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
[PL](https://github.com/Polikles/ewp-transcripts/blob/main/docs/VERIFY_DOWNLOADS_PL.md) / [EN](https://github.com/Polikles/ewp-transcripts/blob/main/docs/VERIFY_DOWNLOADS.md).

## Sprawdzenia i granica publikacji

Testy ręczne na Windows dla0.26.9 obejmują lokalną transkrypcję large-v2, odtwarzanie,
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
