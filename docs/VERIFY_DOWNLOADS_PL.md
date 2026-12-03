# Sprawdzenie pobranego pliku

Instrukcja opisuje format wydania. Linki pobierania działają po publikacji odpowiedniej wersji.
Nieopublikowany kandydat z CI można sprawdzić, korzystając z dołączonej attestacji i niezależnie
sprawdzonego commita źródłowego. Pierwsze pliki EXE będą niepodpisane.
Weryfikacja pochodzenia nie usuwa ostrzeżeń Windows i nie potwierdza bezpieczeństwa programu.

Pobierz instalator, `attestation.sigstore.json` i `release-manifest.json` z TEGO SAMEGO
[wydania Polikles/ewp-transcripts](https://github.com/Polikles/ewp-transcripts/releases).
Oczekiwaną wersję i pełny, 40-znakowy commit źródłowy ustal niezależnie z opisu sprawdzonego
wydania/tagu. Nie ufaj wyłącznie manifestowi dołączonemu do nieznanego pliku. Zainstaluj aktualne
[oficjalne GitHub CLI](https://cli.github.com/) obsługujące `gh attestation verify` (zalecane2.106.0 lub nowsze; minimum2.102.0).

W PowerShell zastąp przykładowe wartości rzeczywistą wersją i commitem:

```powershell
$ewpVersion = 'X.Y.Z'
$ewpExpectedSource = '<pelny commit ze sprawdzonego wydania>'
gh attestation verify ".\EwP-Setup-$ewpVersion.exe" --repo Polikles/ewp-transcripts --signer-workflow Polikles/ewp-transcripts/.github/workflows/distribution.yml --signer-digest $ewpExpectedSource --source-digest $ewpExpectedSource --source-ref refs/heads/main --deny-self-hosted-runners --predicate-type https://slsa.dev/provenance/v1 --bundle .\attestation.sigstore.json
if ($LASTEXITCODE -ne 0) { throw 'Nie udalo sie zweryfikowac pochodzenia; przerwij' }
```

Powtórz polecenie, zastępując nazwę EXE przez `release-manifest.json`, a następnie przez nazwy
skryptów pobierania lub ZIP-ów, których chcesz użyć. Sprawdź wersję, commit i hash pliku
w manifeście. Aby dodatkowo sprawdzić repozytorium obecnie używające tej nazwy, powtórz test
bez `--bundle`, korzystając z zapytania do GitHub. Lokalna attestacja potwierdza tożsamość
z momentu wystawienia i nie wykrywa późniejszych zmian nazw repozytorium. Weryfikacja może
wymagać pobrania danych zaufania lub uwierzytelnienia w API; nie gwarantujemy pracy offline.
Nie wpisuj tu kluczy API/HF i nie wyłączaj zabezpieczeń systemu, aby uruchomić instalator.

Jeśli masz kompletny katalog kandydata i sprawdzone źródła, Python 3.12 i GitHub CLI pozwolą
sprawdzić wszystkie dziewięć plików i zapisać NOWY plik wyników:

```powershell
python tools/release_artifacts.py verify --directory .\candidate\payload --bundle .\candidate\provenance\attestation.sigstore.json --version $ewpVersion --source $ewpExpectedSource --output .\verified-now.json
if ($LASTEXITCODE -ne 0) { throw 'Weryfikacja kandydata nie powiodla sie; przerwij' }
```

Pobrany `verification.json`, zgodne sumy kontrolne czy odczyt JSON nie zastępują sprawdzenia
podpisu. Poprawny wynik wiąże konkretne bajty z tożsamością workflow i źródłami; nie jest
niezależnym przeglądem kodu ani zależności. Zachowaj attestację razem z archiwalnym instalatorem.
Szczegóły: [procedura i ograniczenia (EN)](https://github.com/Polikles/ewp-transcripts/blob/main/docs/ATTESTATION_WORKFLOW.md),
[dokumentacja weryfikatora (EN)](https://cli.github.com/manual/gh_attestation_verify).
