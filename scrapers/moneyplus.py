
import httpx
from scrapers.utils import normalize_rate


async def scrap_moneyplus():
    casa = "moneyplus"
    url = "https://moneyplus.com.pe/"
    endpoint = "https://novodivisaspro.pseperu.pro/api/digital/public/tc"

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Origin": "https://moneyplus.com.pe",
        "Referer": "https://moneyplus.com.pe/",
        "X-Digital-Tenant": "money-plus",
    }

    try:
        async with httpx.AsyncClient(
            headers=headers,
            timeout=20,
            follow_redirects=True,
        ) as client:
            response = await client.get(endpoint)
            response.raise_for_status()
            data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Formato de respuesta inesperado")

        if str(data.get("moneda", "")).upper() != "USD":
            raise ValueError("La cotización no corresponde a USD")

        if data.get("disponible") is not True:
            return {
                "casa": casa,
                "url": url,
                "compra": None,
                "venta": None,
                "estado": "cerrado",
            }

        compra_raw = data.get("compra")
        venta_raw = data.get("venta")

        compra = (
            normalize_rate(str(compra_raw))
            if compra_raw is not None else None
        )
        venta = (
            normalize_rate(str(venta_raw))
            if venta_raw is not None else None
        )

        if (
            compra is None
            or venta is None
            or compra <= 0
            or venta <= 0
        ):
            raise ValueError("Cotización incompleta o inválida")

        return {
            "casa": casa,
            "url": url,
            "compra": compra,
            "venta": venta,
            "estado": "abierto",
        }

    except Exception as e:
        return {
            "casa": casa,
            "url": url,
            "compra": None,
            "venta": None,
            "estado": "error",
            "error": f"No se pudo scrapear MoneyPlus: {e}",
        }
