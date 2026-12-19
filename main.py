"""Refactorización a LCEL asíncrono: prompt | modelo | parser."""

import asyncio
import os

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

# Carga OPENAI_API_KEY y OPENAI_MODEL desde el .env (ChatOpenAI lee la key solo).
load_dotenv()

# 1. Modelo: reemplaza al AsyncOpenAI del Módulo 1.
model = ChatOpenAI(
    model=os.environ["OPENAI_MODEL"],
    # gpt-6-luna solo acepta el valor por defecto (1): con 0.3 la API responde 400.
    temperature=1,
)

# 2. Prompt con roles: system + human. {pregunta} se completa en ainvoke().
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "Responde en español, de forma breve y clara."),
        ("human", "{pregunta}"),
    ]
)

# 3. Cadena LCEL: dict -> mensajes -> AIMessage -> str.
chain = prompt | model | StrOutputParser()


async def main() -> None:
    respuesta = await chain.ainvoke({"pregunta": "¿Qué es la entropía?"})
    print(respuesta)


if __name__ == "__main__":
    asyncio.run(main())
