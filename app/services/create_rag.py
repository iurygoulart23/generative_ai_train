"""
Script SIMPLES para criar RAG com PDF

Este script:
1. Le o PDF de boardgames
2. Divide em peda�os menores
3. Cria embeddings (vetores)
4. Salva no Firestore
"""

import os
from dotenv import load_dotenv
from google.cloud import firestore
from langchain_google_vertexai import VertexAIEmbeddings
from pypdf import PdfReader

load_dotenv()


def ler_pdf(caminho_pdf):
    """
    L� um arquivo PDF e retorna o texto.

    Args:
        caminho_pdf: Caminho para o arquivo PDF

    Returns:
        Texto completo do PDF
    """
    print(f"- Lendo PDF: {caminho_pdf}")

    # Ler PDF
    reader = PdfReader(caminho_pdf)

    # Juntar todo o texto
    texto_completo = ""
    for pagina in reader.pages:
        texto_completo += pagina.extract_text() + "\n"

    print(f"PDF lido! Total de paginas: {len(reader.pages)}")

    return texto_completo


def dividir_texto(texto, tamanho=1000):
    """
    Divide texto em pedacos menores.

    Args:
        texto: Texto para dividir
        tamanho: Tamanho de cada peda�o

    Returns:
        Lista de peda�os de texto
    """
    print(f"- Dividindo texto em pedacos de {tamanho} caracteres...")

    # Dividir por par�grafo
    paragrafos = texto.split('\n\n')

    pedacos = []
    pedaco_atual = ""

    for paragrafo in paragrafos:
        # Se adicionar este par�grafo ficar muito grande, salva o peda�o atual
        if len(pedaco_atual) + len(paragrafo) > tamanho and pedaco_atual:
            pedacos.append(pedaco_atual.strip())
            pedaco_atual = paragrafo
        else:
            pedaco_atual += "\n\n" + paragrafo

    # Adicionar �ltimo peda�o
    if pedaco_atual:
        pedacos.append(pedaco_atual.strip())

    print(f" Texto dividido em {len(pedacos)} peda�os")

    return pedacos


def criar_embeddings(texto):
    """
    Cria embedding (vetor) de um texto.

    Args:
        texto: Texto para criar embedding

    Returns:
        Lista de n�meros (vetor)
    """
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT")

    # Modelo de embeddings do Google
    embeddings_model = VertexAIEmbeddings(
        model_name="text-embedding-004",
        project=project_id,
    )

    # Criar embedding
    embedding = embeddings_model.embed_documents([texto])[0]

    return embedding


def salvar_no_firestore(pedacos_texto, colecao="manual_boardgame"):
    """
    Salva peda�os de texto no Firestore com embeddings.

    Args:
        pedacos_texto: Lista de peda�os de texto
        colecao: Nome da cole��o no Firestore
    """
    print(f"\n= Salvando no Firestore...")
    print(f"= Colecao: {colecao}")

    # Conectar no Firestore
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    db = firestore.Client(project=project_id)

    # Salvar cada peda�o
    for i, texto in enumerate(pedacos_texto, 1):
        print(f"[{i}/{len(pedacos_texto)}] Salvando pedaco {i}...", end=" ")

        try:
            # Criar embedding
            embedding = criar_embeddings(texto)

            # Salvar no Firestore
            doc_ref = db.collection(colecao).document(f"chunk_{i}")
            doc_ref.set({
                "texto": texto,
                "embedding": embedding,
                "chunk_id": i,
                "total_chunks": len(pedacos_texto)
            })

            print("-")

        except Exception as e:
            print(f"- Erro: {e}")

    print(f"\n Todos os pedacos salvos no Firestore!")


def main():
    """
    Funcao principal - executa todo o processo.
    """
    print("\n" + "=" * 60)
    print("= CRIANDO RAG COM PDF DE BOARDGAMES")
    print("=" * 60 + "\n")

    # Verificar se .env est� configurado
    if not os.getenv("GOOGLE_CLOUD_PROJECT"):
        print("L ERRO: Configure o arquivo .env com GOOGLE_CLOUD_PROJECT")
        return

    # Caminho do PDF
    pdf_path = "data/create_boardgame.pdf"

    if not os.path.exists(pdf_path):
        print(f"L ERRO: PDF n�o encontrado em {pdf_path}")
        return

    # PASSO 1: Ler PDF
    texto = ler_pdf(pdf_path)

    # PASSO 2: Dividir texto
    pedacos = dividir_texto(texto, tamanho=1000)

    # PASSO 3: Salvar no Firestore com embeddings
    salvar_no_firestore(pedacos)

    print("\n" + "=" * 60)
    print(" PROCESSO CONCLUIDO!")
    print("=" * 60)
    print("\nAgora voce pode fazer perguntas sobre o PDF!")


if __name__ == "__main__":
    main()
