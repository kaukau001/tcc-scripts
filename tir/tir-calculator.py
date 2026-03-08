"""
Script genérico para calcular a Taxa Interna de Retorno (TIR) de diferentes cenários.
"""
import sys
import os

# Adiciona o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from use_cases.irr_default import IrrDefaultUseCase
from use_cases.irr_battery import IrrBatteryUseCase


def main():
    """
    Executa o cálculo da TIR para o use case selecionado.
    """
    # Dicionário de use cases disponíveis
    use_cases = {
        'default': IrrDefaultUseCase,
        'battery': IrrBatteryUseCase
    }

    # Verifica se foi passado um argumento
    if len(sys.argv) < 2:
        print("\n" + "="*70)
        print("CALCULADORA DE TAXA INTERNA DE RETORNO (TIR)")
        print("="*70)
        print("\nUso: python tir-calculator.py <use-case>")
        print("\nUse cases disponíveis:")
        print("  - default  : Cenário padrão (sem bateria)")
        print("  - battery  : Cenário com bateria")
        print("\nExemplo: python tir-calculator.py default")
        print("="*70 + "\n")
        sys.exit(1)

    use_case_name = sys.argv[1].lower()

    # Valida o use case
    if use_case_name not in use_cases:
        print(f"\nErro: Use case '{use_case_name}' não encontrado.")
        print(f"Use cases disponíveis: {', '.join(use_cases.keys())}\n")
        sys.exit(1)

    # Executa o use case selecionado
    try:
        use_case_class = use_cases[use_case_name]
        use_case = use_case_class()
        irr = use_case.run()

        # Retorna código de sucesso
        sys.exit(0)

    except Exception as e:
        print(f"\nErro ao executar o cálculo da TIR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

