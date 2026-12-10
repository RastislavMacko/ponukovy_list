# Changelog

## [1.1.0] - 2026-12-10 – Interaktívny výber položiek a údajov zákazníka

### Zmenené
- **Interaktívny vstup v `vygeneruj_ponuku.py`:**
  - Namiesto pevného slovníka `ZAKAZNIK` a automatického vloženia všetkých položiek z cenníka skript po novom:
    1. vypíše očíslovaný zoznam všetkých položiek z `inputs/cennik.csv` (`vypis_cennik`),
    2. nechá používateľa zadať čísla vybraných položiek oddelené čiarkou s validáciou rozsahu a odstránením duplicít (`vyber_polozky`),
    3. vypýta si výšku zľavy v % (`Enter = 0`), názov/firmu zákazníka a oslovenie (`nacitaj_vstupy_pouzivatela`),
    4. až následne vygeneruje PDF do `outputs/`.
- **Súhrn v PDF (`vytvor_suhrn`):** riadky so zľavou a sumou po zľave sa zobrazujú iba vtedy, ak je zľava väčšia ako `0 %`.
- **Dokumentácia (`zadanie.md`):** upravené požiadavky na funkčnosť a popis úvodu PDF podľa nového interaktívneho správania.

---

## [1.0.0] - 2026-12-10 – Prvá funkčná verzia

### Pridané
- **Skript `vygeneruj_ponuku.py`:**
  - Načítanie údajov firmy z `inputs/firma.json`, položiek cenníka z `inputs/cennik.csv` a loga z `inputs/logo.png`.
  - Registrácia celej rodiny fontov `Arial` pre správne zobrazovanie slovenskej diakritiky a znaku `€`.
  - Generovanie PDF ponukového listu cez `reportlab` (`SimpleDocTemplate` a `story`) s hlavičkou, tabuľkou všetkých položiek cenníka, výpočtom medzisúčtu, zľavy, DPH a celkovej sumy a so záverečnou poznámkou.
  - Použitý pevný fiktívny zákazník (`Testovací zákazník`, zľava `10 %`) a uloženie výstupu s poradovým číslom do `outputs/` (napr. `001_ponuka_testovaci_zakaznik.pdf`).
- **Zadanie `zadanie.md`:** úvodná špecifikácia funkčnosti, technológií a vzhľadu PDF.
