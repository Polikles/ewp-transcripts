# EwP Transcripts 0.27.2

Wersja poprawia import i eksport profilu, zapis przy zamykaniu oraz zapamiętuje plany wybranych
nagrań sprzed dodania do kolejki. Nowy niezależny odcinek zachowuje
wcześniejsze plany; zmiana składu lub ustawień odcinka unieważnia powiązany podgląd.
Odtworzenie nie uruchamia planowania, kolejki ani transkrypcji i nie przywraca zgód.

Jawne dodanie do kolejki sprawdza lokalnie aktualność przywróconych metadanych względem plików
i wyników przed zwykłymi kontrolami dodawania. Po restarcie oznacza to dodatkową lokalną inspekcję;
zmieniony plan trzeba ponownie zaplanować i sprawdzić. Podgląd nie zawiera mediów, transkrypcji,
kluczy ani potwierdzeń. Przenosi go format 4; wcześniejsze 1–3 nadal są czytelne w nowej wersji.
Zachowaj osobne kopie przed powrotem do starszej aplikacji, która nie odczytuje formatu 4.

README ma cały EN, następnie PL; dokumentacja/pomoc i zalecenia sprzętowe są ujednolicone.
Piny bibliotek/modeli/runtime oraz kod obsługi sprzętu pozostają bez zmian.

[Instrukcja](../../docs/gui/pl/README.md) · [Changelog](../../CHANGELOG.md) · [Kontrole wydania](CHECKLIST.md).
Instalator nie jest podpisany. Attestacje potwierdzają pochodzenie, nie podpis Authenticode ani bezpieczeństwo.
