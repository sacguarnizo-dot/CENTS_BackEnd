"""Servicio de configuración: preferencias, notificaciones, seguridad y privacidad."""

from app.models.entidades import EspacioFinanciero
from app.schemas.configuracion import (
    NotificacionesUpdate,
    PreferenciasUpdate,
    SeguridadUpdate,
)

TERMINOS_CONDICIONES = [
    {"titulo": "1. Aceptación de los términos", "contenido": "Al crear una cuenta o utilizar CENTS, el usuario declara haber leído, comprendido y aceptado los presentes Términos y Condiciones. Si no está de acuerdo con alguna de sus disposiciones, deberá abstenerse de utilizar la aplicación."},
    {"titulo": "2. Descripción del servicio", "contenido": "CENTS es una herramienta de gestión financiera personal que permite registrar ingresos, gastos, presupuestos e inversiones con fines informativos y organizativos. La aplicación no constituye asesoría financiera, contable, legal ni tributaria."},
    {"titulo": "3. Registro y seguridad de la cuenta", "contenido": "El usuario es responsable de la veracidad de los datos proporcionados y de mantener la confidencialidad de sus credenciales de acceso. Cualquier actividad realizada desde su cuenta se presumirá efectuada por el propio usuario."},
    {"titulo": "4. Uso adecuado", "contenido": "El usuario se compromete a utilizar la aplicación de forma lícita y a no intentar vulnerar su seguridad, alterar su funcionamiento ni acceder a información de terceros."},
    {"titulo": "5. Propiedad intelectual", "contenido": "El software, el diseño, las marcas y los contenidos de CENTS pertenecen a sus titulares y se encuentran protegidos por la normativa aplicable. Se concede al usuario una licencia limitada, personal, revocable y no exclusiva para su uso."},
    {"titulo": "6. Limitación de responsabilidad", "contenido": "CENTS se ofrece «tal cual», sin garantía de disponibilidad ininterrumpida. Sus titulares no serán responsables por las decisiones financieras adoptadas con base en la información registrada ni por las pérdidas derivadas del uso de la aplicación."},
    {"titulo": "7. Modificaciones", "contenido": "Los presentes términos podrán ser actualizados en cualquier momento. El uso continuado de la aplicación tras la publicación de los cambios implicará su aceptación."},
    {"titulo": "8. Legislación aplicable", "contenido": "Estos términos se rigen por la legislación vigente del país del titular del servicio y cualquier controversia se someterá a los tribunales competentes."},
]

POLITICA_PRIVACIDAD = [
    {"titulo": "Datos que recopilamos", "contenido": "CENTS trata los datos que el usuario registra voluntariamente: información de perfil, ingresos, gastos, presupuestos e inversiones, así como las preferencias de configuración de la aplicación."},
    {"titulo": "Finalidad del tratamiento", "contenido": "Los datos se utilizan exclusivamente para prestar las funciones de la aplicación, personalizar la experiencia del usuario y mejorar el servicio. No se comercializan ni se ceden a terceros sin consentimiento previo."},
    {"titulo": "Conservación y seguridad", "contenido": "La información se conserva durante el tiempo que la cuenta permanezca activa y se protege mediante medidas técnicas y organizativas razonables para evitar accesos no autorizados, pérdida o alteración."},
    {"titulo": "Derechos del usuario", "contenido": "El usuario puede solicitar el acceso, la rectificación o la eliminación de sus datos personales, así como oponerse a su tratamiento, conforme a la normativa de protección de datos aplicable."},
    {"titulo": "Contacto", "contenido": "Para cualquier consulta sobre privacidad, el usuario podrá comunicarse con el equipo de CENTS a través de los canales de soporte de la aplicación."},
]


def obtener_configuracion(espacio: EspacioFinanciero) -> dict:
    return {
        "moneda": espacio.usuario.moneda,
        "idioma": espacio.usuario.idioma,
        "tema": espacio.usuario.tema,
        "notificaciones": dict(espacio.notificaciones),
        "seguridad": dict(espacio.seguridad),
    }


def actualizar_preferencias(espacio: EspacioFinanciero, datos: PreferenciasUpdate) -> dict:
    if datos.moneda is not None:
        espacio.usuario.moneda = datos.moneda
    if datos.idioma is not None:
        espacio.usuario.idioma = datos.idioma
    if datos.tema is not None:
        espacio.usuario.tema = datos.tema
    return obtener_configuracion(espacio)


def actualizar_notificaciones(espacio: EspacioFinanciero, datos: NotificacionesUpdate) -> dict:
    cambios = datos.model_dump(exclude_none=True)
    espacio.notificaciones.update(cambios)
    return dict(espacio.notificaciones)


def actualizar_seguridad(espacio: EspacioFinanciero, datos: SeguridadUpdate) -> dict:
    cambios = datos.model_dump(exclude_none=True)
    espacio.seguridad.update(cambios)
    return dict(espacio.seguridad)


def obtener_privacidad() -> dict:
    return {
        "ultima_actualizacion_terminos": "1 de noviembre de 2026",
        "terminos": TERMINOS_CONDICIONES,
        "politica_privacidad": POLITICA_PRIVACIDAD,
    }
