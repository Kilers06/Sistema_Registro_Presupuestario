import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation
from pathlib import Path

# La base de datos se crea junto a este archivo en la primera ejecución
BASE_DATOS = Path(__file__).resolve().parent / "presupuesto.db"
MAX_CANTIDAD = 1_000_000_000
MAX_PRECIO = Decimal("999999999.99")


def conectar():
    """Abre una conexión y permite acceder a las columnas por nombre."""
    conexion = sqlite3.connect(BASE_DATOS)
    conexion.row_factory = sqlite3.Row
    return conexion


def inicializar_bd():
    """Crea la tabla si todavía no existe."""
    with closing(conectar()) as conexion, conexion:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS articulos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
                categoria TEXT NOT NULL CHECK (length(trim(categoria)) > 0),
                cantidad INTEGER NOT NULL CHECK (cantidad > 0),
                precio_centavos INTEGER NOT NULL CHECK (precio_centavos >= 0),
                descripcion TEXT NOT NULL CHECK (length(trim(descripcion)) > 0)
            )
        """)


#validación de entradas
def pedir_texto(etiqueta, actual=None):
    while True:
        aviso = f" [{actual}]" if actual is not None else ""
        valor = input(f"{etiqueta}{aviso}: ").strip()
        if not valor and actual is not None:
            return actual
        if valor:
            return valor
        print("Este campo no puede estar vacío.")


def pedir_cantidad(actual=None):
    while True:
        aviso = f" [{actual}]" if actual is not None else ""
        entrada = input(f"Cantidad{aviso}: ").strip()
        if not entrada and actual is not None:
            return actual
        try:
            cantidad = int(entrada)
            if 1 <= cantidad <= MAX_CANTIDAD:
                return cantidad
        except ValueError:
            pass
        print(f"Ingresa un número entero entre 1 y {MAX_CANTIDAD}.")


def pedir_precio(actual=None):
    """Convierte el precio en centavos enteros para evitar errores de float."""
    while True:
        aviso = f" [{formato_dinero(actual)}]" if actual is not None else ""
        entrada = input(f"Precio unitario{aviso}: ").strip()
        if not entrada and actual is not None:
            return actual
        try:
            precio = Decimal(entrada.replace(",", "."))
            if precio.is_finite() and 0 <= precio <= MAX_PRECIO:
                centavos = precio * 100
                if centavos == centavos.to_integral_value():
                    return int(centavos)
        except (InvalidOperation, ValueError, OverflowError):
            pass
        print("Ingresa un precio válido, no negativo y con máximo dos decimales.")


def pedir_id():
    while True:
        try:
            identificador = int(input("ID del artículo: ").strip())
            if 1 <= identificador <= 2**63 - 1:
                return identificador
        except ValueError:
            pass
        print("Ingresa un ID entero positivo válido.")


# acceso a los datos
def obtener_articulos():
    with closing(conectar()) as conexion:
        return conexion.execute("SELECT * FROM articulos ORDER BY id").fetchall()


def obtener_por_id(identificador):
    with closing(conectar()) as conexion:
        return conexion.execute(
            "SELECT * FROM articulos WHERE id = ?", (identificador,)
        ).fetchone()


def buscar_por(campo, termino):
    """Busca coincidencias parciales sin distinguir mayúsculas y minúsculas."""
    if campo not in ("nombre", "categoria"):
        raise ValueError("Campo de búsqueda no permitido.")
    termino = termino.casefold()
    return [a for a in obtener_articulos() if termino in a[campo].casefold()]


# presentación
def formato_dinero(centavos):
    signo = "-" if centavos < 0 else ""
    entero, decimal = divmod(abs(centavos), 100)
    return f"{signo}{entero}.{decimal:02d}"


def mostrar_tabla(articulos):
    if not articulos:
        print("No se encontraron artículos.")
        return

    encabezados = ("ID", "Nombre", "Categoría", "Cantidad", "P. unitario", "Subtotal", "Descripción")
    filas = []
    total = 0
    for a in articulos:
        subtotal = a["cantidad"] * a["precio_centavos"]
        total += subtotal
        filas.append((str(a["id"]), a["nombre"], a["categoria"],
                      str(a["cantidad"]), formato_dinero(a["precio_centavos"]),
                      formato_dinero(subtotal), a["descripcion"]))

    # Calcula el ancho de cada columna según el contenido.
    anchos = [max(len(fila[i]) for fila in [encabezados] + filas)
              for i in range(len(encabezados))]

    def formatear(fila):
        return " | ".join(
            valor.rjust(anchos[i]) if i in (0, 3, 4, 5) else valor.ljust(anchos[i])
            for i, valor in enumerate(fila)
        )

    print(formatear(encabezados))
    print("-+-".join("-" * ancho for ancho in anchos))
    for fila in filas:
        print(formatear(fila))
    print(f"\nArtículos mostrados: {len(articulos)}")
    print(f"Total de artículos mostrados: {formato_dinero(total)}")


# Operaciones CRUD
def registrar_articulo():
    print("\n--- Registrar artículo ---")
    datos = (pedir_texto("Nombre"), pedir_texto("Categoría"),
             pedir_cantidad(), pedir_precio(), pedir_texto("Descripción"))
    with closing(conectar()) as conexion, conexion:
        cursor = conexion.execute("""
            INSERT INTO articulos (nombre, categoria, cantidad, precio_centavos, descripcion)
            VALUES (?, ?, ?, ?, ?)
        """, datos)
        identificador = cursor.lastrowid
    print(f"Artículo registrado correctamente. ID: {identificador}")


def listar_articulos():
    print("\n--- Artículos registrados ---")
    mostrar_tabla(obtener_articulos())


def buscar_articulos():
    print("\n--- Buscar artículos ---")
    print("1. Por nombre\n2. Por categoría")
    opcion = input("Selecciona una opción: ").strip()
    campos = {"1": "nombre", "2": "categoria"}
    if opcion not in campos:
        print("Opción inválida.")
        return
    campo = campos[opcion]
    termino = pedir_texto(f"Ingresa {campo}")
    mostrar_tabla(buscar_por(campo, termino))


def editar_articulo():
    print("\n--- Editar artículo ---")
    articulos = obtener_articulos()
    mostrar_tabla(articulos)
    if not articulos:
        return
    identificador = pedir_id()
    articulo = obtener_por_id(identificador)
    if articulo is None:
        print("No existe un artículo con ese ID.")
        return
    print("Presiona Enter para conservar el valor actual de un campo.")
    datos = (pedir_texto("Nombre", articulo["nombre"]),
             pedir_texto("Categoría", articulo["categoria"]),
             pedir_cantidad(articulo["cantidad"]),
             pedir_precio(articulo["precio_centavos"]),
             pedir_texto("Descripción", articulo["descripcion"]), identificador)
    with closing(conectar()) as conexion, conexion:
        cursor = conexion.execute("""
            UPDATE articulos SET nombre = ?, categoria = ?, cantidad = ?,
                precio_centavos = ?, descripcion = ? WHERE id = ?
        """, datos)
        actualizado = cursor.rowcount > 0
    print("Artículo actualizado correctamente." if actualizado else "El artículo ya no existe.")


def eliminar_articulo():
    print("\n--- Eliminar artículo ---")
    articulos = obtener_articulos()
    mostrar_tabla(articulos)
    if not articulos:
        return
    print("\n1. Eliminar por ID\n2. Eliminar por nombre")
    opcion = input("Selecciona una opción: ").strip()
    if opcion == "1":
        articulo = obtener_por_id(pedir_id())
    elif opcion == "2":
        nombre = pedir_texto("Nombre del artículo")
        coincidencias = buscar_por("nombre", nombre)
        if not coincidencias:
            print("No se encontraron artículos con ese nombre.")
            return
        if len(coincidencias) == 1:
            articulo = coincidencias[0]
        else:
            mostrar_tabla(coincidencias)
            print("Hay varias coincidencias. Selecciona el ID exacto.")
            identificador = pedir_id()
            articulo = next((a for a in coincidencias if a["id"] == identificador), None)
    else:
        print("Opción inválida.")
        return

    if articulo is None:
        print("No se encontró el artículo seleccionado.")
        return
    confirmacion = input(f"¿Eliminar '{articulo['nombre']}' (ID {articulo['id']})? (s/n): ")
    if confirmacion.strip().casefold() not in ("s", "si", "sí"):
        print("Eliminación cancelada.")
        return
    with closing(conectar()) as conexion, conexion:
        cursor = conexion.execute("DELETE FROM articulos WHERE id = ?", (articulo["id"],))
        eliminado = cursor.rowcount > 0
    print("Artículo eliminado correctamente." if eliminado else "El artículo ya no existe.")


def main():
    try:
        inicializar_bd()
    except sqlite3.Error as error:
        print(f"No se pudo iniciar la base de datos: {error}")
        return

    operaciones = {"1": registrar_articulo, "2": buscar_articulos,
                   "3": editar_articulo, "4": eliminar_articulo,
                   "5": listar_articulos}
    while True:
        print("\n====================================")
        print("   SISTEMA DE REGISTRO DE PRESUPUESTO")
        print("====================================")
        print("1. Registrar artículo")
        print("2. Buscar artículos")
        print("3. Editar artículo")
        print("4. Eliminar artículo")
        print("5. Listar todos los artículos")
        print("6. Salir")
        try:
            opcion = input("Selecciona una opción: ").strip()
            if opcion == "6":
                print("Programa finalizado. Los datos se han guardado.")
                break
            if opcion in operaciones:
                operaciones[opcion]()
            else:
                print("Opción inválida. Selecciona un número del 1 al 6.")
        except sqlite3.Error as error:
            print(f"No se pudo completar la operación: {error}")
        except (KeyboardInterrupt, EOFError):
            print("\nPrograma finalizado.")
            break


if __name__ == "__main__":
    main()
