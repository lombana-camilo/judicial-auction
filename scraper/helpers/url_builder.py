from enums.categories import Category

class URLBuilder:
    """A helper class for constructing URLs for court data."""

    # Private readonly base URLs
    __BASE_URL = "https://publicacionesprocesales.ramajudicial.gov.co/c/portal/layout?"
    __DOCUMENT_BASE_URL = "https://publicacionesprocesales.ramajudicial.gov.co"

    @staticmethod
    def construct_url(id_value: str, category: Category) -> str:
        """
        Constructs a URL based on the given ID and category.

        Args:
            id_value (str): The ID value to include in the URL.
            category (Category): The category type (DEPARTAMENTO, MUNI, or DESPACHO).

        Returns:
            str: The constructed URL.
        """
        params = {
            "p_l_id": "6098928",
            "p_p_id": "co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb",
            "p_p_lifecycle": "0",
            "p_p_state": "normal",
            "_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_action": "filterCategories",
        }

        if category == Category.DEPARTAMENTO:
            params["_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_tipoCategoria"] = "depto"
            params["_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_idDepto"] = id_value
        elif category == Category.MUNI:
            params["_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_tipoCategoria"] = "muni"
            params["_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_idMuni"] = id_value
        elif category == Category.DESPACHO:
            params["_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_tipoCategoria"] = "despacho"
            params["_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_idDespacho"] = id_value
        else:
            raise ValueError("Invalid category provided. Use Category.DEPARTAMENTO, Category.MUNI, or Category.DESPACHO.")

        return URLBuilder.__BASE_URL + '&'.join([f"{key}={value}" for key, value in params.items()])

    @staticmethod
    def construct_document_url(link: str) -> str:
        """
        Constructs a full document URL based on the given relative link.

        Args:
            link (str): The relative link to the document.

        Returns:
            str: The full document URL.
        """
        return f"{URLBuilder.__DOCUMENT_BASE_URL}{link}"
