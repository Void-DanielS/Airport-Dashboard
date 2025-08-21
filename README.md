# ✈️ Dashboard de Aeropuerto (Flask)

Proyecto de **dashboard web** en **Flask** para visualizar información de vuelos. Incluye frontend en `templates/` y `static/`, y una base de datos pública **modificada** (`VuelosDB.bak`) para pruebas y demos.

---

## 📂 Estructura del proyecto

.
├── app.py # Aplicación principal Flask
├── requirements.txt # Dependencias del proyecto
├── templates/ # Vistas HTML (Jinja2)
├── static/ # CSS, JS, imágenes
├── query_importante.sql # Consulta SQL de referencia
├── VuelosDB.bak # Base pública modificada (SQL Server)
└── .gitignore # Ignora venv, cachés, .env, etc.


---

## 🚀 Instalación

1) Clonar el repositorio:
```bash
git clone https://github.com/TUUSUARIO/aeropuerto-dashboard.git
cd aeropuerto-dashboard
Crear y activar entorno virtual:


python -m venv .venv
# Windows:
.\.venv\Scripts\activate
# Linux/Mac:
# source .venv/bin/activate
Instalar dependencias:


pip install -r requirements.txt
🔑 Variables de entorno
Crear un archivo .env en la raíz (no se versiona) con la cadena de conexión a SQL Server:

ini
Copiar
Editar
DB_CONN="Driver={ODBC Driver 18 for SQL Server};Server=localhost;Database=VuelosDB;UID=usuario;PWD=contraseña;"
Asegúrate de que tu app.py cargue .env (por ejemplo, con python-dotenv).

▶️ Ejecución en desarrollo

flask --app app run --debug
# luego abrir http://localhost:5000
(Alternativa: python app.py si tu app lo soporta.)

🗄️ Base de datos (SQL Server)
VuelosDB.bak proviene de una fuente pública y fue modificada para este proyecto.

Restauración (ejemplo en Windows)
Ajusta rutas según tu instancia/versión de SQL Server.

RESTORE FILELISTONLY 
FROM DISK = 'C:\ruta\VuelosDB.bak';

RESTORE DATABASE VuelosDB
FROM DISK = 'C:\ruta\VuelosDB.bak'
WITH MOVE 'VuelosDB'     TO 'C:\Program Files\Microsoft SQL Server\MSSQL16.MSSQLSERVER\MSSQL\DATA\VuelosDB.mdf',
     MOVE 'VuelosDB_log' TO 'C:\Program Files\Microsoft SQL Server\MSSQL16.MSSQLSERVER\MSSQL\DATA\VuelosDB_log.ldf',
     REPLACE, STATS = 5;
🧪 Comandos útiles
Actualizar dependencias:


pip freeze > requirements.txt
Recrear venv (si fuera necesario):


deactivate  # si está activo
rm -rf .venv  # Linux/Mac (en Windows: borrar carpeta .venv)
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
🔒 Notas de seguridad
No subas credenciales: .env está en .gitignore.

VuelosDB.bak está permitido explícitamente (el repo ignora otros .bak).

Si VuelosDB.bak supera 100 MB en el futuro, usa Git LFS.

📜 Créditos y Licencia
Fuente BD original: [agrega aquí la URL/nombre de la fuente pública]

Modificaciones: describe brevemente los cambios realizados

Licencia del proyecto: MIT (o la que elijas)

🤝 Contribuciones
¡PRs y sugerencias bienvenidas! Abre un issue para bugs/mejoras.