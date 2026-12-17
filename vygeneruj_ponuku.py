"""Generátor cenovej ponuky do PDF z dát v priečinku inputs/."""

import csv
import json
import re
import shutil
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# Cesty k vstupom a výstupu (relatívne k umiestneniu skriptu)
ZAKLAD = Path(__file__).resolve().parent
INPUTS = ZAKLAD / "inputs"
TO_BE_PROCESSED = INPUTS / "to_be_processed"
GENERATED = INPUTS / "generated"
OUTPUTS = ZAKLAD / "outputs"
LOG_SUBOR = OUTPUTS / "spracovanie.log"

# Farby dokumentu
FARBA_HLAVICKY = colors.HexColor("#1F6F43")
FARBA_RIADKU = colors.HexColor("#EEF5F0")
FARBA_CIARY = colors.HexColor("#B9D3C2")

# Kandidáti na súbory fontu Arial (Windows), záložne Liberation/Noto Sans (Linux)
FONTY = {
    "Arial": ["C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/TTF/LiberationSans-Regular.ttf", "/usr/share/fonts/noto/NotoSans-Regular.ttf"],
    "Arial-Bold": ["C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/TTF/LiberationSans-Bold.ttf", "/usr/share/fonts/noto/NotoSans-Bold.ttf"],
    "Arial-Italic": ["C:/Windows/Fonts/ariali.ttf", "/usr/share/fonts/TTF/LiberationSans-Italic.ttf", "/usr/share/fonts/noto/NotoSans-Italic.ttf"],
    "Arial-BoldItalic": ["C:/Windows/Fonts/arialbi.ttf", "/usr/share/fonts/TTF/LiberationSans-BoldItalic.ttf", "/usr/share/fonts/noto/NotoSans-BoldItalic.ttf"],
}


def registruj_fonty() -> None:
    """Zaregistruje celú rodinu fontov Arial, aby fungovala diakritika aj znak €."""
    for nazov, kandidati in FONTY.items():
        cesta = next((c for c in kandidati if Path(c).exists()), None)
        if cesta is None:
            raise FileNotFoundError(f"Nenašiel sa súbor fontu pre {nazov}")
        pdfmetrics.registerFont(TTFont(nazov, cesta))
    pdfmetrics.registerFontFamily(
        "Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-BoldItalic"
    )


def nacitaj_firmu_cennik(cesta_firma: Path, cesta_cennik: Path) -> tuple[dict, list[dict]]:
    """Načíta údaje o firme z JSON a položky cenníka z CSV."""
    with open(cesta_firma, encoding="utf-8") as subor:
        firma = json.load(subor)

    with open(cesta_cennik, encoding="utf-8", newline="") as subor:
        polozky = [
            {kluc: hodnota.strip() for kluc, hodnota in riadok.items() if kluc is not None}
            for riadok in csv.DictReader(subor, skipinitialspace=True)
        ]
    for polozka in polozky:
        polozka["cena_bez_dph"] = float(polozka["cena_bez_dph"])

    return firma, polozky


def vytvor_cestu_pdf(meno_zakaznika: str) -> Path:
    """Vytvorí cestu k PDF s poradovým číslom a menom zákazníka v outputs/."""
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    existujuce = sorted(OUTPUTS.glob("*.pdf"))
    poradie = len(existujuce) + 1
    bez_diakritiky = unicodedata.normalize("NFKD", meno_zakaznika).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "_", bez_diakritiky.lower()).strip("_") or "zakaznik"
    return OUTPUTS / f"{poradie:03d}_ponuka_{slug}.pdf"


def formatuj_cenu(suma: float) -> str:
    """Naformátuje sumu po slovensky, napr. 1 234,50 €."""
    text = f"{suma:,.2f}".replace(",", " ").replace(".", ",")
    return f"{text}\u00a0€"


def vytvor_styly() -> dict[str, ParagraphStyle]:
    """Pripraví štýly odsekov s fontom Arial."""
    zaklad = getSampleStyleSheet()
    return {
        "normal": ParagraphStyle("normal", parent=zaklad["Normal"], fontName="Arial", fontSize=10, leading=13),
        "maly": ParagraphStyle("maly", parent=zaklad["Normal"], fontName="Arial", fontSize=8.5, leading=11),
        "firma": ParagraphStyle("firma", parent=zaklad["Normal"], fontName="Arial", fontSize=9, leading=12, alignment=TA_RIGHT),
        "nadpis": ParagraphStyle("nadpis", parent=zaklad["Title"], fontName="Arial-Bold", fontSize=20, leading=24, alignment=0, textColor=FARBA_HLAVICKY),
        "hlavicka": ParagraphStyle("hlavicka", parent=zaklad["Normal"], fontName="Arial-Bold", fontSize=9, leading=11, textColor=colors.white),
        "hlavicka_vpravo": ParagraphStyle("hlavicka_vpravo", parent=zaklad["Normal"], fontName="Arial-Bold", fontSize=9, leading=11, textColor=colors.white, alignment=TA_RIGHT),
        "vpravo": ParagraphStyle("vpravo", parent=zaklad["Normal"], fontName="Arial", fontSize=9, leading=11, alignment=TA_RIGHT),
    }


def vytvor_hlavicku(firma: dict, styly: dict[str, ParagraphStyle]) -> Table:
    """Vytvorí neviditeľnú 2-stĺpcovú tabuľku: logo vľavo, údaje firmy vpravo."""
    cesta_loga = INPUTS / "logo.png"
    sirka, vyska = ImageReader(str(cesta_loga)).getSize()
    logo_sirka = 35
    logo = Image(str(cesta_loga), width=logo_sirka, height=logo_sirka * vyska / sirka)
    udaje = Paragraph(
        f"<b>{escape(firma['nazov'])}</b><br/>{escape(firma['adresa'])}<br/>IČO: {escape(firma['ico'])}<br/>{escape(firma['kontakt'])}",
        styly["firma"],
    )
    hlavicka = Table([[logo, udaje]], colWidths=[60 * mm, 114 * mm])
    hlavicka.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("RIGHTPADDING", (-1, 0), (-1, 0), 0),
    ]))
    return hlavicka


def vytvor_tabulku(polozky: list[dict], styly: dict[str, ParagraphStyle]) -> Table:
    """Vytvorí tabuľku položiek so zalamovaním popisov a cenami zarovnanými doprava."""
    data = [[
        Paragraph("Položka", styly["hlavicka"]),
        Paragraph("Popis", styly["hlavicka"]),
        Paragraph("Mn.", styly["hlavicka_vpravo"]),
        Paragraph("MJ", styly["hlavicka"]),
        Paragraph("Cena bez DPH", styly["hlavicka_vpravo"]),
    ]]
    for polozka in polozky:
        mnozstvo = polozka.get("mnozstvo", 1)
        mnozstvo_text = f"{mnozstvo:g}" if isinstance(mnozstvo, float) else str(mnozstvo)
        cena_spolu = polozka["cena_bez_dph"] * mnozstvo
        data.append([
            Paragraph(f"<b>{escape(polozka['nazov'])}</b><br/><font size=7.5>{escape(polozka['kategoria'])}</font>", styly["maly"]),
            Paragraph(escape(polozka["popis"]), styly["maly"]),
            Paragraph(mnozstvo_text, styly["vpravo"]),
            Paragraph(escape(polozka["jednotka"]), styly["maly"]),
            Paragraph(formatuj_cenu(cena_spolu), styly["vpravo"]),
        ])

    tabulka = Table(data, colWidths=[38 * mm, 78 * mm, 14 * mm, 14 * mm, 30 * mm], repeatRows=1)
    styl = [
        ("BACKGROUND", (0, 0), (-1, 0), FARBA_HLAVICKY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, FARBA_CIARY),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    # Jemné striedanie farby riadkov
    for riadok in range(2, len(data), 2):
        styl.append(("BACKGROUND", (0, riadok), (-1, riadok), FARBA_RIADKU))
    tabulka.setStyle(TableStyle(styl))
    return tabulka


def vytvor_suhrn(polozky: list[dict], firma: dict, zlava_percent: float, styly: dict[str, ParagraphStyle]) -> Table:
    """Vypočíta a vytvorí súhrn: medzisúčet, zľava, po zľave, DPH a celková suma."""
    medzisucet = sum(p["cena_bez_dph"] * p.get("mnozstvo", 1) for p in polozky)
    zlava = round(medzisucet * zlava_percent / 100, 2)
    po_zlave = medzisucet - zlava
    dph = round(po_zlave * firma["sadzba_dph"] / 100, 2)
    celkom = po_zlave + dph

    riadky = [("Medzisúčet bez DPH", formatuj_cenu(medzisucet))]
    if zlava_percent > 0:
        riadky.extend([
            (f"Zľava {zlava_percent:g} %", "−" + formatuj_cenu(zlava)),
            ("Po zľave", formatuj_cenu(po_zlave)),
        ])
    riadky.extend([
        (f"DPH {firma['sadzba_dph']} %", formatuj_cenu(dph)),
        ("<b>CELKOM S DPH</b>", f"<b>{formatuj_cenu(celkom)}</b>"),
    ])
    data = [[Paragraph(nazov, styly["vpravo"]), Paragraph(suma, styly["vpravo"])] for nazov, suma in riadky]
    suhrn = Table(data, colWidths=[50 * mm, 28 * mm], hAlign="RIGHT")
    suhrn.setStyle(TableStyle([
        ("LINEABOVE", (0, -1), (-1, -1), 1, FARBA_HLAVICKY),
        ("BACKGROUND", (0, -1), (-1, -1), FARBA_RIADKU),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return suhrn


def vygeneruj_pdf(firma: dict, polozky: list[dict], zakaznik: dict, cesta: Path) -> None:
    """Poskladá story z jednotlivých častí a uloží PDF."""
    styly = vytvor_styly()
    dnes = date.today()
    platnost = dnes + timedelta(days=firma["platnost_dni"])

    story = [
        vytvor_hlavicku(firma, styly),
        Spacer(1, 10 * mm),
        Paragraph("Cenová ponuka", styly["nadpis"]),
        Paragraph(
            f"Dátum: {dnes:%d. %m. %Y} &nbsp;&nbsp;|&nbsp;&nbsp; Platnosť do: {platnost:%d. %m. %Y} ({firma['platnost_dni']} dní)",
            styly["normal"],
        ),
        Spacer(1, 4 * mm),
        Paragraph(f"Zákazník: <b>{escape(zakaznik['nazov'])}</b>", styly["normal"]),
        Spacer(1, 4 * mm),
        Paragraph(f"{escape(zakaznik['oslovenie'])},", styly["normal"]),
        Paragraph(escape(firma["uvodna_veta"]), styly["normal"]),
        Spacer(1, 6 * mm),
        vytvor_tabulku(polozky, styly),
        Spacer(1, 4 * mm),
        vytvor_suhrn(polozky, firma, zakaznik["zlava_percent"], styly),
        Spacer(1, 10 * mm),
        Paragraph(f"<i>{escape(firma['zaverecna_poznamka'])}</i>", styly["maly"]),
    ]

    cesta.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(cesta), pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm, bottomMargin=15 * mm,
        title="Cenová ponuka", author=firma["nazov"],
    )
    doc.build(story)


def vypis_cennik(polozky: list[dict]) -> None:
    """Vypíše očíslovaný zoznam všetkých položiek z cenníka."""
    print("\nDostupné položky cenníka:")
    for index, polozka in enumerate(polozky, start=1):
        cena = formatuj_cenu(polozka["cena_bez_dph"])
        print(f"  {index:2d}. {polozka['nazov']} ({polozka['kategoria']}) – {cena} / {polozka['jednotka']}")
    print()


def vyber_polozky(polozky: list[dict]) -> list[dict]:
    """Nechá používateľa vybrať položky podľa čísel oddelených čiarkou."""
    pocet = len(polozky)
    while True:
        vstup = input("Zadaj čísla položiek oddelené čiarkou (napr. 1,3,5): ").strip()
        if not vstup:
            print("Zadaj aspoň jedno číslo položky.")
            continue
        casti = [c.strip() for c in vstup.split(",") if c.strip()]
        try:
            cisla = [int(c) for c in casti]
        except ValueError:
            print("Neplatný vstup – zadaj celé čísla oddelené čiarkou.")
            continue
        if not cisla or any(c < 1 or c > pocet for c in cisla):
            print(f"Čísla musia byť v rozsahu 1 až {pocet}.")
            continue
        # Zachová poradie výberu a odstráni prípadné duplicity
        jedinecne = list(dict.fromkeys(cisla))
        return [polozky[c - 1] for c in jedinecne]


def nacitaj_vstupy_pouzivatela(polozky: list[dict]) -> tuple[list[dict], dict]:
    """Interaktívne načíta vybrané položky, zľavu a údaje zákazníka."""
    vypis_cennik(polozky)
    vybrane = vyber_polozky(polozky)

    while True:
        zlava_text = input("Výška zľavy v % (Enter = 0): ").strip().replace(",", ".")
        if not zlava_text:
            zlava = 0.0
            break
        try:
            zlava = float(zlava_text)
        except ValueError:
            print("Neplatná hodnota zľavy – zadaj číslo od 0 do 100.")
            continue
        if 0 <= zlava <= 100:
            break
        print("Zľava musí byť v rozsahu 0 až 100 %.")

    while True:
        nazov = input("Názov / firma zákazníka: ").strip()
        if nazov:
            break
        print("Názov zákazníka nemôže byť prázdny.")

    oslovenie = input("Oslovenie zákazníka (Enter = Vážený zákazník): ").strip() or "Vážený zákazník"

    zakaznik = {
        "nazov": nazov,
        "oslovenie": oslovenie,
        "zlava_percent": zlava,
    }
    return vybrane, zakaznik


def zapis_log(nazov_suboru: str, stav: str, detail: str) -> None:
    """Zapíše jeden riadok o spracovaní súboru do outputs/spracovanie.log."""
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    cas = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_SUBOR, "a", encoding="utf-8") as subor:
        subor.write(f"[{cas}] {nazov_suboru} | {stav} | {detail}\n")


def nacitaj_poziadavku_json(cesta_json: Path, cennik: list[dict]) -> tuple[list[dict], dict]:
    """Načíta a zvaliduje JSON požiadavku zo súboru; pri chybe vyhodí ValueError."""
    try:
        with open(cesta_json, encoding="utf-8") as subor:
            data = json.load(subor)
    except json.JSONDecodeError as chyba:
        raise ValueError(f"Neplatný formát JSON ({chyba})") from chyba

    if not isinstance(data, dict):
        raise ValueError("Koreňový prvok JSON musí byť objekt")

    for kluc in ("zakaznik", "oslovenie", "zlava", "polozky"):
        if kluc not in data:
            raise ValueError(f"Chýbajúci údaj: {kluc}")

    nazov = data["zakaznik"]
    oslovenie = data["oslovenie"]
    if not isinstance(nazov, str) or not nazov.strip():
        raise ValueError("Chýbajúci alebo prázdny údaj: zakaznik")
    if not isinstance(oslovenie, str) or not oslovenie.strip():
        raise ValueError("Chýbajúci alebo prázdny údaj: oslovenie")

    zlava = data["zlava"]
    if isinstance(zlava, bool) or not isinstance(zlava, (int, float)):
        raise ValueError("Neplatná hodnota zľavy (očakáva sa číslo)")
    if not (0 <= zlava <= 50):
        raise ValueError(f"Zľava mimo povoleného rozsahu 0–50 %: {zlava}")

    surove_polozky = data["polozky"]
    if not isinstance(surove_polozky, list) or not surove_polozky:
        raise ValueError("Chýbajúci alebo prázdny zoznam položiek: polozky")

    vybrane = []
    pocet_cennika = len(cennik)
    for idx, zaznam in enumerate(surove_polozky, start=1):
        if not isinstance(zaznam, dict):
            raise ValueError(f"Položka #{idx} nie je objekt")
        if "cislo" not in zaznam or "mnozstvo" not in zaznam:
            raise ValueError(f"Položka #{idx} nemá povinné údaje 'cislo' a 'mnozstvo'")
        cislo = zaznam["cislo"]
        mnozstvo = zaznam["mnozstvo"]
        if isinstance(cislo, bool) or not isinstance(cislo, int):
            raise ValueError(f"Neplatné číslo položky v zázname #{idx}: {cislo}")
        if not (1 <= cislo <= pocet_cennika):
            raise ValueError(f"Neexistujúca položka č. {cislo} (platný rozsah 1–{pocet_cennika})")
        if isinstance(mnozstvo, bool) or not isinstance(mnozstvo, (int, float)) or mnozstvo <= 0:
            raise ValueError(f"Neplatné množstvo pre položku č. {cislo}: {mnozstvo}")

        polozka = dict(cennik[cislo - 1])
        polozka["mnozstvo"] = mnozstvo
        vybrane.append(polozka)

    zakaznik = {
        "nazov": nazov.strip(),
        "oslovenie": oslovenie.strip(),
        "zlava_percent": float(zlava),
    }
    return vybrane, zakaznik


def spracuj_priecinok(firma: dict, cennik: list[dict], subory: list[Path]) -> None:
    """Spracuje JSON súbory z TO_BE_PROCESSED jeden po druhom."""
    GENERATED.mkdir(parents=True, exist_ok=True)
    for cesta_json in subory:
        try:
            vybrane_polozky, zakaznik = nacitaj_poziadavku_json(cesta_json, cennik)
            subor_pdf = vytvor_cestu_pdf(zakaznik["nazov"])
            vygeneruj_pdf(firma, vybrane_polozky, zakaznik, subor_pdf)
            ciel = GENERATED / cesta_json.name
            shutil.move(str(cesta_json), str(ciel))
            zapis_log(cesta_json.name, "OK", f"PDF: {subor_pdf.name} -> {ciel.relative_to(ZAKLAD)}")
            print(f"Spracované: {cesta_json.name} -> {subor_pdf}")
        except Exception as chyba:
            zapis_log(cesta_json.name, "CHYBA", str(chyba))
            print(f"Chyba pri spracovaní {cesta_json.name}: {chyba}")


if __name__ == "__main__":
    registruj_fonty()
    firma, polozky = nacitaj_firmu_cennik(INPUTS / "firma.json", INPUTS / "cennik.csv")
    json_subory = sorted(TO_BE_PROCESSED.glob("*.json")) if TO_BE_PROCESSED.exists() else []
    if json_subory:
        spracuj_priecinok(firma, polozky, json_subory)
    else:
        vybrane_polozky, zakaznik = nacitaj_vstupy_pouzivatela(polozky)
        subor_pdf = vytvor_cestu_pdf(zakaznik["nazov"])
        vygeneruj_pdf(firma, vybrane_polozky, zakaznik, subor_pdf)
        print(f"PDF uložené: {subor_pdf}")
