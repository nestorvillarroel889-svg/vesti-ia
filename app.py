
import streamlit as st
import pandas as pd
import requests
import uuid
from pathlib import Path
from datetime import datetime

# =====================================
# CONFIGURACION GENERAL
# =====================================

st.set_page_config(
    page_title="VESTI-IA",
    page_icon="👕",
    layout="wide"
)

CARPETA = Path(__file__).parent
ARCHIVO_INVENTARIO = CARPETA / "inventario.csv"
ARCHIVO_PEDIDOS = CARPETA / "pedidos.csv"


# =====================================
# CONEXION CON MAKE
# =====================================

def enviar_a_make(datos):
    try:
        url = st.secrets["MAKE_WEBHOOK_URL"]

        respuesta = requests.post(
            url,
            json=datos,
            timeout=20
        )

        respuesta.raise_for_status()
        return True

    except Exception as error:
        st.error(
            "No se pudo confirmar el envio a Make. "
            f"Error: {type(error).__name__}"
        )
        return False


# =====================================
# INVENTARIO INICIAL
# =====================================

productos_iniciales = [
    {
        "Producto": "Polera negra",
        "Talla": "M",
        "Color": "Negro",
        "Precio": 80,
        "Stock": 10
    },
    {
        "Producto": "Jean azul",
        "Talla": "32",
        "Color": "Azul",
        "Precio": 120,
        "Stock": 5
    },
    {
        "Producto": "Camisa blanca",
        "Talla": "L",
        "Color": "Blanco",
        "Precio": 100,
        "Stock": 8
    },
    {
        "Producto": "Chaqueta negra",
        "Talla": "M",
        "Color": "Negro",
        "Precio": 180,
        "Stock": 3
    }
]


# =====================================
# CREAR ARCHIVOS SI NO EXISTEN
# =====================================

if not ARCHIVO_INVENTARIO.exists():
    pd.DataFrame(productos_iniciales).to_csv(
        ARCHIVO_INVENTARIO,
        index=False
    )

if not ARCHIVO_PEDIDOS.exists():
    columnas = [
        "ID_Pedido",
        "Fecha",
        "Cliente",
        "Producto",
        "Talla",
        "Cantidad",
        "Precio",
        "Total",
        "Estado"
    ]

    pd.DataFrame(columns=columnas).to_csv(
        ARCHIVO_PEDIDOS,
        index=False
    )


# =====================================
# CARGAR INFORMACION
# =====================================

inventario = pd.read_csv(ARCHIVO_INVENTARIO)
pedidos = pd.read_csv(ARCHIVO_PEDIDOS)


# =====================================
# ENCABEZADO
# =====================================

st.title("👕 VESTI-IA")

st.subheader(
    "Sistema inteligente de ventas de ropa masculina"
)

st.write(
    "Gestión de inventario, registro de pedidos "
    "y automatización mediante inteligencia artificial."
)


# =====================================
# INDICADORES
# =====================================

col1, col2, col3 = st.columns(3)

col1.metric(
    "Productos registrados",
    len(inventario)
)

col2.metric(
    "Unidades disponibles",
    int(inventario["Stock"].sum())
)

col3.metric(
    "Pedidos registrados",
    len(pedidos)
)

st.divider()


# =====================================
# MOSTRAR INVENTARIO
# =====================================

st.header("📦 Inventario de prendas")

st.dataframe(
    inventario,
    use_container_width=True
)


# =====================================
# REGISTRAR PEDIDOS
# =====================================

st.header("🛒 Registrar nuevo pedido")

with st.form("formulario_pedido"):

    cliente = st.text_input(
        "Nombre del cliente"
    )

    opciones = inventario[
        inventario["Stock"] > 0
    ].index.tolist()

    if opciones:

        producto_seleccionado = st.selectbox(
            "Seleccionar prenda",
            opciones,
            format_func=lambda i:
                f'{inventario.loc[i, "Producto"]} - '
                f'Talla {inventario.loc[i, "Talla"]} - '
                f'Bs {inventario.loc[i, "Precio"]}'
        )

        cantidad = st.number_input(
            "Cantidad",
            min_value=1,
            max_value=100,
            value=1,
            step=1
        )

        enviar = st.form_submit_button(
            "Procesar pedido"
        )

        if enviar:

            stock = int(
                inventario.loc[
                    producto_seleccionado,
                    "Stock"
                ]
            )

            precio = float(
                inventario.loc[
                    producto_seleccionado,
                    "Precio"
                ]
            )

            if not cliente.strip():

                st.error(
                    "Ingresa el nombre del cliente."
                )

            elif cantidad > stock:

                st.error(
                    f"Stock insuficiente. "
                    f"Solo hay {stock} unidades disponibles."
                )

            else:

                # GENERAR IDENTIFICADOR
                nuevo_id = (
                    f"PED-{uuid.uuid4().hex[:8].upper()}"
                )

                fecha = datetime.now().strftime(
                    "%Y-%m-%d %H:%M"
                )

                producto = inventario.loc[
                    producto_seleccionado,
                    "Producto"
                ]

                talla = inventario.loc[
                    producto_seleccionado,
                    "Talla"
                ]

                total = precio * cantidad

                # DATOS DEL PEDIDO LOCAL
                nuevo_pedido = {
                    "ID_Pedido": nuevo_id,
                    "Fecha": fecha,
                    "Cliente": cliente.strip(),
                    "Producto": producto,
                    "Talla": talla,
                    "Cantidad": int(cantidad),
                    "Precio": precio,
                    "Total": total,
                    "Estado": "Pendiente"
                }

                # DATOS PARA MAKE
                datos_make = {
                    "id_pedido": nuevo_id,
                    "cliente": cliente.strip(),
                    "canal": "WhatsApp",
                    "producto": producto,
                    "talla": talla,
                    "cantidad": int(cantidad),
                    "precio": precio,
                    "estado": "Pendiente"
                }

                # ACTUALIZAR INVENTARIO
                inventario.loc[
                    producto_seleccionado,
                    "Stock"
                ] = stock - cantidad

                # GUARDAR PEDIDO LOCALMENTE
                pedidos = pd.concat(
                    [
                        pedidos,
                        pd.DataFrame([nuevo_pedido])
                    ],
                    ignore_index=True
                )

                inventario.to_csv(
                    ARCHIVO_INVENTARIO,
                    index=False
                )

                pedidos.to_csv(
                    ARCHIVO_PEDIDOS,
                    index=False
                )

                st.success(
                    f"Pedido {nuevo_id} registrado. "
                    f"Total: Bs {total:.2f}"
                )

                # ENVIAR A MAKE
                st.info(
                    "Enviando pedido al sistema de automatización..."
                )

                resultado = enviar_a_make(
                    datos_make
                )

                if resultado:

                    st.success(
                        "¡Pedido recibido por el Webhook de Make!"
                    )

                else:

                    st.warning(
                        "El pedido quedó guardado localmente, "
                        "pero no se confirmó su recepción en Make. "
                        "No vuelvas a registrarlo para evitar duplicados."
                    )


    else:

        st.warning(
            "No hay productos disponibles en el inventario."
        )


# =====================================
# HISTORIAL DE PEDIDOS
# =====================================

st.divider()

st.header("📋 Historial de pedidos")

if not pedidos.empty:

    st.dataframe(
        pedidos,
        use_container_width=True
    )

else:

    st.info(
        "Todavía no existen pedidos registrados."
    )
