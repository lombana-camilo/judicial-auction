from datetime import date
from urllib.parse import urlencode

from enums.categories import Category
from enums.publication_types import PublicationType


class URLBuilder:
    """URLs of the Rama Judicial publications portal (portlet V2)."""

    HOME_URL = "https://publicacionesprocesales.ramajudicial.gov.co/"

    _PORTLET_ID = (
        "co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortletV2"
        "_INSTANCE_BIyXQFHVaYaq"
    )
    _NAMESPACE = f"_{_PORTLET_ID}_"
    # Resource URL the portal's own filter script calls; the odd "cacheLevelPage?" is copied as-is.
    _FILTER_BASE_URL = (
        "https://publicacionesprocesales.ramajudicial.gov.co:443/web/publicaciones-procesales/inicio"
        f"?p_p_id={_PORTLET_ID}&p_p_lifecycle=2&p_p_state=normal&p_p_mode=view"
        "&p_p_cacheability=cacheLevelPage?&"
    )

    _LISTING_BASE_URL = (
        "https://publicacionesprocesales.ramajudicial.gov.co:443/web/publicaciones-procesales/inicio"
        f"?p_p_id={_PORTLET_ID}&p_p_lifecycle=0&p_p_state=normal&p_p_mode=view&"
    )
    # Largest page size the portal offers
    PAGE_SIZE = 75

    @classmethod
    def listing_url(
        cls,
        publication_type: PublicationType,
        date_from: date,
        date_to: date,
        page: int = 1,
        municipality_id: str = "",
    ) -> str:
        """Paginated list of publications of one type, published between two dates.

        The portal treats date_to as exclusive. An empty municipality_id means the whole country.
        """
        params = {
            "idStructure": publication_type.value,
            "action": "filterStructures",
            "idMuni": municipality_id,
            "fechaInicio": date_from.isoformat(),
            "fechaFin": date_to.isoformat(),
            "verTotales": "false",
            "resetCur": "false",
            "delta": cls.PAGE_SIZE,
            "cur": page,
        }
        return cls._LISTING_BASE_URL + urlencode(
            {f"{cls._NAMESPACE}{key}": value for key, value in params.items()}
        )

    @classmethod
    def filter_url(cls, category: Category, filter_id: str, portal_id: str = "undefined") -> str:
        """JSON endpoint behind the department/municipality dropdowns.

        A department returns its municipalities ("filtros") and courts ("despachos");
        a municipality returns its courts. Needs the session cookie set by HOME_URL.
        """
        params = {
            f"{cls._NAMESPACE}tipoFiltro": category.value,
            f"{cls._NAMESPACE}idFiltro": filter_id,
            f"{cls._NAMESPACE}id": portal_id,
        }
        return cls._FILTER_BASE_URL + urlencode(params)
