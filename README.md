# VESTI-IA

Microaplicación de gestión de inventario y pedidos desarrollada con Python y Streamlit.

## Archivos
- `app.py`: aplicación principal.
- `inventario.csv`: inventario inicial de demostración.
- `pedidos.csv`: historial vacío para comenzar las pruebas.
- `requirements.txt`: dependencias.

## Publicación en Streamlit Community Cloud
1. Subir estos archivos a la raíz de un repositorio de GitHub.
2. En Streamlit Community Cloud, crear una aplicación desde ese repositorio.
3. Seleccionar la rama `main` y el archivo principal `app.py`.
4. En Advanced settings > Secrets, configurar la clave `MAKE_WEBHOOK_URL`.

Formato del secreto (pegar el valor real únicamente en Streamlit, no en GitHub):
```toml
MAKE_WEBHOOK_URL = "PEGAR_AQUI_LA_URL_PRIVADA_DEL_WEBHOOK_DE_MAKE"
```

## Ejecución local
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Seguridad y persistencia
No subir `.streamlit/secrets.toml`, claves ni la URL privada del webhook. Esta versión usa archivos CSV locales; en un despliegue en la nube, esos archivos no deben considerarse almacenamiento permanente. Los registros recibidos por Make y guardados en Google Sheets constituyen el registro externo del flujo.
