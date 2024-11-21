from enum import Enum

class Category(Enum):
    MUNI = "muni"
    DESPACHO = "despacho"

def construct_url(id_value, category: Category):
    base_url = "https://publicacionesprocesales.ramajudicial.gov.co/c/portal/layout?"
    params = {
        "p_l_id": "6098928",
        "p_p_id": "co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb",
        "p_p_lifecycle": "0",
        "p_p_state": "normal",
        "_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_action": "filterCategories",
    }

    if category == Category.MUNI:
        params["_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_tipoCategoria"] = "muni"
        params["_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_idMuni"] = id_value
    elif category == Category.DESPACHO:
        params["_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_tipoCategoria"] = "despacho"
        params["_co_com_avanti_efectosProcesales_PublicacionesEfectosProcesalesPortlet_INSTANCE_qOzzZevqIWbb_idDespacho"] = id_value
    else:
        raise ValueError("Invalid category provided. Use Category.MUNI or Category.DESPACHO.")

    return base_url + '&'.join([f"{key}={value}" for key, value in params.items()])

def constructDocumentUrl(link ):
    base_url = "https://publicacionesprocesales.ramajudicial.gov.co"
    return base_url + link


