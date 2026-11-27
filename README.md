# Pruebas automatizadas con Selenium - Taller Torque

Tarea 4. Se automatizan el login y el CRUD de órdenes de servicio de una página web de taller mecánico (HTML, CSS y JavaScript). Las pruebas están hechas con Selenium WebDriver en Python, pytest y pytest-html.

## Requisitos

- Python 3.10 o superior
- Google Chrome instalado
- Internet la primera vez (Selenium descarga el driver de Chrome)

## Cómo ejecutarlo (Windows, PowerShell)

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pytest
```

Al terminar se generan:

- `reports/reporte.html`: reporte con el resultado de cada prueba y su captura
- `screenshots/`: una captura por cada escenario

Para ver la ejecución más despacio (por ejemplo, al grabar el video):

```powershell
$env:PAUSA = "1"
pytest
```

## La aplicación

Se abre sola desde `app/index.html`. Credenciales: usuario `admin`, contraseña `taller2026`.

| Campo | Regla |
|---|---|
| Cliente | obligatorio, máximo 60 caracteres |
| Placa | una letra y 6 números (A123456) |
| Teléfono | 10 dígitos |
| Descripción | obligatoria, máximo 200 caracteres |
| Costo estimado | entre RD$ 100 y RD$ 500,000 |
| Estado | Pendiente, En reparación o Entregado |

## Historias de usuario

Están en el tablero de Jira/Azure DevOps (enlace en la entrega).

| Historia | Pruebas |
|---|---|
| HU-1 Iniciar sesión | `tests/test_login.py` |
| HU-2 Registrar orden | `tests/test_crud.py` (`test_hu2_*`) |
| HU-3 Buscar y listar órdenes | `tests/test_crud.py` (`test_hu3_*`) |
| HU-4 Actualizar orden | `tests/test_crud.py` (`test_hu4_*`) |
| HU-5 Eliminar orden | `tests/test_crud.py` (`test_hu5_*`) |

Cada historia tiene camino feliz, prueba negativa y prueba de límites.

## Estructura

```
app/            página del taller
tests/          pruebas con Selenium (conftest.py, helpers.py, test_login.py, test_crud.py)
screenshots/    capturas automáticas
reports/        reporte HTML
```
