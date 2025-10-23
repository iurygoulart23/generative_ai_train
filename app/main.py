"""
Como usar:
1. Configure o .env com GOOGLE_CLOUD_PROJECT
2. Execute: python app/services/create_rag.py (só 1 vez, para processar o PDF)
3. Execute: python app/main.py
"""

import os
from dotenv import load_dotenv
from app.orchestrator import GeminiOrchestrator

load_dotenv()


def main():
    """Função principal - MODIFIQUE AS PERGUNTAS AQUI!"""

    print("\nSISTEMA DE AGENTES COM IA")
    print("=" * 70)

    # Verificar configuração
    if not os.getenv("GOOGLE_CLOUD_PROJECT"):
        print("\nERRO: Configure o arquivo .env!")
        return

    # Criar orquestrador
    print("\nIniciando sistema...")
    orquestrador = GeminiOrchestrator()
    print("Sistema pronto!\n")

    # ========================================================================
    # SUAS PERGUNTAS AQUI! Modifique esta lista:
    # ========================================================================

    perguntas = [
        "Como criar um protótipo de boardgame?",
        "Quais são as principais mecânicas de jogos?",

        # Descomente se tiver BigQuery configurado:
        # "Quantos produtos tem na tabela?",
        # "Liste os 5 produtos mais caros",
    ]

    # ========================================================================

    # Fazer as perguntas
    for pergunta in perguntas:
        orquestrador.perguntar(pergunta)


if __name__ == "__main__":
    main()
