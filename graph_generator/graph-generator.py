import sys
import os

from graph_generator.plotter import GraphPlotter

# Adiciona o diretório atual ao path para permitir importação dos use_cases
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    # Input para acionar o use case (pode ser via argumento de linha de comando ou hardcoded)
    if len(sys.argv) > 1:
        use_case_name = sys.argv[1]
    else:
        use_case_name = "solar-default-use-case"

    print(f"Iniciando geração de gráfico para o use case: {use_case_name}")

    plotter = GraphPlotter()

    if use_case_name == "solar-default-use-case":
        try:
            from use_cases.solar_default import SolarDefaultUseCase
            use_case = SolarDefaultUseCase()
            use_case.run(plotter)
        except ImportError as e:
            print(f"Erro ao importar o use case '{use_case_name}': {e}")
    else:
        print(f"Use case '{use_case_name}' não reconhecido.")

if __name__ == "__main__":
    main()
