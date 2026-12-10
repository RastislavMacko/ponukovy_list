# Zadanie: Skript `vygeneruj_ponuku.py`

## Požiadavky na funkčnosť

1. Všetky dáta čítať z priečinka `inputs/`:
   - `inputs/firma.json`
   - `inputs/cennik.csv`
   - `inputs/logo.png`
2. Načítať všetky položky z cenníka, vymyslieť testovacieho (fiktívneho) zákazníka a vygenerovať pre neho ponukový list vo formáte PDF.
3. Vygenerované PDF uložiť do priečinka `outputs/`. Do názvu súboru vložiť poradové číslo a meno zákazníka, napr. `001_ponuka_testovaci.pdf`.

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
2. **Úvod:** nadpis *Cenová ponuka*, dnešný dátum a údaje z `inputs/firma.json` (plus údaje testovacieho zákazníka).
3. **Tabuľka položiek:** položka, cena, na konci medzisúčet.
4. **Päta:** záverečná poznámka z `inputs/firma.json`.

