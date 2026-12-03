# Sistema de registro de presupuesto

Aplicación de línea de comandos en Python 3 que permite gestionar artículos de un presupuesto mediante operaciones CRUD. Utiliza SQLite para almacenar la información de forma persistente.

## Requisitos

- Python 3.
- Una terminal (PowerShell, CMD o la terminal integrada de VS Code).
- No se requieren dependencias externas ni servidor de bases de datos.

## Ejecución

Abre una terminal dentro de la carpeta del proyecto y ejecuta:

```bash
python app.py
```

En Windows también puedes utilizar `py app.py` si el comando `python` no está disponible. La aplicación crea automáticamente `presupuesto.db` al iniciarse.

## Funcionalidades

1. Registrar: nombre, categoría, cantidad, precio unitario y descripción.
2. Buscar: coincidencias parciales por nombre o categoría, sin distinguir mayúsculas y minúsculas.
3. Editar: seleccionar por ID; pulsar Enter conserva el valor anterior.
4. Eliminar: seleccionar por ID o por nombre. Si hay varias coincidencias, se solicita el ID; siempre se pide confirmación.
5. Listar: tabla con datos, subtotales y total de los artículos mostrados.
6. Salir: conserva los datos almacenados.

## Ejemplo

Registra un artículo con nombre `Cuaderno`, categoría `Papelería`, cantidad `5`, precio unitario `2.50` y descripción `Cuaderno universitario`. El subtotal será `12.50`. Puedes cerrar y volver a abrir la aplicación para comprobar que los datos se conservan.

## Estructura

```text
registro_presupuesto/
├── app.py            # Menú, validaciones, operaciones y acceso a SQLite
├── README.md         # Documentación del proyecto
├── .gitignore        # Excluye archivos locales y temporales
└── presupuesto.db   # Se genera automáticamente al ejecutar
```

## Decisiones técnicas

- Se utiliza un ID entero único y autoincremental.
- Las cantidades son enteras positivas. El precio es no negativo, con hasta dos decimales; admite punto o coma decimal, sin separadores de miles.
- Los importes se almacenan en centavos enteros, evitando errores típicos del punto flotante. No se fija una moneda específica: todos los importes deben corresponder a la misma moneda.
- Todos los campos de texto son obligatorios. Se permiten nombres repetidos porque distintos artículos pueden compartir un nombre.
- Las consultas de escritura utilizan parámetros SQL y transacciones.
- La base de datos es local; no se necesita Docker, Flask ni servicios externos.

## GitHub

Sube `app.py`, `README.md` y `.gitignore`. No subas la base de datos local, que puede contener información privada. No se necesita `requirements.txt`, porque solo se utiliza la biblioteca estándar de Python.
