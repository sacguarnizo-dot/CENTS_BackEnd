"""Routers HTTP de la API CENTS y helpers de respuesta compartidos."""

from fastapi.responses import Response


def respuesta_csv(contenido_csv: str, nombre_archivo: str) -> Response:
    return Response(
        content=contenido_csv,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{nombre_archivo}"'},
    )


def respuesta_pdf(contenido_pdf: bytes, nombre_archivo: str) -> Response:
    return Response(
        content=contenido_pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{nombre_archivo}"'},
    )
