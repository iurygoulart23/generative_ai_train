"""
Agente SQL

Este agente converte perguntas em linguagem natural para SQL
e executa queries no Google BigQuery.
"""

import os
from dotenv import load_dotenv
from google.cloud import bigquery
from langchain_google_vertexai import ChatVertexAI

load_dotenv()


class AgenteSQL:
    """Agente que executa consultas SQL no BigQuery."""

    def __init__(self):
        self.project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        self.dataset = os.getenv("BIGQUERY_DATASET", "")

        # Cliente BigQuery
        self.cliente_bq = bigquery.Client(project=self.project_id)

        # Gemini para criar SQL
        self.gemini = ChatVertexAI(
            model_name="gemini-2.0-flash-exp",
            project=self.project_id,
            temperature=0.1,
        )

    def criar_sql(self, pergunta):
        """
        Converte uma pergunta em SQL.

        Args:
            pergunta: Pergunta do usuário

        Returns:
            Query SQL gerada
        """
        prompt = f"""
        Crie uma query SQL para BigQuery baseado nesta pergunta:

        Pergunta: {pergunta}
        Dataset: {self.dataset}

        Retorne APENAS o SQL, sem explicações.
        Use Standard SQL do BigQuery.
        """

        resposta = self.gemini.invoke(prompt)
        sql = resposta.content.strip()

        # Remover markdown se tiver
        if sql.startswith("```"):
            linhas = sql.split("\n")
            sql = "\n".join(linhas[1:-1])

        return sql.strip()

    def executar_sql(self, sql):
        """
        Executa uma query SQL no BigQuery.

        Args:
            sql: Query SQL

        Returns:
            Lista de dicionários com os resultados
        """
        try:
            query_job = self.cliente_bq.query(sql)
            resultados = query_job.result()
            linhas = [dict(row) for row in resultados]
            return linhas
        except Exception as e:
            raise Exception(f"Erro ao executar SQL: {e}")

    def responder(self, pergunta):
        """
        Responde uma pergunta executando SQL no BigQuery.

        Args:
            pergunta: Pergunta do usuário

        Returns:
            Resultados da query ou mensagem de erro
        """
        print(f"\nCriando query SQL...")

        # Criar SQL
        sql = self.criar_sql(pergunta)
        print(f"SQL: {sql}\n")

        try:
            # Executar
            linhas = self.executar_sql(sql)
            print(f"{len(linhas)} resultados encontrados")
            return linhas
        except Exception as e:
            return str(e)
