# -*- coding: utf-8 -*-

import os
import sys
import shutil
import subprocess
import requests
import unicodedata


GEOFABRIK_INDEX_URL = "https://download.geofabrik.de/index-v1-nogeom.json"

OGR2OGR = shutil.which("ogr2ogr") or r"C:\PROGRA~1\QGIS34~1.5\bin\ogr2ogr.exe"
OGRINFO = shutil.which("ogrinfo") or r"C:\PROGRA~1\QGIS34~1.5\bin\ogrinfo.exe"

os.environ["OGR_GEOMETRY_ACCEPT_UNCLOSED_RING"] = "YES"


CATEGORIAS_OSM = {
    1: {
        "nombre": "Carreteras y caminos",
        "source_layer": "lines",
        "filters": [{"fields": ["highway"], "sql": "highway IS NOT NULL"}],
        "nln": "carreteras_caminos",
        "nlt": "MULTILINESTRING",
        "makevalid": False
    },
    2: {
        "nombre": "Ferrocarriles",
        "source_layer": "lines",
        "filters": [{"fields": ["railway"], "sql": "railway IS NOT NULL"}],
        "nln": "ferrocarriles",
        "nlt": "MULTILINESTRING",
        "makevalid": False
    },
    3: {
        "nombre": "Ríos, arroyos, canales y drenajes",
        "source_layer": "lines",
        "filters": [
            {
                "fields": ["waterway"],
                "sql": (
                    "waterway IN ('river','stream','canal','drain','ditch',"
                    "'wadi','tidal_channel','brook')"
                )
            }
        ],
        "nln": "rios_arroyos_canales",
        "nlt": "MULTILINESTRING",
        "makevalid": False
    },
    4: {
        "nombre": "Lagos, embalses y masas de agua",
        "source_layer": "multipolygons",
        "filters": [
            {"fields": ["natural"], "sql": "natural = 'water'"},
            {"fields": ["landuse"], "sql": "landuse = 'reservoir'"}
        ],
        "nln": "lagos_embalses_agua",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    },
    5: {
        "nombre": "Edificios",
        "source_layer": "multipolygons",
        "filters": [{"fields": ["building"], "sql": "building IS NOT NULL"}],
        "nln": "edificios",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    },
    6: {
        "nombre": "Áreas urbanas",
        "source_layer": "multipolygons",
        "filters": [
            {
                "fields": ["landuse"],
                "sql": (
                    "landuse IN ('residential','commercial','industrial','retail',"
                    "'construction','brownfield','garages','railway')"
                )
            },
            {
                "fields": ["place"],
                "sql": (
                    "place IN ('city','town','village','suburb',"
                    "'neighbourhood','quarter')"
                )
            }
        ],
        "nln": "areas_urbanas",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    },
    7: {
        "nombre": "Uso del suelo",
        "source_layer": "multipolygons",
        "filters": [{"fields": ["landuse"], "sql": "landuse IS NOT NULL"}],
        "nln": "uso_suelo",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    },
    8: {
        "nombre": "Cobertura natural del suelo",
        "source_layer": "multipolygons",
        "filters": [{"fields": ["natural"], "sql": "natural IS NOT NULL"}],
        "nln": "cobertura_natural",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    },
    9: {
        "nombre": "Bosques",
        "source_layer": "multipolygons",
        "filters": [
            {"fields": ["natural"], "sql": "natural = 'wood'"},
            {"fields": ["landuse"], "sql": "landuse = 'forest'"}
        ],
        "nln": "bosques",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    },
    10: {
        "nombre": "Áreas agrícolas",
        "source_layer": "multipolygons",
        "filters": [
            {
                "fields": ["landuse"],
                "sql": (
                    "landuse IN ('farmland','farmyard','orchard','vineyard',"
                    "'plant_nursery','greenhouse_horticulture')"
                )
            }
        ],
        "nln": "areas_agricolas",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    },
    11: {
        "nombre": "Áreas protegidas",
        "source_layer": "multipolygons",
        "filters": [
            {"fields": ["boundary"], "sql": "boundary = 'protected_area'"},
            {"fields": ["leisure"], "sql": "leisure = 'nature_reserve'"}
        ],
        "nln": "areas_protegidas",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    },
    12: {
        "nombre": "Límites administrativos",
        "source_layer": "multipolygons",
        "filters": [{"fields": ["boundary"], "sql": "boundary = 'administrative'"}],
        "nln": "limites_administrativos",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    },
    13: {
        "nombre": "Puntos de interés",
        "source_layer": "points",
        "filters": [
            {"fields": ["amenity"], "sql": "amenity IS NOT NULL"},
            {"fields": ["tourism"], "sql": "tourism IS NOT NULL"},
            {"fields": ["shop"], "sql": "shop IS NOT NULL"},
            {"fields": ["leisure"], "sql": "leisure IS NOT NULL"},
            {"fields": ["office"], "sql": "office IS NOT NULL"}
        ],
        "nln": "puntos_interes",
        "nlt": "POINT",
        "makevalid": False
    },
    14: {
        "nombre": "Servicios públicos y equipamientos",
        "source_layer": "points",
        "filters": [{"fields": ["amenity"], "sql": "amenity IS NOT NULL"}],
        "nln": "servicios_equipamientos",
        "nlt": "POINT",
        "makevalid": False
    },
    15: {
        "nombre": "Comercios",
        "source_layer": "points",
        "filters": [{"fields": ["shop"], "sql": "shop IS NOT NULL"}],
        "nln": "comercios",
        "nlt": "POINT",
        "makevalid": False
    },
    16: {
        "nombre": "Turismo",
        "source_layer": "points",
        "filters": [{"fields": ["tourism"], "sql": "tourism IS NOT NULL"}],
        "nln": "turismo",
        "nlt": "POINT",
        "makevalid": False
    },
    17: {
        "nombre": "Transporte público",
        "source_layer": "points",
        "filters": [
            {"fields": ["public_transport"], "sql": "public_transport IS NOT NULL"},
            {
                "fields": ["railway"],
                "sql": "railway IN ('station','halt','tram_stop')"
            },
            {"fields": ["highway"], "sql": "highway = 'bus_stop'"},
            {"fields": ["amenity"], "sql": "amenity = 'bus_station'"}
        ],
        "nln": "transporte_publico",
        "nlt": "POINT",
        "makevalid": False
    },
    18: {
        "nombre": "Infraestructura eléctrica",
        "source_layer": "lines",
        "filters": [{"fields": ["power"], "sql": "power IS NOT NULL"}],
        "nln": "infraestructura_electrica",
        "nlt": "MULTILINESTRING",
        "makevalid": False
    },
    19: {
        "nombre": "Aeropuertos y aeródromos",
        "source_layer": "multipolygons",
        "filters": [{"fields": ["aeroway"], "sql": "aeroway IS NOT NULL"}],
        "nln": "aeropuertos_aerodromos",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    },
    20: {
        "nombre": "Instalaciones deportivas y ocio",
        "source_layer": "multipolygons",
        "filters": [
            {"fields": ["leisure"], "sql": "leisure IS NOT NULL"},
            {"fields": ["sport"], "sql": "sport IS NOT NULL"}
        ],
        "nln": "deporte_ocio",
        "nlt": "MULTIPOLYGON",
        "makevalid": True
    }
}


def normalizar(texto):
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.replace("_", "-").replace(" ", "-")
    return texto


def limpiar_path(path):
    return path.strip().strip('"').strip("'")


def run(cmd):
    print("\nEjecutando:")
    print(" ".join(map(str, cmd)))
    subprocess.run(cmd, check=True)


def cargar_indice_geofabrik():
    print("\nCargando índice de Geofabrik...")
    r = requests.get(GEOFABRIK_INDEX_URL, timeout=60)
    r.raise_for_status()
    return r.json()


def construir_catalogo_pbf(indice):
    catalogo = {}

    for feature in indice.get("features", []):
        props = feature.get("properties", {})
        urls = props.get("urls", {})
        pbf_url = urls.get("pbf")

        if not pbf_url:
            continue

        nombres = set()

        for campo in ["id", "name"]:
            valor = props.get(campo)
            if valor:
                nombres.add(normalizar(str(valor)))

        basename = os.path.basename(pbf_url)

        if basename.endswith("-latest.osm.pbf"):
            nombres.add(normalizar(basename.replace("-latest.osm.pbf", "")))

        for nombre in nombres:
            catalogo[nombre] = {
                "name": props.get("name", nombre),
                "id": props.get("id", nombre),
                "url": pbf_url
            }

    return catalogo


def obtener_campos_layer(pbf, layer_name):
    cmd = [
        OGRINFO,
        "-so",
        pbf,
        layer_name
    ]

    try:
        result = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore"
        )
    except subprocess.CalledProcessError:
        return set()

    campos = set()

    for line in result.stdout.splitlines():
        line = line.strip()

        if ":" not in line:
            continue

        campo = line.split(":", 1)[0].strip()

        if not campo:
            continue

        campos_ignorar = {
            "INFO",
            "Layer name",
            "Geometry",
            "Feature Count",
            "Extent",
            "Layer SRS WKT",
            "Data axis to CRS axis mapping",
            "FID Column"
        }

        if campo in campos_ignorar:
            continue

        if campo.startswith("OGRFeature"):
            continue

        campos.add(campo)

    return campos


def construir_where_seguro(categoria, campos_disponibles):
    filtros_validos = []

    for filtro in categoria.get("filters", []):
        campos_necesarios = filtro["fields"]

        if all(campo in campos_disponibles for campo in campos_necesarios):
            filtros_validos.append(filtro["sql"])

    if not filtros_validos:
        return None

    return " OR ".join(f"({f})" for f in filtros_validos)


def mostrar_categorias():
    print("\nCATEGORÍAS TEMÁTICAS OSM DISPONIBLES:\n")

    for num, cat in CATEGORIAS_OSM.items():
        print(f"{num:>2}. {cat['nombre']}")


def seleccionar_categorias():
    mostrar_categorias()

    entrada = input(
        "\nEscribe los números de las categorías separadas por coma.\n"
        "Ejemplo: 1,3,4,5\n"
        "> "
    ).strip()

    try:
        seleccion = [int(x.strip()) for x in entrada.split(",") if x.strip()]
    except ValueError:
        print("\nERROR: Debes escribir solo números separados por comas.")
        sys.exit(1)

    if not seleccion:
        print("\nERROR: No has seleccionado ninguna categoría.")
        sys.exit(1)

    invalidas = [x for x in seleccion if x not in CATEGORIAS_OSM]

    if invalidas:
        print("\nERROR: Estas categorías no existen:")
        for x in invalidas:
            print(f" - {x}")
        sys.exit(1)

    return seleccion


def seleccionar_paises(catalogo):
    entrada = input(
        "\nEscribe los países/regiones de Geofabrik separados por coma.\n"
        "Ejemplos: spain, kenya, tanzania, france, germany\n"
        "> "
    ).strip()

    nombres = [normalizar(x) for x in entrada.split(",") if x.strip()]

    if not nombres:
        print("\nERROR: No has indicado ningún país o región.")
        sys.exit(1)

    seleccionados = []
    no_encontrados = []

    for nombre in nombres:
        if nombre in catalogo:
            seleccionados.append(catalogo[nombre])
        else:
            no_encontrados.append(nombre)

    if no_encontrados:
        print("\nERROR: No se han encontrado estos países/regiones:")
        for n in no_encontrados:
            print(f" - {n}")

        print("\nPrueba con nombres en inglés, por ejemplo:")
        print(" - spain")
        print(" - kenya")
        print(" - tanzania")
        print(" - france")
        print(" - germany")
        sys.exit(1)

    return seleccionados


def descargar(url, destino):
    if os.path.exists(destino) and os.path.getsize(destino) > 10 * 1024 * 1024:
        print(f"✓ Ya existe: {os.path.basename(destino)}")
        return

    print(f"\nDescargando:\n{url}")

    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        descargado = 0

        with open(destino, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)
                    descargado += len(chunk)

                    if total:
                        pct = descargado / total * 100
                        mb = descargado / 1024 / 1024
                        print(f"\r  {pct:.1f}% — {mb:.1f} MB", end="", flush=True)

    print(f"\n✓ Descargado: {destino}")


def procesar_categoria(gpkg, pbf, aoi, categoria, gpkg_creado, capa_creada):
    campos_disponibles = obtener_campos_layer(pbf, categoria["source_layer"])
    where_seguro = construir_where_seguro(categoria, campos_disponibles)

    if not where_seguro:
        print(
            f"\nAVISO: Se salta '{categoria['nombre']}' porque ninguno de sus campos "
            f"existe en la capa '{categoria['source_layer']}'."
        )
        return False

    print(f"\nFiltro usado para {categoria['nombre']}:")
    print(where_seguro)

    cmd = [
        OGR2OGR,
        "-f", "GPKG",
        gpkg,
        pbf,
        categoria["source_layer"],
    ]

    if categoria.get("makevalid", False):
        cmd.append("-makevalid")

    cmd.extend([
        "-clipsrc", aoi,
        "-where", where_seguro,
        "-nln", categoria["nln"],
        "-nlt", categoria["nlt"],
        "-skipfailures",
        "-progress",
    ])

    if gpkg_creado:
        cmd.insert(3, "-update")

    if capa_creada:
        cmd.insert(4, "-append")

    try:
        run(cmd)
        return True
    except subprocess.CalledProcessError:
        print(
            f"\nAVISO: Falló '{categoria['nombre']}'. "
            f"Se continúa con la siguiente categoría o país."
        )
        return False


def main():
    print("\n=== DESCARGA OSM POR CATEGORÍAS TEMÁTICAS ===\n")

    aoi = limpiar_path(input("Arrastra o pega el AOI SHP/GPKG/GeoJSON:\n> "))

    if not os.path.exists(aoi):
        print("\nERROR: El AOI indicado no existe.")
        sys.exit(1)

    outdir = limpiar_path(input("\nArrastra o pega la carpeta de salida:\n> "))

    if not outdir:
        print("\nERROR: No has indicado carpeta de salida.")
        sys.exit(1)

    os.makedirs(outdir, exist_ok=True)

    indice = cargar_indice_geofabrik()
    catalogo = construir_catalogo_pbf(indice)

    paises = seleccionar_paises(catalogo)
    categorias = seleccionar_categorias()

    pbf_dir = os.path.join(outdir, "pbf_downloads")
    os.makedirs(pbf_dir, exist_ok=True)

    gpkg = os.path.join(outdir, "osm_categorias_tematicas.gpkg")

    if os.path.exists(gpkg):
        print(f"\nEliminando GeoPackage anterior:\n{gpkg}")
        os.remove(gpkg)

    pbf_paths = []

    for pais in paises:
        nombre_archivo = normalizar(pais["id"])
        pbf_path = os.path.join(pbf_dir, f"{nombre_archivo}.osm.pbf")

        print(f"\nPaís/región seleccionado: {pais['name']}")
        descargar(pais["url"], pbf_path)

        pbf_paths.append((pais["name"], pbf_path))

    gpkg_creado = False
    capas_creadas = set()
    capas_correctas = set()
    capas_saltadas = set()
    capas_con_error = set()

    for num in categorias:
        categoria = CATEGORIAS_OSM[num]

        print("\n======================================")
        print(f"Procesando categoría: {categoria['nombre']}")
        print("======================================")

        for nombre_pais, pbf in pbf_paths:
            print(f"\nProcesando {categoria['nombre']} en {nombre_pais}...")

            capa_creada = categoria["nln"] in capas_creadas

            ok = procesar_categoria(
                gpkg=gpkg,
                pbf=pbf,
                aoi=aoi,
                categoria=categoria,
                gpkg_creado=gpkg_creado,
                capa_creada=capa_creada
            )

            if ok:
                gpkg_creado = True
                capas_creadas.add(categoria["nln"])
                capas_correctas.add(categoria["nln"])
            else:
                if categoria["nln"] in capas_creadas:
                    capas_con_error.add(categoria["nln"])
                else:
                    capas_saltadas.add(categoria["nln"])

    if not os.path.exists(gpkg):
        print("\nERROR: No se creó ningún GeoPackage.")
        print("Puede que no hubiera datos dentro del AOI para las categorías elegidas.")
        sys.exit(1)

    print("\n======================================")
    print("FINALIZADO")
    print(f"GeoPackage creado:\n{gpkg}")

    print("\nCapas generadas correctamente:")
    if capas_correctas:
        for capa in sorted(capas_correctas):
            print(f" - {capa}")
    else:
        print(" - Ninguna")

    if capas_saltadas:
        print("\nCapas saltadas porque no existían sus campos en el PBF:")
        for capa in sorted(capas_saltadas):
            print(f" - {capa}")

    if capas_con_error:
        print("\nCapas con errores parciales:")
        for capa in sorted(capas_con_error):
            print(f" - {capa}")

    print("======================================\n")


if __name__ == "__main__":
    main()