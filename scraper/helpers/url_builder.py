from urllib.parse import urlencode

from enums.categories import Category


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
