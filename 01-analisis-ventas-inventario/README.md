# Ventas, inventario y clientes

Aplicación web (Flask + SQLAlchemy) para gestionar productos con stock,
ciudades, clientes y ventas reales, y analizar el negocio a partir de esas
ventas: ingresos, recompra, cumplimiento de entregas. Todo desde el
navegador, con formularios — no hay que editar ningún archivo.

El panel arranca **vacío**. Los datos que ves son los que tú agregues.

## Flujo de uso
1. Agrega una **ciudad** (con su zona/sector).
2. Agrega un **cliente**, eligiendo su ciudad de una lista (no se escribe a mano) y su dirección.
3. Agrega un **producto**, con precio, demanda (Baja/Media/Alta) y stock inicial.
4. Ve a **Ventas**, elige cliente + producto + cantidad, y regístrala. El stock del producto baja solo.
5. Dale clic a **Actualizar dashboard** para ver ingresos, recompra y cumplimiento de entregas con tus ventas reales.

Si te equivocas al registrar una venta, la puedes eliminar desde la misma
página de Ventas — el stock se devuelve automáticamente.

## Inventario
- Cada producto tiene un **stock** que baja al vender y sube al eliminar una venta.
- Para corregir el inventario (mercancía dañada, un conteo físico, una compra a proveedor) hay un ajuste manual de **entrada** o **salida** de stock junto a cada producto — no hace falta pasar por una venta falsa para mover el stock.
- No se puede vender más unidades de las que hay en stock, ni dejar el stock en negativo con un ajuste.

## Protección de datos
Un producto, ciudad o cliente **no se puede eliminar si ya tiene ventas
asociadas** — evita borrar por accidente el historial de ventas de un
producto descontinuado o un cliente antiguo.

## Por qué esta arquitectura (escalabilidad)

| Decisión | Qué resuelve |
|---|---|
| ORM (SQLAlchemy) en vez de SQL a mano | Cambiar de SQLite a Postgres/MySQL es una variable de entorno (`DATABASE_URL`), no una reescritura |
| Blueprints (`app/routes/`) | Cada entidad (productos, ciudades, clientes, ventas, configuración, dashboard) vive en su propio módulo |
| Paginación en las tablas | Las vistas no cargan todos los registros a la vez |
| Configuración por variables de entorno (`app/config.py`) | `SECRET_KEY` y la base de datos no están escritos en el código |

## Arquitectura

```
app/
  __init__.py        create_app(): arma la aplicación, registra los blueprints
  config.py           configuración por variables de entorno
  extensions.py        instancia de SQLAlchemy
  models.py             Producto (con stock), Ciudad, Cliente, Pedido, ConfigEntry
  config_service.py      lectura/escritura de la configuración del negocio
  seed.py                  valores de configuración por defecto (nada de datos falsos)
  analytics.py              calcula las métricas y gráficas a partir de las ventas reales
  monedas.py                 conversión entre monedas
  mdlite.py                   Markdown -> HTML para el dashboard
  static/ejemplo.png           gráfica ilustrativa (no son datos reales)
  routes/
    productos.py    ciudades.py    clientes.py    ventas.py    configuracion.py    dashboard.py
  templates/          HTML de cada página
run.py               punto de entrada
```

## Cómo correrlo
```bash
pip install -r ../requirements.txt
python run.py
```
Abre `http://127.0.0.1:5000`.

### Variables de entorno opcionales
```bash
export DATABASE_URL="postgresql://usuario:clave@host/db"   # por defecto usa SQLite local
export SECRET_KEY="algo-seguro-en-produccion"
export ITEMS_POR_PAGINA=20
```

## Qué responde el análisis
1. Ventas mensuales
2. Top productos por ingresos
3. Ventas por ciudad y por zona dentro de la ciudad
4. Cumplimiento de entregas por ciudad
5. Top clientes por valor comprado
6. Recompra: cuántos clientes vuelven, cada cuánto, y qué tan concentradas están las ventas
7. Ventas totales en varias monedas

## Limitaciones conocidas
Cosas que quedaron fuera a propósito, para no inflar el alcance:
- Una venta es un solo producto a la vez (no un carrito con varias líneas).
- No hay edición de productos/ciudades/clientes ya creados — solo agregar y eliminar.
- No hay alertas de stock bajo todavía.

## Nota sobre los datos
Ni productos, ni ciudades, ni clientes vienen precargados: son los que tú
registres. Las tasas de cambio son fijas y de ejemplo — en producción se
reemplazarían por una consulta a una API de cambio en tiempo real.
