# Descarga-datos-OSM
Este script permite descargar y extraer información temática de OpenStreetMap (OSM) a partir de archivos .osm.pbf publicados por Geofabrik. El usuario puede seleccionar mediante consola los países o regiones de interés, definir un AOI (Area of Interest) en formato SHP, GPKG o GeoJSON y elegir las categorías temáticas OSM que desea descargar, como carreteras, edificios, masas de agua, áreas urbanas o aeropuertos.

El programa descarga automáticamente los extractos .pbf, identifica los campos disponibles en cada capa OSM y ejecuta procesos de extracción y recorte espacial usando herramientas GDAL/OGR (ogr2ogr y ogrinfo). Todas las capas resultantes se almacenan en un único archivo GeoPackage (.gpkg).

La implementación se basa en documentación oficial de GDAL/OGR y en el índice JSON de Geofabrik para localizar automáticamente los extractos OSM disponibles.

Referencias principales:

Geofabrik Download Server: https://www.geofabrik.de/data/download.html
Geofabrik JSON Index: https://download.geofabrik.de/index-v1-nogeom.json
GDAL OSM Driver: https://gdal.org/en/stable/drivers/vector/osm.html
GDAL ogr2ogr: https://gdal.org/en/stable/programs/ogr2ogr.html
