"""
Orquestrador Gemini

Este orquestrador usa o Gemini para decidir qual agente deve
responder cada pergunta do usuário.
"""

import os
from dotenv import load_dotenv
from langchain_google_vertexai import ChatVertexAI
from app.agents import AgenteRAG, AgenteSQL

load_dotenv()


class GeminiOrchestrator:
    """
    Orquestrador que usa Gemini para decidir qual agente usar.
    """

    def __init__(self):
        self.project_id = os.getenv("GOOGLE_CLOUD_PROJECT")

        # Criar os agentes
        self.agente_rag = AgenteRAG()
        self.agente_sql = AgenteSQL()

        # Gemini para decisão de roteamento
        self.gemini = ChatVertexAI(
            model_name="gemini-2.0-flash-exp",
            project=self.project_id,
            temperature=0,
        )

    def decidir_agente(self, pergunta):
        """
        Decide qual agente deve responder a pergunta.

        Args:
            pergunta: Pergunta do usuário

        Returns:
            "rag" ou "sql"
        """
        prompt = f"""
        Você precisa decidir qual agente responde esta pergunta:

        PERGUNTA: {pergunta}

        OPÇÕES:
        - sql: Para perguntas sobre DADOS, TABELAS, CONSULTAS, NÚMEROS, ESTATÍSTICAS
        - rag: Para perguntas sobre COMO CRIAR BOARDGAMES, MECÂNICAS, REGRAS, DESIGN

        Responda APENAS "sql" ou "rag".
        """

        resposta = self.gemini.invoke(prompt)
        decisao = resposta.content.strip().lower()

        return "sql" if "sql" in decisao else "rag"

    def perguntar(self, pergunta):
        """
        Processa uma pergunta e retorna a resposta.

        Args:
            pergunta: Pergunta do usuário

        Returns:
            Resposta do agente apropriado
        """
        print("\n" + "=" * 70)
        print(f"PERGUNTA: {pergunta}")
        print("=" * 70)

        # Decidir qual agente usar
        tipo_agente = self.decidir_agente(pergunta)
        print(f"\nUsando agente: {tipo_agente.upper()}")

        # Chamar o agente apropriado
        if tipo_agente == "sql":
            resposta = self.agente_sql.responder(pergunta)
        else:
            resposta = self.agente_rag.responder(pergunta)

        print("\nRESPOSTA:")
        print(resposta)
        print("\n" + "=" * 70)

        return resposta
