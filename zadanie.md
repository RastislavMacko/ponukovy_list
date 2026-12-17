# Zadanie: Skript `vygeneruj_ponuku.py`

## Požiadavky na funkčnosť

1. Všetky dáta čítať z priečinka `inputs/`:
   - `inputs/firma.json`
   - `inputs/cennik.csv`
   - `inputs/logo.png`
2. Vypísať očíslovaný zoznam položiek z cenníka, nechať používateľa zadať čísla vybraných položiek (oddelené čiarkou), výšku zľavy v % (Enter = 0), názov/firmu zákazníka a oslovenie, a následne vygenerovať ponukový list vo formáte PDF.
3. Vygenerované PDF uložiť do priečinka `outputs/`. Do názvu súboru vložiť poradové číslo a meno zákazníka, napr. `001_ponuka_stavba_orava_s_r_o.pdf`.

## Technológie a štruktúra kódu

1. Použiť Python knižnicu `reportlab` cez `story` (`SimpleDocTemplate`, `Paragraph`, `Image`, `Table`, `Spacer`, …), **nepoužívať** `canvas`.
2. Dáta z JSON načítať pomocou knižnice `json` (nenačítavať `.md` súbory).
3. V kóde zaregistrovať celú rodinu fontov **Arial**, aby správne fungovala slovenská diakritika.
4. V kóde vytvoriť prehľadné sekcie s hlavnými metódami:
   - `registruj_fonty`
   - `nacitaj_firmu_cennik`
   - `vygeneruj_pdf`

## Vzhľad PDF

1. **Hlavička:** vľavo logo z `inputs/logo.png` (šírka `35 px`), vpravo údaje firmy (cez tabuľku bez okrajov).
2. **Úvod:** nadpis *Cenová ponuka*, dnešný dátum a údaje z `inputs/firma.json` (plus údaje zadaného zákazníka).
3. **Tabuľka položiek:** položka, cena, na konci medzisúčet.
4. **Päta:** záverečná poznámka z `inputs/firma.json`.

## Iterácia 4 — Dávkové spracovanie

1. Pri spustení skript skontroluje priečinok `inputs/to_be_processed/`:
   - Ak obsahuje `.json` súbory, spracuje ich postupne jeden po druhom (vrátane zadaného množstva pri položkách).
   - Ak je priečinok prázdny, program pokračuje štandardným interaktívnym režimom cez `input()`.
2. Každý platný JSON súbor sa vygeneruje do `outputs/` s poradovým číslom a menom zákazníka (napr. `007_ponuka_pekaren_s_r_o.pdf`) a následne sa presunie do `inputs/generated/`.
3. Chybný súbor (neplatný JSON, chýbajúci alebo prázdny údaj, neexistujúca položka cenníka, neplatné množstvo alebo zľava mimo rozsahu `0–50 %`) sa nepresúva — ostáva v `inputs/to_be_processed/`, program vypíše chybu a pokračuje ďalším súborom.
4. O každom spracovanom súbore (úspech aj chyba) sa zapíše záznam do `outputs/spracovanie.log`.

