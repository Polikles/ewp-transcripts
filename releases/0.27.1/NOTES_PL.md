# EwP Transcripts 0.27.1

Import i eksport profilu zachowują tożsamość zapisanej pracy po zapisie, restarcie i ponownym
imporcie. Przy scalaniu pierwszeństwo ma lokalnie zmieniona praca. Niezależne zapisy o tej samej
nazwie otrzymują różne nazwy; wcześniejsze duplikaty pozostają do porównania. Wielkość liter HEX
nie tworzy już dodatkowych palet.

Autozapis i zapis przy zamykaniu używają aktywnego obszaru pracy także po zaznaczeniu innego zapisu,
opcji „Zapisz jako nowy” lub innego katalogu. Dopiero jawny zapis albo wczytanie zmienia ten cel.
Błąd wejścia/wyjścia podczas importu wycofuje opublikowane zmiany; nie obejmuje to awarii systemu
lub zasilania pomiędzy zastąpieniami poszczególnych plików. Profil nadal nie zawiera mediów,
plików transkrypcji, kluczy ani zgód.

README ma pełny blok EN, następnie PL. Dokumentacja, pomoc offline i zalecenia sprzętowe są
ujednolicone; kod obsługi sprzętu oraz piny modeli i bibliotek pozostają bez zmian.

[Instrukcja](../../docs/gui/pl/README.md) · [Changelog](../../CHANGELOG.md) · [Kontrole wydania](CHECKLIST.md).
Instalator nie jest podpisany. Attestacje potwierdzają pochodzenie, nie podpis Authenticode ani
bezpieczeństwo programu. Przed publikacją potrzebna jest krótka próba profilu na Windows.
