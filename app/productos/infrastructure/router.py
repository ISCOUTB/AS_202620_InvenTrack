from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.productos.application.crear_producto import CrearProducto
from app.productos.application.eliminar_producto import EliminarProducto
from app.productos.application.consultar_producto import ConsultarProducto
from app.productos.domain.exceptions import ProductoNoEncontrado, ProductoYaExiste


class CrearProductoRequest(BaseModel):
    id: str = Field(pattern=r"^[A-Za-z0-9_-][A-Za-z0-9._-]*$")
    nombre: str


class ProductoResponse(BaseModel):
    id: str
    nombre: str
    activo: bool


class EliminarProductoResponse(BaseModel):
    eliminado_fisicamente: bool
    desactivado: bool
    mensaje: str


def crear_router(
    crear_producto: CrearProducto,
    eliminar_producto: EliminarProducto,
    consultar_producto: ConsultarProducto,
) -> APIRouter:

    router = APIRouter()

    @router.get("/productos")
    def listar() -> list[ProductoResponse]:
        return [
            ProductoResponse(id=producto.id, nombre=producto.nombre, activo=producto.activo)
            for producto in consultar_producto.listar()
        ]

    @router.post("/productos", status_code=201, responses={409: {"description": "Producto existente"}})
    def crear(payload: CrearProductoRequest) -> ProductoResponse:
        try:
            producto = crear_producto.ejecutar(payload.id, payload.nombre)
        except ProductoYaExiste as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        return ProductoResponse(id=producto.id, nombre=producto.nombre, activo=producto.activo)

    @router.delete(
        "/productos/{producto_id}",
        responses={404: {"description": "Not Found"}},
    )
    def eliminar(producto_id: str) -> EliminarProductoResponse:
        try:
            resultado = eliminar_producto.ejecutar(producto_id)
        except ProductoNoEncontrado:
            raise HTTPException(status_code=404, detail="Producto no encontrado")

        if resultado.eliminado_fisicamente:
            mensaje = "Producto eliminado físicamente (no tenía movimientos asociados)."
        else:
            mensaje = (
                "Producto NO eliminado físicamente por tener movimientos asociados "
                "(ESC-02): se desactivó en su lugar (borrado lógico)."
            )

        return EliminarProductoResponse(
            eliminado_fisicamente=resultado.eliminado_fisicamente,
            desactivado=resultado.desactivado,
            mensaje=mensaje,
        )

    return router
