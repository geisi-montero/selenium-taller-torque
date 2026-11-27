import pytest
from selenium.webdriver.common.by import By

from helpers import (
    clic,
    entrar_al_taller,
    escribir,
    esperar_oculto,
    esperar_visible,
    filas,
    registrar_orden,
    seleccionar_estado,
    texto,
)


@pytest.fixture
def taller(driver):
    entrar_al_taller(driver)
    return driver


# ---------- HU-2: Registrar orden ----------

def test_hu2_crear_orden_camino_feliz(taller):
    registrar_orden(taller)
    esperar_visible(taller, "mensaje")
    assert "registrada correctamente" in texto(taller, "mensaje")
    assert len(filas(taller)) == 1
    assert "Juan Perez" in texto(taller, "fila-1")
    assert "A123456" in texto(taller, "fila-1")
    assert "RD$ 2,500" in texto(taller, "fila-1")


def test_hu2_crear_orden_campos_vacios(taller):
    clic(taller, "guardar-btn")
    assert texto(taller, "error-cliente") == "El cliente es obligatorio."
    assert texto(taller, "error-placa") == "La placa es obligatoria."
    assert texto(taller, "error-telefono") == "El teléfono es obligatorio."
    assert texto(taller, "error-descripcion") == "La descripción del problema es obligatoria."
    assert texto(taller, "error-costo") == "El costo estimado es obligatorio."
    assert len(filas(taller)) == 0


@pytest.mark.parametrize("placa", ["123456", "AB12345", "A12345", "A1234567"])
def test_hu2_crear_orden_placa_invalida(taller, placa):
    registrar_orden(taller, placa=placa)
    assert "una letra y 6 números" in texto(taller, "error-placa")
    assert len(filas(taller)) == 0


@pytest.mark.parametrize("telefono, valido", [("809555123", False), ("8095551234", True), ("80955512345", False)])
def test_hu2_limite_telefono(taller, telefono, valido):
    registrar_orden(taller, telefono=telefono)
    assert (len(filas(taller)) == 1) == valido
    if not valido:
        assert texto(taller, "error-telefono") == "El teléfono debe tener exactamente 10 dígitos."


@pytest.mark.parametrize("largo, valido", [(60, True), (61, False)])
def test_hu2_limite_cliente(taller, largo, valido):
    registrar_orden(taller, cliente="a" * largo)
    assert (len(filas(taller)) == 1) == valido
    if not valido:
        assert "más de 60 caracteres" in texto(taller, "error-cliente")


@pytest.mark.parametrize("largo, valido", [(200, True), (201, False)])
def test_hu2_limite_descripcion(taller, largo, valido):
    registrar_orden(taller, descripcion="b" * largo)
    assert (len(filas(taller)) == 1) == valido
    if not valido:
        assert "más de 200 caracteres" in texto(taller, "error-descripcion")


@pytest.mark.parametrize(
    "costo, valido",
    [("99", False), ("100", True), ("500000", True), ("500001", False)],
)
def test_hu2_limite_costo(taller, costo, valido):
    registrar_orden(taller, costo=costo)
    assert (len(filas(taller)) == 1) == valido
    if not valido:
        assert texto(taller, "error-costo") == "El costo debe estar entre RD$ 100 y RD$ 500,000."


# ---------- HU-3: Buscar y listar ----------

def test_hu3_buscar_por_placa(taller):
    registrar_orden(taller, cliente="Ana Lopez", placa="B111111")
    registrar_orden(taller, cliente="Luis Gomez", placa="C222222")
    assert len(filas(taller)) == 2

    escribir(taller, "buscador", "c222222")
    assert len(filas(taller)) == 1
    assert "Luis Gomez" in texto(taller, "ordenes-body")
    assert texto(taller, "contador") == "1 de 2 órdenes"


def test_hu3_buscar_sin_resultados(taller):
    registrar_orden(taller)
    escribir(taller, "buscador", "zzzz")
    esperar_visible(taller, "sin-resultados")
    assert texto(taller, "sin-resultados-texto") == "Ninguna orden coincide con la búsqueda."
    assert len(filas(taller)) == 0


def test_hu3_lista_inicial_vacia(taller):
    esperar_visible(taller, "sin-resultados")
    assert texto(taller, "sin-resultados-texto").startswith("Todavía no hay órdenes")
    assert texto(taller, "contador") == "0 de 0 órdenes"

def test_hu3_limite_busqueda_texto_largo(taller):
    registrar_orden(taller)
    escribir(taller, "buscador", "x" * 250)
    esperar_visible(taller, "sin-resultados")
    assert texto(taller, "sin-resultados-texto") == "Ninguna orden coincide con la búsqueda."
    assert len(filas(taller)) == 0
    assert texto(taller, "contador") == "0 de 1 órdenes"


# ---------- HU-4: Actualizar orden ----------

def test_hu4_actualizar_estado_camino_feliz(taller):
    registrar_orden(taller)
    clic(taller, "editar-1")
    assert texto(taller, "form-titulo") == "Editar orden #1"
    seleccionar_estado(taller, "Entregado")
    clic(taller, "guardar-btn")
    esperar_visible(taller, "mensaje")
    assert "actualizada correctamente" in texto(taller, "mensaje")
    assert "Entregado" in texto(taller, "fila-1")


def test_hu4_actualizar_con_telefono_invalido(taller):
    registrar_orden(taller)
    clic(taller, "editar-1")
    escribir(taller, "telefono", "123")
    clic(taller, "guardar-btn")
    assert texto(taller, "error-telefono") == "El teléfono debe tener exactamente 10 dígitos."
    assert "8095551234" in texto(taller, "fila-1")


@pytest.mark.parametrize("costo, valido", [("500000", True), ("500001", False)])
def test_hu4_actualizar_limite_costo(taller, costo, valido):
    registrar_orden(taller)
    clic(taller, "editar-1")
    escribir(taller, "costo", costo)
    clic(taller, "guardar-btn")
    if valido:
        assert "RD$ 500,000" in texto(taller, "fila-1")
    else:
        assert "entre RD$ 100 y RD$ 500,000" in texto(taller, "error-costo")
        assert "RD$ 2,500" in texto(taller, "fila-1")


# ---------- HU-5: Eliminar orden ----------

def test_hu5_eliminar_orden_camino_feliz(taller):
    registrar_orden(taller)
    clic(taller, "eliminar-1")
    esperar_visible(taller, "modal-eliminar")
    clic(taller, "confirmar-eliminar-btn")
    esperar_oculto(taller, "modal-eliminar")
    assert len(filas(taller)) == 0
    assert "eliminada correctamente" in texto(taller, "mensaje")


def test_hu5_cancelar_eliminacion(taller):
    registrar_orden(taller)
    clic(taller, "eliminar-1")
    esperar_visible(taller, "modal-eliminar")
    clic(taller, "cancelar-eliminar-btn")
    esperar_oculto(taller, "modal-eliminar")
    assert len(filas(taller)) == 1


def test_hu5_eliminar_una_de_varias(taller):
    registrar_orden(taller, cliente="Ana Lopez", placa="B111111")
    registrar_orden(taller, cliente="Luis Gomez", placa="C222222")
    registrar_orden(taller, cliente="Rosa Diaz", placa="D333333")
    clic(taller, "eliminar-2")
    esperar_visible(taller, "modal-eliminar")
    clic(taller, "confirmar-eliminar-btn")
    esperar_oculto(taller, "modal-eliminar")
    assert len(filas(taller)) == 2
    assert taller.find_elements(By.ID, "fila-2") == []
    assert texto(taller, "contador") == "2 de 2 órdenes"

def test_hu5_limite_eliminar_todas(taller):
    registrar_orden(taller, cliente="Ana Lopez", placa="B111111")
    registrar_orden(taller, cliente="Luis Gomez", placa="C222222")
    registrar_orden(taller, cliente="Rosa Diaz", placa="D333333")
    for numero in (1, 2, 3):
        clic(taller, f"eliminar-{numero}")
        esperar_visible(taller, "modal-eliminar")
        clic(taller, "confirmar-eliminar-btn")
        esperar_oculto(taller, "modal-eliminar")
    assert len(filas(taller)) == 0
    esperar_visible(taller, "sin-resultados")
    assert texto(taller, "sin-resultados-texto").startswith("Todavía no hay órdenes")
    assert texto(taller, "contador") == "0 de 0 órdenes"