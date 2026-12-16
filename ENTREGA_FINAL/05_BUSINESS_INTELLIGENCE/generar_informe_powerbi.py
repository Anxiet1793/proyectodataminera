"""Rellena el proyecto PBIP adjunto y reubica sus fuentes CSV tras descomprimir."""

import argparse
import hashlib
import json
from pathlib import Path


FOLDER = Path(__file__).resolve().parent
PROJECT = FOLDER / "PowerBI"
REPORT = PROJECT / "Mineria.Report" / "definition"
MODEL = PROJECT / "Mineria.SemanticModel"
SCHEMAS = "https://developer.microsoft.com/json-schemas/fabric/item/"
NAVY = "#153047"
TEAL = "#137A71"
MUTED = "#4A6271"
PAPER = "#EEF4F6"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def file_partition(relative_path, fields):
    names = ", ".join(
        f'{{"{name.lower()}", {kind}}}'
        for name, kind in fields
    )
    renames = ", ".join(
        f'{{"{name.lower()}", "{name}"}}'
        for name, _ in fields
    )
    return [
        "let",
        f'    Raw = Csv.Document(File.Contents(DataDirectory & "/{relative_path}"), '
        '[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    Header = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),",
        f'    Typed = Table.TransformColumnTypes(Header, {{{names}}}, "en-US"),',
        f"    Renamed = Table.RenameColumns(Typed, {{{renames}}})",
        "in",
        "    Renamed",
    ]


def imported_table(name, fields, expression, *, fact=False):
    types = {
        "type date": "dateTime",
        "type text": "string",
        "type number": "double",
        "Int64.Type": "int64",
    }
    columns = []
    for column, kind in fields:
        column_data = {
            "name": column,
            "dataType": types[kind],
            "sourceColumn": column,
            "summarizeBy": "none",
        }
        if kind == "type date":
            column_data["formatString"] = "MMM yyyy"
        if fact:
            column_data["isHidden"] = True
        columns.append(column_data)
    return {
        "name": name,
        "columns": columns,
        "partitions": [{
            "name": name,
            "mode": "import",
            "source": {"type": "m", "expression": expression},
        }],
    }


def measure(name, dax, fmt=None):
    result = {"name": name, "expression": dax.strip().splitlines()}
    if fmt:
        result["formatString"] = fmt
    return result


def measures():
    return [
        measure("Mineral activo", """
IF(ISFILTERED('Serie'[Mineral]), SELECTEDVALUE('Serie'[Mineral]), "Cobre")
"""),
        measure("Ámbito activo", """
IF(ISFILTERED('Serie'[Geografia]), SELECTEDVALUE('Serie'[Geografia]), "Total")
"""),
        measure("Producción mensual", """
VAR mineral = [Mineral activo]
VAR geografia = [Ámbito activo]
RETURN
    IF(NOT ISBLANK(mineral) && NOT ISBLANK(geografia),
        CALCULATE(SUM('Produccion'[Produccion]),
            KEEPFILTERS('Serie'[Mineral] = mineral),
            KEEPFILTERS('Serie'[Geografia] = geografia)))
""", "#,0.00"),
        measure("Mes del indicador", """
MAXX(FILTER(VALUES('Periodo'[Periodo]), NOT ISBLANK([Producción mensual])),
    'Periodo'[Periodo])
""", "MMM yyyy"),
        measure("Producción último mes", """
VAR mes = [Mes del indicador]
RETURN IF(NOT ISBLANK(mes),
    CALCULATE([Producción mensual], REMOVEFILTERS('Periodo'),
        'Periodo'[Periodo] = mes))
""", "#,0.00"),
        measure("Variación interanual", """
VAR mes = [Mes del indicador]
VAR previo = EDATE(mes, -12)
VAR anual = CALCULATE([Producción mensual], REMOVEFILTERS('Periodo'),
    'Periodo'[Periodo] = previo)
RETURN IF(NOT ISBLANK(mes), DIVIDE([Producción último mes] - anual, anual))
""", "0.00%;-0.00%;0.00%"),
        measure("Unidad de medida", """
VAR mineral = [Mineral activo]
VAR geografia = [Ámbito activo]
RETURN CALCULATE(SELECTEDVALUE('Serie'[Unidad]),
    KEEPFILTERS('Serie'[Mineral] = mineral),
    KEEPFILTERS('Serie'[Geografia] = geografia))
"""),
        measure("Unidad y ámbito", """
VAR mineral = [Mineral activo]
VAR geografia = [Ámbito activo]
VAR unidad = [Unidad de medida]
RETURN IF(NOT ISBLANK(unidad),
    mineral & " · " & IF(geografia = "Total", "Nacional", geografia) & " · " & unidad)
"""),
        measure("Producción departamental", """
VAR mineral = [Mineral activo]
VAR mes = CALCULATE(MAX('Produccion'[Periodo]), REMOVEFILTERS('Serie'[Geografia]),
    'Serie'[Geografia] = "Total", 'Serie'[Mineral] = mineral)
RETURN IF(NOT ISBLANK(mineral) && NOT ISBLANK(mes),
    CALCULATE(SUM('Produccion'[Produccion]), REMOVEFILTERS('Periodo'),
        'Periodo'[Periodo] = mes, KEEPFILTERS('Serie'[Mineral] = mineral),
        KEEPFILTERS('Serie'[Geografia] <> "Total")))
""", "#,0.00"),
        measure("Real reciente", """
VAR ultimo = CALCULATE([Mes del indicador], REMOVEFILTERS('Periodo'))
RETURN IF(MAX('Periodo'[Periodo]) >= EDATE(ultimo, -17), [Producción mensual])
""", "#,0.00"),
        measure("Pronóstico", """
VAR mineral = [Mineral activo]
RETURN IF(NOT ISBLANK(mineral),
    CALCULATE(SUM('Pronostico'[Prediccion]),
        KEEPFILTERS('Serie'[Mineral] = mineral),
        KEEPFILTERS('Serie'[Geografia] = "Total")))
""", "#,0.00"),
        measure("Modelo de pronóstico", """
VAR mineral = [Mineral activo]
RETURN IF(NOT ISBLANK(mineral),
    CALCULATE(SELECTEDVALUE('Pronostico'[Modelo]), REMOVEFILTERS('Periodo'),
        KEEPFILTERS('Serie'[Mineral] = mineral),
        KEEPFILTERS('Serie'[Geografia] = "Total")))
"""),
        measure("Límite inferior", """
VAR mineral = [Mineral activo]
RETURN CALCULATE(SUM('Pronostico'[Limite_Inferior]),
    KEEPFILTERS('Serie'[Mineral] = mineral), KEEPFILTERS('Serie'[Geografia] = "Total"))
""", "#,0.00"),
        measure("Límite superior", """
VAR mineral = [Mineral activo]
RETURN CALCULATE(SUM('Pronostico'[Limite_Superior]),
    KEEPFILTERS('Serie'[Mineral] = mineral), KEEPFILTERS('Serie'[Geografia] = "Total"))
""", "#,0.00"),
        measure("Real holdout", """
VAR mineral = [Mineral activo]
VAR modelo = [Modelo de pronóstico]
VAR horizonte = CALCULATE(SELECTEDVALUE('Evaluacion'[Horizonte], 1),
    REMOVEFILTERS('Periodo'))
RETURN CALCULATE(AVERAGE('Evaluacion'[Real]),
    KEEPFILTERS('Serie'[Mineral] = mineral), 'Evaluacion'[Modelo] = modelo,
    KEEPFILTERS('Evaluacion'[Horizonte] = horizonte))
""", "#,0.00"),
        measure("Predicción holdout", """
VAR mineral = [Mineral activo]
VAR modelo = [Modelo de pronóstico]
VAR horizonte = CALCULATE(SELECTEDVALUE('Evaluacion'[Horizonte], 1),
    REMOVEFILTERS('Periodo'))
RETURN CALCULATE(AVERAGE('Evaluacion'[Prediccion]),
    KEEPFILTERS('Serie'[Mineral] = mineral), 'Evaluacion'[Modelo] = modelo,
    KEEPFILTERS('Evaluacion'[Horizonte] = horizonte))
""", "#,0.00"),
        measure("MAE holdout", """
VAR mineral = [Mineral activo]
VAR modelo = [Modelo de pronóstico]
VAR horizonte = CALCULATE(SELECTEDVALUE('Evaluacion'[Horizonte], 1),
    REMOVEFILTERS('Periodo'))
RETURN CALCULATE(AVERAGEX('Evaluacion', ABS('Evaluacion'[Residuo])),
    KEEPFILTERS('Serie'[Mineral] = mineral), 'Evaluacion'[Modelo] = modelo,
    KEEPFILTERS('Evaluacion'[Horizonte] = horizonte))
""", "#,0.00"),
    ]


def write_model(directory):
    data = [
        ("Periodo", "type date"), ("Serie", "type text"), ("Mineral", "type text"),
        ("Geografia", "type text"), ("Unidad", "type text"), ("Nivel", "type text"),
        ("Produccion", "type number"),
    ]
    predicted = [
        ("Periodo", "type date"), ("Serie", "type text"), ("Mineral", "type text"),
        ("Unidad", "type text"), ("Horizonte", "Int64.Type"), ("Modelo", "type text"),
        ("Prediccion", "type number"), ("Limite_Inferior", "type number"),
        ("Limite_Superior", "type number"),
    ]
    evaluation = [
        ("Origen", "type text"), ("Periodo", "type date"), ("Serie", "type text"),
        ("Mineral", "type text"), ("Unidad", "type text"), ("Horizonte", "Int64.Type"),
        ("Modelo", "type text"), ("Real", "type number"), ("Prediccion", "type number"),
        ("Residuo", "type number"),
    ]
    fact_files = [
        ("Produccion", "03_DATOS/produccion_mensual.csv", data),
        ("Pronostico", "07_MACHINE_LEARNING/Predicciones.csv", predicted),
        ("Evaluacion", "07_MACHINE_LEARNING/Predicciones_Holdout.csv", evaluation),
    ]
    tables = [
        imported_table(name, fields, file_partition(file, fields), fact=True)
        for name, file, fields in fact_files
    ]
    tables[0]["measures"] = measures()
    for table in tables[1:]:
        table["isHidden"] = True
    dimensions = [
        imported_table("Serie", data[1:6], [
            "let",
            '    Selected = Table.SelectColumns(Produccion, {"Serie", "Mineral", '
            '"Geografia", "Unidad", "Nivel"}),',
            '    Distinct = Table.Distinct(Selected, {"Serie"})',
            "in",
            "    Distinct",
        ]),
        imported_table("Periodo", [("Periodo", "type date"), ("Año", "Int64.Type")], [
            "let",
            "    Inicio = List.Min(Produccion[Periodo]),",
            "    Fin = Date.AddMonths(List.Max(Produccion[Periodo]), 3),",
            "    Meses = List.Generate(() => Inicio, each _ <= Fin, "
            "each Date.AddMonths(_, 1)),",
            '    Tabla = Table.FromList(Meses, Splitter.SplitByNothing(), {"Periodo"}),',
            '    Fecha = Table.TransformColumnTypes(Tabla, {{"Periodo", type date}}),',
            '    Anio = Table.AddColumn(Fecha, "Año", each Date.Year([Periodo]), Int64.Type)',
            "in",
            "    Anio",
        ]),
    ]
    model = {
        "name": "Mineria",
        "compatibilityLevel": 1600,
        "model": {
            "culture": "es-PE", "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "sourceQueryCulture": "en-US",
            "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
            "expressions": [{
                "name": "DataDirectory",
                "kind": "m",
                "expression": m_parameter(directory),
            }],
            "tables": tables + dimensions,
            "relationships": [
                {
                    "name": f"{fact}_{key}",
                    "fromTable": fact,
                    "fromColumn": key,
                    "toTable": key,
                    "toColumn": key,
                }
                for fact, _, _ in fact_files
                for key in ("Periodo", "Serie")
            ],
            "annotations": [{"name": "PBI_TimeIntelligenceEnabled", "value": "0"}],
        },
    }
    write_json(MODEL / "definition.pbism", {
        "$schema": SCHEMAS + "semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.0", "settings": {"qnaEnabled": False},
    })
    write_json(MODEL / "model.bim", model)


def m_parameter(directory):
    path = directory.resolve().as_posix().replace('"', '""')
    return f'"{path}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'


def projection(entity, prop, kind="Column"):
    return {
        "field": {kind: {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop,
    }


def literal(value):
    if isinstance(value, bool):
        token = str(value).lower()
    elif isinstance(value, (int, float)):
        token = f"{value}D"
    else:
        token = "'" + value.replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": token}}}


def color(value):
    return {"solid": {"color": literal(value)}}


def object_rule(**properties):
    return [{"properties": properties}]


def formatting(title=None, *, border=True):
    rules = {
        "background": object_rule(show=literal(True), color=color("#FFFFFF"),
                                  transparency=literal(0)),
        "border": object_rule(show=literal(border), color=color("#D6E2E9")),
        "padding": object_rule(top=literal(8), bottom=literal(8),
                               left=literal(12), right=literal(12)),
    }
    if title:
        rules["title"] = object_rule(show=literal(True), text=literal(title),
                                     fontSize=literal(13), fontColor=color(NAVY),
                                     bold=literal(True), fontFamily=literal("Segoe UI"))
    return rules


class Page:
    def __init__(self, page_id):
        self.path = REPORT / "pages" / page_id
        self.order = 0

    def put(self, key, kind, x, y, w, h, *, roles=None, objects=None,
            container=None, descending=None):
        self.order += 1
        visual_id = hashlib.sha1(f"{self.path.name}/{key}".encode()).hexdigest()[:20]
        visual = {"visualType": kind, "drillFilterOtherVisuals": True}
        if roles:
            query = {"queryState": {role: {"projections": items} for role, items in roles.items()}}
            if descending is not None:
                query["sortDefinition"] = {"sort": [{
                    "field": descending["field"], "direction": "Descending",
                }]}
            visual["query"] = query
        if objects:
            visual["objects"] = objects
        if container:
            visual["visualContainerObjects"] = container
        write_json(self.path / "visuals" / visual_id / "visual.json", {
            "$schema": SCHEMAS + "report/definition/visualContainer/2.9.0/schema.json",
            "name": visual_id,
            "position": {"x": x, "y": y, "z": self.order * 100,
                         "width": w, "height": h, "tabOrder": self.order * 100},
            "visual": visual,
        })

    def text(self, key, value, x, y, w, h, *, size=14, text_color=MUTED, bold=False):
        style = {
            "fontFamily": "Segoe UI Semibold" if bold else "Segoe UI",
            "fontSize": f"{size}px", "color": text_color,
        }
        if bold:
            style["fontWeight"] = "bold"
        self.put(key, "textbox", x, y, w, h, objects={"general": object_rule(
            paragraphs=[{"textRuns": [{"value": value, "textStyle": style}],
                         "horizontalTextAlignment": "left"}],
        )}, container={
            "background": object_rule(show=literal(False)),
            "padding": object_rule(top=literal(0), bottom=literal(0),
                                   left=literal(4), right=literal(4)),
        })

    def slicer(self, key, col, x, y, w, *, text, entity="Serie", single=True):
        self.put(key, "slicer", x, y, w, 80, roles={"Values": [projection(entity, col)]},
                 objects={
                     "data": object_rule(mode=literal("Dropdown")),
                     "header": object_rule(show=literal(True), text=literal(text)),
                     "selection": object_rule(singleSelect=literal(single)),
                 }, container=formatting())

    def card(self, key, metric, x, y, w, *, value_size=28):
        self.put(key, "cardVisual", x, y, w, 104,
                 roles={"Data": [production_metric(metric)]},
                 objects={
                     "value": [{"selector": {"id": "default"}, "properties": {
                         "fontSize": literal(value_size), "fontColor": color(NAVY),
                     }}],
                     "label": [{"selector": {"id": "default"}, "properties": {
                         "fontSize": literal(11), "fontColor": color(MUTED),
                     }}],
                 }, container=formatting(border=False))

    def chart(self, key, title, x, y, w, h, *, metrics, geography=False, tooltips=()):
        category = (projection("Serie", "Geografia") if geography
                    else projection("Periodo", "Periodo"))
        values = [production_metric(metric) for metric in metrics]
        roles = {"Category": [category], "Y": values}
        if tooltips:
            roles["Tooltips"] = [production_metric(metric) for metric in tooltips]
        chart_objects = {
            "categoryAxis": object_rule(showAxisTitle=literal(False)),
            "valueAxis": object_rule(showAxisTitle=literal(False)),
        }
        if not geography:
            chart_objects["lineStyles"] = object_rule(lineChartType=literal("linear"))
        self.put(key, "clusteredBarChart" if geography else "lineChart", x, y, w, h,
                 roles=roles, container=formatting(title),
                 descending=values[0] if geography else None, objects=chart_objects)


def production_metric(name):
    return projection("Produccion", name, "Measure")


def write_report():
    pages = REPORT / "pages"
    index = read_json(pages / "pages.json")
    first = index["pageOrder"][0]
    second = hashlib.sha1("pronostico".encode()).hexdigest()[:20]
    index["pageOrder"] = [first, second]
    index["activePageName"] = first
    write_json(pages / "pages.json", index)
    template = read_json(pages / first / "page.json")
    for page_id, title in ((first, "Producción"), (second, "Pronóstico y validación")):
        content = template | {
            "name": page_id, "displayName": title, "height": 720, "width": 1280,
            "objects": {"background": object_rule(color=color(PAPER), transparency=literal(0))},
        }
        write_json(pages / page_id / "page.json", content)

    page = Page(first)
    page.text("title", "Producción minera mensual del Perú", 24, 12, 1232, 50,
              size=28, text_color=NAVY, bold=True)
    page.text("subtitle", "Seguimiento por mineral, geografía y año · MINEM / BCRPData",
              24, 61, 1232, 32, size=15)
    page.slicer("mineral", "Mineral", 24, 96, 336, text="Mineral")
    page.slicer("geography", "Geografia", 376, 96, 352, text="Geografía (Total = nacional)")
    page.slicer("year", "Año", 744, 96, 256, text="Año", entity="Periodo", single=False)
    page.text("profile", "Vista inicial\nCobre · Nacional", 1024, 101, 232, 62,
              size=14, text_color=TEAL, bold=True)
    page.card("last", "Producción último mes", 24, 184, 296)
    page.card("change", "Variación interanual", 336, 184, 280)
    page.card("period", "Mes del indicador", 632, 184, 256, value_size=23)
    page.card("unit", "Unidad y ámbito", 904, 184, 352, value_size=19)
    page.chart("history", "Serie mensual del ámbito seleccionado", 24, 306, 736, 350,
               metrics=["Producción mensual"])
    page.chart("regions", "Producción departamental en el último mes", 776, 306, 480, 350,
               metrics=["Producción departamental"], geography=True)
    page.text("note", "Los indicadores respetan la unidad original de cada mineral. "
              "Los datos ausentes aparecen como vacíos; la variación requiere un valor "
              "comparable hace 12 meses.", 24, 673, 1232, 32, size=13)

    page = Page(second)
    page.text("title", "Pronóstico y validación temporal", 24, 12, 1232, 50,
              size=28, text_color=NAVY, bold=True)
    page.text("subtitle", "Series nacionales · horizontes mensuales desde el corte de enero de 2026",
              24, 61, 1232, 32, size=15)
    page.slicer("mineral", "Mineral", 24, 96, 250, text="Mineral")
    page.slicer("horizon", "Horizonte", 290, 96, 190, text="Horizonte (meses)",
                entity="Evaluacion")
    page.card("model", "Modelo de pronóstico", 496, 96, 312, value_size=16)
    page.card("error", "MAE holdout", 824, 96, 224, value_size=22)
    page.card("unit", "Unidad de medida", 1064, 96, 192, value_size=19)
    page.chart("future", "Datos recientes y pronóstico", 24, 218, 664, 431,
               metrics=["Real reciente", "Pronóstico"],
               tooltips=["Límite inferior", "Límite superior"])
    page.chart("test", "Datos reales y estimados en el holdout", 704, 218, 552, 431,
               metrics=["Real holdout", "Predicción holdout"])
    page.text("note", "El MAE usa la unidad del mineral y el horizonte seleccionado "
              "(por defecto: 1 mes). El cursor sobre la estimación muestra su rango.",
              24, 675, 1232, 32, size=13)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fuentes", type=Path, default=FOLDER.parent,
                        help="Carpeta que contiene los directorios 03_DATOS y 07_MACHINE_LEARNING.")
    parser.add_argument("--solo-ruta", action="store_true",
                        help="Cambia la carpeta de datos conservando todas las demás definiciones.")
    args = parser.parse_args()
    if args.solo_ruta:
        path = MODEL / "model.bim"
        model = read_json(path)
        model["model"]["expressions"][0]["expression"] = m_parameter(args.fuentes)
        write_json(path, model)
    else:
        write_model(args.fuentes)
        write_report()


if __name__ == "__main__":
    main()
