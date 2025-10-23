"""
Agente RAG (Retrieval Augmented Generation)

Este agente busca informações no manual de boardgames armazenado no Firestore
e usa o Gemini para gerar respostas baseadas no contexto encontrado.
"""

import os
from dotenv import load_dotenv
from google.cloud import firestore
from langchain_google_vertexai import ChatVertexAI, VertexAIEmbeddings

load_dotenv()


class AgenteRAG:
    """Agente que responde perguntas sobre o manual de boardgames usando RAG."""

    def __init__(self):
        self.project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        self.db = firestore.Client(project=self.project_id)

        # Modelo para criar embeddings
        self.embeddings = VertexAIEmbeddings(
            model_name="text-embedding-004",
            project=self.project_id,
        )

        # Gemini para gerar respostas
        self.gemini = ChatVertexAI(
            model_name="gemini-2.0-flash-exp",
            project=self.project_id,
            temperature=0.5,
        )

    def buscar_contexto(self, pergunta):
        """
        Busca trechos relevantes do manual no Firestore.

        Args:
            pergunta: Pergunta do usuário

        Returns:
            Lista com os 3 trechos mais relevantes
        """
        # Criar embedding da pergunta
        embedding_pergunta = self.embeddings.embed_documents([pergunta])[0]

        # Buscar documentos no Firestore
        docs = self.db.collection("manual_boardgame").stream()

        textos_similares = []
        for doc in docs:
            dados = doc.to_dict()
            texto = dados.get("texto", "")
            embedding_doc = dados.get("embedding", [])

            if embedding_doc:
                # Calcular similaridade (produto escalar)
                score = sum(a * b for a, b in zip(embedding_pergunta, embedding_doc))
                textos_similares.append({"texto": texto, "score": score})

        # Ordenar por score e retornar os 3 melhores
        textos_similares.sort(key=lambda x: x["score"], reverse=True)
        return [item["texto"] for item in textos_similares[:3]]

    def responder(self, pergunta):
        """
        Responde uma pergunta usando RAG.

        Args:
            pergunta: Pergunta do usuário

        Returns:
            Resposta gerada pelo Gemini baseada no contexto
        """
        print(f"\nBuscando no manual de boardgames...")

        # Buscar contexto relevante
        trechos = self.buscar_contexto(pergunta)

        if not trechos:
            return "Não encontrei informações sobre isso no manual."

        # Juntar os trechos
        contexto = "\n\n---\n\n".join(trechos)

        # Criar prompt para o Gemini
        prompt = f"""
        Você é um especialista em criação de boardgames.

        Responda a pergunta usando APENAS as informações abaixo.
        Se a informação não estiver no contexto, diga que não encontrou.

        INFORMAÇÕES DO MANUAL:
        {contexto}

        PERGUNTA: {pergunta}

        RESPOSTA:
        """

        # Gerar resposta
        resposta = self.gemini.invoke(prompt)
        return resposta.content
