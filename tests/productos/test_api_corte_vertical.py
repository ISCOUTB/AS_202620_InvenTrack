import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_listar_productos_devuelve_catalogo_actual():
    client.post("/productos", json={"id": "api-listado", "nombre": "Café 250g"})

    response = client.get("/productos")

    assert response.status_code == 200
    assert {
        "id": "api-listado",
        "nombre": "Café 250g",
        "activo": True,
    } in response.json()


def test_corte_vertical_eliminar_producto_sin_movimientos():
    client.post("/productos", json={"id": "api-p1", "nombre": "Café 250g"})

    response = client.delete("/productos/api-p1")

    assert response.status_code == 200
    body = response.json()
    assert body["eliminado_fisicamente"] is True
    assert body["desactivado"] is False


def test_corte_vertical_eliminar_producto_con_movimientos_lo_desactiva():
    # A partir del ADR-0003, el movimiento se registra en el módulo real
    # de inventario (ya no se simula con un endpoint de prueba).
    client.post("/productos", json={"id": "api-p2", "nombre": "Azúcar 1kg"})
    client.post("/inventario/api-p2/entradas", json={"cantidad": 5})

    response = client.delete("/productos/api-p2")

    assert response.status_code == 200
    body = response.json()
    assert body["eliminado_fisicamente"] is False
    assert body["desactivado"] is True
    assert "ESC-02" in body["mensaje"]


def test_corte_vertical_eliminar_producto_inexistente_da_404():
    response = client.delete("/productos/no-existe")

    assert response.status_code == 404


@pytest.mark.parametrize("sku", ["", "   ", "REV/1", ".", "..", "A?1", "B#1"])
def test_rechaza_id_invalido_sin_crear_producto(sku):
    response = client.post("/productos", json={"id": sku, "nombre": "Revisión"})
    assert response.status_code == 422
    assert all(producto["id"] != sku for producto in client.get("/productos").json())


def test_sku_con_puntuacion_permite_operar_desde_el_catalogo():
    sku = "REV_1.a-2"
    assert client.post("/productos", json={"id": sku, "nombre": "Revisión"}).status_code == 201
    assert client.post(f"/inventario/{sku}/entradas", json={"cantidad": 2}).status_code == 200
    assert client.post(f"/inventario/{sku}/salidas", json={"cantidad": 1}).status_code == 200
    assert client.get(f"/inventario/{sku}").json()["cantidad"] == 1
    assert client.delete(f"/productos/{sku}").json()["desactivado"]
