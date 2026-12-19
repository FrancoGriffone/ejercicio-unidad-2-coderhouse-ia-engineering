# Refactorización a LCEL Asíncrono

Migración del cliente del Módulo 1, que llamaba directo al SDK de OpenAI (`AsyncOpenAI`), a una cadena declarativa de **LangChain Expression Language (LCEL)**.

La cadena recibe un diccionario con la pregunta, arma el prompt, consulta al modelo y devuelve la respuesta como texto plano:

```python
chain = prompt | model | StrOutputParser()
respuesta = await chain.ainvoke({"pregunta": "¿Qué es la entropía?"})
```

## Estructura

| Archivo | Qué hace |
|---|---|
| `main.py` | Define el modelo, el prompt y la cadena LCEL, y la ejecuta de forma asíncrona |
| `.env.example` | Plantilla de las variables de entorno |
| `requirements.txt` | Dependencias con sus versiones |

## Requisitos

- Python 3.12 (probado con 3.12.10).
- Una API key de OpenAI.

## Instalación

En Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

En macOS o Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuración

Copia la plantilla y completa tus valores:

```powershell
Copy-Item .env.example .env   # en macOS/Linux: cp .env.example .env
```

| Variable | Descripción |
|---|---|
| `OPENAI_API_KEY` | API key de OpenAI |
| `OPENAI_MODEL` | Modelo de OpenAI, por ejemplo `gpt-6-luna` |

Las dos son obligatorias: si falta `OPENAI_MODEL`, el script se detiene con un error en lugar de usar otro modelo.

## Uso

```powershell
python main.py
```

Salida de ejemplo:

```text
La **entropía** mide cuántas formas distintas puede organizarse un sistema sin que cambie su estado observable. En termodinámica, suele asociarse con la dispersión de la energía; en teoría de la información, con la incertidumbre de un mensaje.
```

## Cómo funciona

| Paso | Componente | Entrada → salida |
|---|---|---|
| 1 | `ChatPromptTemplate.from_messages` | `{"pregunta": "..."}` → mensajes `system` + `human` |
| 2 | `ChatOpenAI` | mensajes → `AIMessage` |
| 3 | `StrOutputParser` | `AIMessage` → `str` |

- **Modelo:** `ChatOpenAI` reemplaza la inicialización manual de `AsyncOpenAI`. Lee la API key del entorno y el modelo de `OPENAI_MODEL`.
- **Prompt:** un mensaje `system` con las instrucciones y un mensaje `human` con la variable `{pregunta}`. La llave del diccionario que se pasa a `ainvoke()` coincide con la del template.
- **Cadena:** los tres componentes se conectan con el operador `|`, sin lógica imperativa.
- **Ejecución asíncrona:** `main()` es una corrutina que hace `await chain.ainvoke(...)` y se lanza con `asyncio.run()`.

## Antes y después

| | Módulo 1 (SDK) | LCEL |
|---|---|---|
| Cliente | `AsyncOpenAI(api_key=...)` | `ChatOpenAI(model=..., temperature=...)` |
| Mensajes | Lista de diccionarios armada a mano | `ChatPromptTemplate` con variables |
| Llamada | `await client.chat.completions.create(...)` | `await chain.ainvoke({...})` |
| Texto | `response.choices[0].message.content` | `StrOutputParser()` |

## Nota sobre `temperature`

`gpt-6-luna` solo acepta la temperatura por defecto (`1`): con otro valor, por ejemplo `0.3`, la API responde con un error 400. Por eso `temperature` está configurada en `1`. Para usar otro valor hay que elegir un modelo que lo admita.
