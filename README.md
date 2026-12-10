# Generátor cenovej ponuky (`vygeneruj_ponuku.py`)

## Cieľ projektu
Cieľom projektu je automatizovať tvorbu cenovej ponuky vo formáte PDF na základe firemných údajov, loga a cenníka uložených v priečinku `inputs/`. Výsledný dokument sa ukladá do priečinka `outputs/`.

## Stručné zadanie
1. Načítať všetky vstupné dáta z priečinka `inputs/` (`firma.json`, `cennik.csv`, `logo.png`).
2. Použiť knižnicu `reportlab` cez `platypus` (`SimpleDocTemplate`, `Paragraph`, `Image`, `Table`, `Spacer`) bez priameho kreslenia cez `canvas`.
3. Zaregistrovať celú rodinu fontov **Arial** (prípadne záložné fonty na Linuxe), aby správne fungovala slovenská diakritika a znak `€`.
4. Vygenerovať PDF s hlavičkou (logo šírky `35 px` vľavo, údaje firmy vpravo), úvodom s dátumom, platnosťou a zákazníkom, tabuľkou položiek, cenovým súhrnom (medzisúčet, zľava, DPH, celkom s DPH) a záverečnou poznámkou.
5. Uložiť PDF do `outputs/` s poradovým číslom a menom zákazníka v názve (napr. `001_ponuka_testovaci_zakaznik.pdf`).

## Štruktúra priečinka
* `vygeneruj_ponuku.py` – hlavný skript na generovanie PDF
* `zadanie.md` – detailné zadanie úlohy
* `inputs/firma.json` – údaje firmy, sadzba DPH, platnosť ponuky v dňoch, úvodná veta a záverečná poznámka
* `inputs/cennik.csv` – cenník položiek (`kategoria`, `nazov`, `popis`, `jednotka`, `cena_bez_dph`)
* `inputs/logo.png` – logo firmy zobrazené v hlavičke
* `outputs/` – priečinok s vygenerovanými PDF súbormi

## Ako skript funguje
Skript po spustení vykoná tieto kroky:
1. **`registruj_fonty()`** – nájde a zaregistruje fonty rodiny `Arial` (na Windows v `C:/Windows/Fonts`, na Linuxe záložne `Liberation Sans` alebo `Noto Sans`).
2. **`nacitaj_firmu_cennik()`** – načíta konfiguráciu firmy z `inputs/firma.json` a položky z `inputs/cennik.csv` (vrátane orezania medzier a prevodu `cena_bez_dph` na `float`).
3. **`vytvor_cestu_pdf()`** – spočíta existujúce PDF súbory v `outputs/`, určí ďalšie poradové číslo (`001`, `002`, …) a vytvorí názov súboru s menom zákazníka bez diakritiky.
4. **`vygeneruj_pdf()`** – poskladá jednotlivé časti dokumentu:
   * **`vytvor_hlavicku()`** – 2-stĺpcová neviditeľná tabuľka s logom vľavo a údajmi firmy vpravo.
   * **`vytvor_tabulku()`** – tabuľka položiek so zalamovaním popisov a cenami zarovnanými doprava.
   * **`vytvor_suhrn()`** – výpočet medzisúčtu, zľavy, sumy po zľave, DPH a celkovej sumy s DPH.
   * Výsledný `story` uloží do PDF pomocou `SimpleDocTemplate`.

## Požiadavky a spustenie
* **Python** (napr. 3.13)
* Knižnica **`reportlab`**:
  ```powershell
  pip install reportlab
  ```

Spustenie z terminálu v priečinku projektu:
```powershell
python vygeneruj_ponuku.py
```
*(Ak máš na počítači viacero verzií Pythonu a `reportlab` je nainštalovaný v konkrétnom z nich, použi napr. `py -3.13 vygeneruj_ponuku.py`.)*
