# Instrukcja użytkownika

Instrukcja opisuje interfejs EwP Transcripts. Język interfejsu wybiera się osobno od języka nagrania. Wszystkie rozdziały są dołączone do programu i otwierają się bez internetu. Numeracja instrukcji odpowiada krokom widocznym u góry poszczególnych etapów. Podczas czytania pozostaw otwartą kartę programu.

## Zacznij tutaj

Jeśli zaczynasz pracę z EwP, przeczytaj rozdział [Instalacja i aktualizacje](installation.md) dla Windows 11 albo WSL2 z Ubuntu 24.04/26.04.

### Uzyskaj transkrypcję

```text
Audio / wideo
↓
Zaplanuj i potwierdź
↓
Dodaj do kolejki
↓
Uruchom kolejkę
↓
ASR lokalne lub OpenRouter
↓
Wynik canonical JSON
↑
Importuj istniejący JSON
```

1. **Wybierz katalog wyników i wejście.** Dodaj audio lub wideo albo istniejący plik `*_results.json` z EwP (canonical JSON). Zaimportowany wynik trafia od razu do kolejek weryfikacji jako ukończona transkrypcja, z pominięciem automatycznego rozpoznawania mowy (ASR).
2. **Przygotuj kolejkę dla audio lub wideo.** Ustaw język, mówców i model dla każdego nagrania. Kliknij **Zaplanuj przetwarzanie**, sprawdź cały plan, potwierdź go i wybierz **Dodaj do kolejki**. Na tym etapie możesz sprawdzić całą kolejkę przed przetwarzaniem.
3. **Uruchom kolejkę.** Wcześniej przygotowany model lokalny przetwarza nagranie na tym komputerze. Jeśli wybierzesz ASR OpenRouter, potwierdź wysyłkę audio dla przygotowanych zadań przed kliknięciem **Uruchom kolejkę**. Udana transkrypcja tworzy plik canonical JSON ze słowami, ich czasami i przypisaniami do mówców. Zobacz rozdział [Transkrypcja](transcribe.md).

### Zweryfikuj i wyeksportuj źródło

```text
Wynik canonical JSON
↓
Pomiń korektę lub wygeneruj
propozycję korekty
↓
Skoryguj wynik ręcznie
↓
Zapisz zweryfikowany przegląd
↓
Wyeksportuj napisy
```

- **Opcjonalna korekta.** Wygeneruj propozycję za pomocą OpenRouter, LM Studio lub Ollama. Wybierz konkretny model i, w razie potrzeby, słownik korekty. Po wybraniu **Pomiń korektę LLM** sprawdzasz transkrypcję taką jaką podał ASR. Zobacz rozdział [Opcjonalna korekta](optional-correction.md).
- **Ręczna weryfikacja źródła.** Odsłuchaj zaznaczony fragment nagrania, jeśli jest dostępny, i popraw tekst, nazwy własne oraz przypisania mówców. Przycisk **Zatwierdź** zapisuje i sprawdza poprawność szkicu. Potwierdź ręczne sprawdzenie i wybierz **Zapisz i przygotuj do eksportu**. Wybierz formaty i użyj **Eksportuj zweryfikowaną wersję**. Na tym możesz zakończyć pracę lub wrócić później do tłumaczenia. Zobacz rozdziały [Weryfikacja i eksport źródła](source-review.md) oraz [Pliki i eksporty](outputs.md).

### Przetłumacz i zweryfikuj tekst w drugim języku (opcjonalnie)

```text
Transkrypcja źródłowa
↓
Tłumacz ręcznie lub wygeneruj
propozycję tłumaczenia
↓
Skoryguj ręcznie
↓
Zapisz sprawdzone tłumaczenie
↓
Wyeksportuj tłumaczenie
```

- **Wybierz źródło i kierunek.** Najlepiej użyj ręcznie zweryfikowanego wyniku ASR z poprzednich kroków. Jeśli wybierzesz tekst przed ręczną weryfikacją, program odnotuje stan źródła. Użyj **Pomiń tłumaczenie LLM**, aby tłumaczyć ręcznie, albo wybierz OpenRouter, LM Studio lub Ollama, aby wygenerować szkic tłumaczenia. Słownik tłumaczenia może dostarczyć terminów dla tego kierunku. Zobacz rozdział [Opcjonalne tłumaczenie](optional-translation.md).
- **Ręczna weryfikacja tłumaczenia.** Porównaj każdą jednostkę ze źródłem i sprawdź znaczenie, nazwy własne oraz mówców. Użyj **Zastosuj tłumaczenie**, potwierdź ręczne sprawdzenie znaczenia, a potem wybierz **Zapisz i przygotuj do eksportu**. Wybierz formaty i użyj **Zatwierdź i eksportuj**. Sprawdź wyeksportowane pliki przed udostępnieniem. Zobacz rozdział [Weryfikacja tłumaczenia i eksport](translation-review.md).

### Sprawdź, jakie dane są wysyłane

- **ASR.** Lokalna transkrypcja korzysta z przygotowanych podczas instalacji modeli. ASR OpenRouter przesyła audio po jawnej zgodzie na wysłanie audio dla przygotowanych zadań. Dostawca obsługujący żądanie w chmurze może się zmieniać i nie mam na to wpływu.
- **Korekta i tłumaczenie.** API przesyła tekst oraz potrzebne dane słownikowe lub kontekst do wybranego serwera (lokalnego lub w chmurze). Potwierdź przekazanie danych dla danej operacji także wtedy, gdy serwer działa na tym komputerze. OpenRouter wymaga też jawnego wyboru dostawcy dla wskazanego modelu tekstowego. Jeśli używasz lokalnych modeli, zobacz [konfigurację i zasady prywatności Ollama](ollama.md).
- **Kontrola przed udostępnieniem.** Sprawdzenie dostawcy i odświeżenie cen nie wysyłają nagrań ani nie oznaczają zgody na wysłanie danych. Lokalne API działają w osobnych procesach i mają własne logi oraz połączenia. EwP wyłącza znane mechanizmy telemetrii w stosowanych zależnościach programu. Inne komponenty i system operacyjny wciąż mogą nawiązywać połączenia z siecią. Nie gwarantuję możliwości pracy w pełni offline.
- **Kontrola jakości wyników.** Traktuj surowy wynik ASR i propozycje modeli jako szkice. Sprawdź je ręcznie przed użyciem i eksportem.

## Zachowaj i przenieś pracę

- **Zapisana praca** przywraca wybór plików, plany, odwołania do zadań w kolejce i punkty zapisu szkiców. Zapisz pracę przed zamknięciem programu, a potem wczytaj ją wraz z powiązanymi plikami, aby pracować dalej. Zobacz rozdział [Zapisana praca i porządkowanie](saved-work.md).
- **Profile** przenoszą preferencje, palety kolorów, wpisy katalogów i opcjonalnie wersje słowników. Eksport profilu nie zawiera nagrań, wyników transkrypcji, zapisanych kluczy API ani zgód na przetwarzanie. Zobacz rozdział [Ustawienia i informacje](settings.md).
- **Słowniki** przechowują terminy i konwencje projektu w kolejnych wersjach. Wersję możesz importować lub eksportować osobno. Wybierz ją dla danej korekty lub tłumaczenia. Samodzielnie porównaj propozycję ze źródłem. Zobacz rozdział [Słowniki](dictionaries.md).
- **Kopie zapasowe** obejmują zapis pracy, powiązane nagrania, wyniki, pliki weryfikacji i wybrane katalogi zewnętrzne. Program zapisuje pliki robocze bez szyfrowania. Po odtworzeniu sprawdź ścieżki do plików i ponownie wyraź zgodę przed wysłaniem danych. Zobacz rozdział [Kopie zapasowe i przenoszenie pracy](backups.md).

W sprawach konfiguracji i diagnostyki zobacz [Rozwiązywanie problemów](troubleshooting.md), [instalację Windows](windows-native.md), [naprawę po aktualizacji Ubuntu](ubuntu-upgrade.md) i [obsługę z terminala](cli.md).

## Zalecany sprzęt

Do w pełni lokalnej transkrypcji zalecam **kartę NVIDIA RTX serii 30xx lub nowszą z co
najmniej 12 GB VRAM**, **32 GB RAM**, procesor z **co najmniej 8 rdzeniami** i SSD z **co
najmniej 25 GB wolnego miejsca** oraz miejscem na dodatkowe modele, nagrania i wyniki.
Referencyjna konfiguracja to **RTX 3090/24 GB**. Mniejsza ilość VRAM może wystarczyć, ale nie była
testowana; **poniżej 12 GB VRAM zalecam transkrypcję w chmurze**.

Transkrypcja w chmurze i praca z gotowymi wynikami nie wymagają karty NVIDIA. ASR na AMD w
Windows jest eksperymentalne i nie zostało sprawdzone na fizycznej karcie AMD. Praca lokalna
wymaga zgodnych sterowników i bibliotek; zobacz [szczegółową zgodność](https://github.com/Polikles/ewp-transcripts/blob/main/docs/HARDWARE.md).

## Zakres obsługi

EwP obsługuje jednego użytkownika na lokalnym komputerze i nasłuchuje wyłącznie na adresie lokalnym (loopback). Dokładność rozpoznawania zależy od nagrania, języka i wybranego modelu.
