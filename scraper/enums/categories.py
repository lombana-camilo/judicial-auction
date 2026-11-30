from enum import Enum


class Category(Enum):
    """Filter types accepted by the portal's dropdown endpoint."""

    DEPARTAMENTO = "departamento"
    MUNICIPIO = "municipio"
