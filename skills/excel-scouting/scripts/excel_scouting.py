#!/usr/bin/env python3
"""Genera el libro de Excel del departamento de scouting.

Hojas: Base de datos · Control de partidos · Once del mes · Registro de goles · Goles rival (matriz con fórmulas)
· Seguimiento. Listas desplegables (posición, perfil, conclusión, carril, tipo), autofiltros y formato condicional.

Uso:
  python excel_scouting.py --salida SCOUTING_2026-27.xlsx [--temporada 2026-27] [--categoria Senior]
         [--jugadores normalizado.csv] [--posiciones "POR,LD,LI,DFC,MCD,MC,MCO,ED,EI,DC"]
"""
import argparse
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

NAVY, GOLD, CREMA = "111B2E", "B8924A", "F2F1EE"
H = Font(bold=True, color="FFFFFF"); T = Font(bold=True, size=14, color=NAVY)
FILL = PatternFill("solid", fgColor=NAVY); FILL2 = PatternFill("solid", fgColor=CREMA)
THIN = Border(*(Side(style="thin", color="E4E1DA"),) * 4)


def cabecera(ws, titulo, cols, anchos, fila=3):
    ws["A1"] = titulo; ws["A1"].font = T
    for i, (c, w) in enumerate(zip(cols, anchos), 1):
        cell = ws.cell(row=fila, column=i, value=c); cell.font = H; cell.fill = FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(row=fila + 1, column=1)
    ws.auto_filter.ref = f"A{fila}:{get_column_letter(len(cols))}{fila + 500}"


def lista(ws, rango, opciones):
    dv = DataValidation(type="list", formula1='"' + ",".join(opciones) + '"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(rango)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--salida", required=True)
    ap.add_argument("--temporada", default=""); ap.add_argument("--categoria", default="")
    ap.add_argument("--jugadores"); ap.add_argument("--posiciones", default="POR,LD,LI,DFC,MCD,MC,MCO,ED,EI,DC")
    a = ap.parse_args(); pos = a.posiciones.split(",")
    wb = Workbook()
    # 1 Base de datos
    ws = wb.active; ws.title = "Base de datos"
    cols = ["Posición", "Perfil", "Año", "Nombre", "Equipo", "Liga/Grupo", "Pie", "Contrato hasta", "Comentarios",
            "Valoración (1-10)", "Potencial (1-5)", "Veredicto", "Conclusión", "Scout", "Última observación", "Nº visionados",
            "Comodín", "Clip (vídeo)"]
    cabecera(ws, f"BASE DE DATOS · Temporada {a.temporada} · {a.categoria}".strip(" ·"), cols,
             [10, 12, 7, 24, 20, 14, 7, 13, 50, 10, 10, 13, 18, 12, 14, 10, 14, 16])
    lista(ws, "A4:A504", pos); lista(ws, "G4:G504", ["Derecho", "Izquierdo", "Ambidiestro"])
    lista(ws, "L4:L504", ["A Fichar", "B Seguimiento", "C Observar"]); lista(ws, "M4:M504", ["SEGUIR OBSERVANDO", "OBSERVAR", "FICHAR", "DESCARTAR", "CEDER"])
    ws.conditional_formatting.add("J4:J504", CellIsRule(operator="greaterThanOrEqual", formula=["8"], fill=PatternFill("solid", fgColor="D9EAD3")))
    ws.conditional_formatting.add("J4:J504", CellIsRule(operator="lessThan", formula=["6"], fill=PatternFill("solid", fgColor="F4CCCC")))
    if a.jugadores:
        d = pd.read_csv(a.jugadores)
        for i, r in enumerate(d.itertuples(index=False), 4):
            g = r._asdict()
            ws.cell(row=i, column=1, value=str(g.get("posicion", "") or ""))
            ws.cell(row=i, column=3, value=str(g.get("nacimiento", "") or "")[:4] or None)
            ws.cell(row=i, column=4, value=g.get("jugador")); ws.cell(row=i, column=5, value=g.get("equipo"))
            ws.cell(row=i, column=6, value=g.get("competicion")); ws.cell(row=i, column=7, value=g.get("pie"))
            ws.cell(row=i, column=8, value=g.get("fin_contrato"))
    # 2 Control de partidos
    ws = wb.create_sheet("Control de partidos")
    cabecera(ws, "CONTROL DE PARTIDOS VISIONADOS", ["Scout", "Fecha", "Semana", "Categoría", "Liga/Grupo", "Local", "Visitante",
             "Tipo (directo/vídeo)", "Jugadores observados", "Informe hecho"], [12, 11, 8, 12, 14, 20, 20, 14, 40, 12])
    lista(ws, "H4:H504", ["Directo", "Vídeo"]); lista(ws, "J4:J504", ["Sí", "No"])
    for r in range(4, 505): ws.cell(row=r, column=3, value=f'=IF(B{r}="","",ISOWEEKNUM(B{r}))')
    # 2b Supervisión del control (partidos por scout, directo/vídeo, informes pendientes)
    ws = wb.create_sheet("Supervisión")
    cabecera(ws, "SUPERVISIÓN DE VISIONADOS (escribe los scouts en la columna A)", ["Scout", "Partidos", "Directo", "Vídeo",
             "Sin informe", "Mes actual"], [16, 10, 10, 10, 12, 12])
    cp = "'Control de partidos'"
    for r in range(4, 24):
        ws.cell(row=r, column=2, value=f'=IF(A{r}="","",COUNTIF({cp}!$A$4:$A$504,A{r}))')
        ws.cell(row=r, column=3, value=f'=IF(A{r}="","",COUNTIFS({cp}!$A$4:$A$504,A{r},{cp}!$H$4:$H$504,"Directo"))')
        ws.cell(row=r, column=4, value=f'=IF(A{r}="","",COUNTIFS({cp}!$A$4:$A$504,A{r},{cp}!$H$4:$H$504,"Vídeo"))')
        ws.cell(row=r, column=5, value=f'=IF(A{r}="","",COUNTIFS({cp}!$A$4:$A$504,A{r},{cp}!$J$4:$J$504,"No"))')
        ws.cell(row=r, column=6, value=f'=IF(A{r}="","",COUNTIFS({cp}!$A$4:$A$504,A{r},{cp}!$B$4:$B$504,">="&(EOMONTH(TODAY(),-1)+1),{cp}!$B$4:$B$504,"<="&EOMONTH(TODAY(),0)))')
    # 3 Once del mes (rejilla tipo campo 4-3-3)
    ws = wb.create_sheet("Once del mes"); ws["A1"] = "ONCE DEL MES · competición / mes"; ws["A1"].font = T
    campo = {"DC": (5, 4), "EI": (6, 2), "ED": (6, 6), "MC1": (10, 3), "MCO": (9, 4), "MC2": (10, 5), "LI": (14, 2),
             "DFC1": (15, 3), "DFC2": (15, 5), "LD": (14, 6), "POR": (18, 4)}
    verde = PatternFill("solid", fgColor="2E6B47")
    for r in range(3, 21):
        for c in range(1, 8):
            ws.cell(row=r, column=c).fill = verde
    for k, (r, c) in campo.items():
        cel = ws.cell(row=r, column=c, value=f"{k}: "); cel.fill = PatternFill("solid", fgColor="FFFFFF")
        cel.font = Font(bold=True, color=NAVY); cel.alignment = Alignment(horizontal="center", wrap_text=True)
    for c in range(1, 8): ws.column_dimensions[get_column_letter(c)].width = 18
    ws["I3"] = "Reserva por puesto"; ws["I3"].font = Font(bold=True)
    # 4 Registro de goles + 5 matriz
    ws = wb.create_sheet("Registro de goles")
    cabecera(ws, "REGISTRO DE GOLES (a favor / en contra)", ["Jornada", "Rival", "Minuto", "A favor / En contra", "Carril", "Tipo",
             "Subtipo", "Rematador", "Asistente", "Parte del cuerpo", "Comentario"], [9, 18, 8, 14, 11, 18, 18, 18, 18, 13, 40])
    lista(ws, "D4:D504", ["A favor", "En contra"]); lista(ws, "E4:E504", ["Izquierdo", "Central", "Derecho"])
    lista(ws, "F4:F504", ["Juego combinatorio", "Juego directo", "Contraataque", "Estrategia"])
    ws = wb.create_sheet("Goles rival"); ws["A1"] = "INFORME DE GOLES · carril × tipo"; ws["A1"].font = T
    tipos = ["Juego combinatorio", "Juego directo", "Contraataque", "Estrategia"]; carriles = ["Izquierdo", "Central", "Derecho"]
    for bloque, (fila0, sentido) in enumerate([(3, "A favor"), (11, "En contra")]):
        ws.cell(row=fila0, column=1, value=sentido.upper()).font = Font(bold=True, color=GOLD)
        for j, cr in enumerate(carriles, 2):
            c = ws.cell(row=fila0 + 1, column=j, value=cr); c.font = H; c.fill = FILL
        c = ws.cell(row=fila0 + 1, column=5, value="Total"); c.font = H; c.fill = FILL
        for i, t in enumerate(tipos):
            r = fila0 + 2 + i; ws.cell(row=r, column=1, value=t).fill = FILL2
            for j, cr in enumerate(carriles, 2):
                ws.cell(row=r, column=j, value=f"=COUNTIFS('Registro de goles'!$D:$D,\"{sentido}\",'Registro de goles'!$F:$F,$A{r},'Registro de goles'!$E:$E,{get_column_letter(j)}${fila0 + 1})")
            ws.cell(row=r, column=5, value=f"=SUM(B{r}:D{r})")
        rt = fila0 + 2 + len(tipos); ws.cell(row=rt, column=1, value="Total").font = Font(bold=True)
        for j in range(2, 6):
            L = get_column_letter(j); ws.cell(row=rt, column=j, value=f"=SUM({L}{fila0 + 2}:{L}{rt - 1})").font = Font(bold=True)
    ws["A20"] = "Conclusiones:"; ws["A20"].font = Font(bold=True)
    for c in "ABCDE": ws.column_dimensions[c].width = 20
    # 6 Seguimiento
    ws = wb.create_sheet("Seguimiento")
    cabecera(ws, "SEGUIMIENTO DE JUGADORES", ["Jugador", "Fecha", "Partido / fuente", "Minutos", "Valoración", "Tendencia",
             "Observación", "Alerta", "Próximo paso"], [22, 11, 28, 9, 10, 11, 50, 14, 24])
    lista(ws, "F4:F504", ["Sube", "Estable", "Baja"]); lista(ws, "H4:H504", ["Lesión", "Contrato", "Rendimiento", "Disciplina", "Mercado"])
    for s in wb.worksheets:
        s.sheet_view.showGridLines = s.title == "Once del mes"
    wb.save(a.salida); print(Path(a.salida).resolve())


if __name__ == "__main__":
    main()
