"""
Generator pliku Excel: 20 największych firm w Łodzi wraz z przychodami/zyskami.

Źródło rankingu: Lista 2000 Rzeczpospolitej 2024 (publikacja: grudzień 2025,
dane finansowe za rok 2024). Lista 2000 to coroczne zestawienie największych
przedsiębiorstw w Polsce uszeregowanych według przychodów ze sprzedaży.

Dane finansowe pochodzą z:
- raportów rocznych spółek (Rainbow Tours, TME)
- komunikatów prasowych spółek (Rossmann)
- sprawozdań finansowych złożonych w KRS (BEKO, Bonprix, SBS, Sklepy Komfort,
  Truvant, Onninen, Barry Callebaut)
- rankingu Lista 2000 Rzeczpospolitej (Pelion, PGF)
- prasy branżowej (Business Insider, Puls Biznesu, Rynek Zdrowia)

Tam, gdzie nie można było uzyskać dokładnej kwoty przychodów za 2024 r.,
podano szacunek na podstawie pozycji w rankingu Lista 2000 oraz dynamiki
zmian rok do roku - takie wiersze są wyraźnie oznaczone jako "szacunkowe".
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


# (pozycja_lista2000, nazwa, branza, przychody_2024_mln_pln, zysk_netto_2024_mln_pln, dokladnosc, zrodlo)
# dokladnosc: "dane" = oficjalne dane finansowe, "szac." = szacunek na podstawie pozycji w rankingu
DATA = [
    (1, 23, "Pelion SA GK", "Hurt farmaceutyczny",
     18400, 40.3, "dane", "Lista 2000 Rzeczpospolitej 2024 (rynekzdrowia.pl)"),
    (2, 31, "Rossmann Supermarkety Drogeryjne Polska sp. z o.o.", "Handel detaliczny (drogerie)",
     15020, 1470, "dane", "Sprawozdanie finansowe spółki za 2024 r. (rossmann.pl)"),
    (3, 85, "Polska Grupa Farmaceutyczna SA GK", "Hurt farmaceutyczny",
     7100, -19.2, "dane", "Lista 2000 Rzeczpospolitej 2024 (rynekzdrowia.pl)"),
    (4, 123, "BEKO Poland Manufacturing sp. z o.o.", "Produkcja AGD",
     5200, None, "dane", "Sprawozdanie KRS 2024 (businessinsider.com.pl)"),
    (5, 154, "Rainbow Tours SA GK", "Turystyka",
     4068, None, "dane", "Skonsolidowany raport roczny GK 2024 (ir.r.pl)"),
    (6, 199, "Barry Callebaut Manufacturing Polska sp. z o.o.", "Produkcja czekolady i wyrobów cukierniczych",
     3230, 94.2, "dane", "Sprawozdanie KRS za rok obrotowy 2023/2024 (businessinsight.pl)"),
    (7, 295, "Krotoski sp. z o.o. sp.k.", "Sprzedaż samochodów (dealer)",
     1700, None, "szac.", "Szacunek na podstawie pozycji w Liście 2000 i danych KRS"),
    (8, 296, "DOZ SA Direct sp.k.", "Hurt farmaceutyczny / sieć aptek",
     1700, None, "szac.", "Szacunek na podstawie pozycji w Liście 2000"),
    (9, 318, "Veolia Energia Łódź SA", "Ciepłownictwo i wytwarzanie energii",
     1600, None, "szac.", "Szacunek (spadek -8,35% r/r) - emis.com / Lista 2000"),
    (10, 356, "SKY Quant sp. z o.o.", "Handel energią elektryczną",
     1400, None, "szac.", "Szacunek (wzrost +84,7% r/r) - emis.com / Lista 2000"),
    (11, 395, "Flextronics Logistics Poland sp. z o.o.", "Logistyka i magazynowanie",
     1300, None, "szac.", "Szacunek (wzrost +138% r/r) - emis.com / Lista 2000"),
    (12, 449, "Onninen sp. z o.o.", "Hurt instalacyjno-techniczny",
     1452, None, "dane", "Sprawozdanie KRS 2024 (z 1 549 mln w 2023, -6,29%)"),
    (13, 559, "Atlas sp. z o.o.", "Materiały budowlane",
     1100, None, "szac.", "Szacunek na podstawie pozycji w Liście 2000"),
    (14, 635, "Truvant Europe sp. z o.o.", "Usługi przemysłowe (co-packing)",
     1205, None, "dane", "Sprawozdanie spółki 2024 (-8,75% z 1 321 mln)"),
    (15, 663, "Transfer Multisort Elektronik sp. z o.o.", "Dystrybucja komponentów elektronicznych",
     1235, 40.7, "dane", "Raport roczny TME za 2024 (tek.info.pl)"),
    (16, 747, "Miejskie Przedsiębiorstwo Komunikacyjne Łódź sp. z o.o.", "Transport publiczny",
     950, None, "szac.", "Szacunek na podstawie pozycji w Liście 2000 (BIP MPK)"),
    (17, 838, "Bonprix sp. z o.o.", "E-commerce (odzież)",
     607, None, "dane", "Sprawozdanie 2024, emis.com (-12,9% r/r)"),
    (18, 879, "SBS sp. z o.o.", "Hurt - hydraulika i ogrzewanie",
     909, 1.2, "dane", "Sprawozdanie KRS 2024 (monitorkrs.pl)"),
    (19, 994, "Sklepy Komfort SA", "Handel detaliczny (podłogi, dywany)",
     750, None, "szac.", "Szacunek - spółka raportuje rok obr. V-IV"),
    (20, 1033, "RR Donnelley GTS Poland sp. z o.o.", "Druk i usługi logistyczne IT",
     700, None, "szac.", "Szacunek na podstawie pozycji w Liście 2000 (+0,15% r/r)"),
]


def build_workbook() -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = "Top 20 firm w Łodzi"

    title = "20 największych firm w Łodzi - dane finansowe za 2024 r."
    subtitle = ("Ranking na podstawie Listy 2000 Rzeczpospolitej (edycja 2024, publikacja XII 2025). "
                "Kwoty w mln PLN.")

    ws.merge_cells("A1:H1")
    ws["A1"] = title
    ws["A1"].font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor="1F4E78")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30

    ws.merge_cells("A2:H2")
    ws["A2"] = subtitle
    ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="404040")
    ws["A2"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 20

    headers = [
        "Lp.",
        "Pozycja na Liście 2000",
        "Nazwa firmy",
        "Branża",
        "Przychody 2024 (mln PLN)",
        "Zysk netto 2024 (mln PLN)",
        "Dokładność",
        "Źródło danych",
    ]
    header_row = 4
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=header_row, column=col_idx, value=header)
        cell.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="2E75B6")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[header_row].height = 35

    thin = Side(border_style="thin", color="B4B4B4")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for i, row in enumerate(DATA):
        excel_row = header_row + 1 + i
        lp, lista2000_pos, name, industry, revenue, net_profit, accuracy, source = row

        values = [lp, lista2000_pos, name, industry, revenue, net_profit, accuracy, source]
        for col_idx, value in enumerate(values, start=1):
            cell = ws.cell(row=excel_row, column=col_idx, value=value)
            cell.border = border
            cell.alignment = Alignment(
                horizontal="center" if col_idx in (1, 2, 5, 6, 7) else "left",
                vertical="center",
                wrap_text=True,
            )
            if col_idx in (5, 6):
                cell.number_format = "#,##0.0"

        if i % 2 == 1:
            for col_idx in range(1, len(values) + 1):
                ws.cell(row=excel_row, column=col_idx).fill = PatternFill(
                    "solid", fgColor="F2F2F2"
                )
        ws.row_dimensions[excel_row].height = 32

    sum_row = header_row + 1 + len(DATA)
    ws.cell(row=sum_row, column=4, value="Suma przychodów (mln PLN):").font = Font(bold=True)
    ws.cell(row=sum_row, column=4).alignment = Alignment(horizontal="right")
    ws.cell(row=sum_row, column=5,
            value=f"=SUM(E{header_row + 1}:E{header_row + len(DATA)})").font = Font(bold=True)
    ws.cell(row=sum_row, column=5).number_format = "#,##0.0"
    ws.cell(row=sum_row, column=5).fill = PatternFill("solid", fgColor="FFE699")

    legend_row = sum_row + 2
    ws.cell(row=legend_row, column=1, value="Legenda:").font = Font(bold=True)
    ws.cell(row=legend_row + 1, column=1, value='"dane"').font = Font(italic=True)
    ws.cell(row=legend_row + 1, column=2,
            value="– kwota pochodzi z oficjalnego sprawozdania finansowego / raportu rocznego spółki")
    ws.cell(row=legend_row + 2, column=1, value='"szac."').font = Font(italic=True)
    ws.cell(row=legend_row + 2, column=2,
            value="– szacunek na podstawie pozycji w rankingu Lista 2000 oraz dynamiki r/r")

    ws.cell(row=legend_row + 4, column=1, value="Uwagi:").font = Font(bold=True)
    notes = [
        "1. Lista 2000 Rzeczpospolitej obejmuje największe firmy w Polsce uszeregowane wg przychodów ze sprzedaży.",
        "2. Uwzględniono spółki mające siedzibę w Łodzi (zgodnie z artykułami lodz.eska.pl i lodz.pl).",
        "3. Niektóre spółki (Barry Callebaut, Sklepy Komfort) mają inny rok obrotowy niż kalendarzowy.",
        "4. Rossmann: 17,9 mld zł obrotów brutto, 15,02 mld zł przychodów netto - w tabeli ujęto przychody netto.",
        "5. Zysk netto podano tam, gdzie dane są publicznie dostępne.",
    ]
    for i, note in enumerate(notes):
        ws.cell(row=legend_row + 4 + i, column=2, value=note)

    widths = {
        "A": 6,
        "B": 12,
        "C": 42,
        "D": 32,
        "E": 16,
        "F": 16,
        "G": 12,
        "H": 48,
    }
    for col, width in widths.items():
        ws.column_dimensions[col].width = width

    ws.freeze_panes = "A5"

    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = 0.4
    ws.page_margins.right = 0.4
    ws.page_margins.top = 0.5
    ws.page_margins.bottom = 0.5
    ws.print_options.horizontalCentered = True

    return wb


if __name__ == "__main__":
    wb = build_workbook()
    output_path = "Najwieksze_firmy_w_Lodzi_2024.xlsx"
    wb.save(output_path)
    print(f"Zapisano plik: {output_path}")
