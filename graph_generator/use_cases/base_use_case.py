from abc import ABC, abstractmethod
import pandas as pd
import os
import re

class UseCase(ABC):
    def __init__(self, name):
        self.name = name

    @abstractmethod
    def run(self, plotter, target_unit='kWh'):
        pass

    def _get_data_path(self, filename):
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_path, 'data', 'graphs', filename)

    def _load_data(self, filename):
        data_path = self._get_data_path(filename)
        if not os.path.exists(data_path):
            print(f"Erro: Arquivo de dados não encontrado em {data_path}")
            return None
        try:
            return pd.read_csv(data_path)
        except Exception as e:
            print(f"Erro ao ler o arquivo CSV: {e}")
            return None

    def _filter_columns_by_unit(self, df, x_column, target_unit):
        """
        Filtra as colunas do DataFrame para manter apenas as que possuem a unidade desejada

        Args:
            df: DataFrame com os dados
            x_column: Nome da coluna X (será sempre mantida)
            target_unit: Unidade desejada ('kW' ou 'kWh')

        Returns:
            Lista de colunas que possuem a unidade desejada (mais a coluna X)
        """
        columns_to_plot = []

        for col in df.columns:
            if col == x_column:
                continue

            # Extrai a unidade da coluna
            matches = re.findall(r'\((.*?)\)', col)
            if not matches:
                continue

            current_unit = matches[-1]

            # Se a unidade é a desejada, adiciona à lista
            if current_unit == target_unit:
                columns_to_plot.append(col)

        return columns_to_plot

    def _clean_column_name(self, col_name: str) -> str:
        """Remove a unidade entre parênteses e espaços redundantes do nome da coluna.

        Exemplos:
            'Potência gerada (kW)' -> 'Potência gerada'
            'Curva de carga da UC (kWh)' -> 'Curva de carga da UC'
        """
        if not isinstance(col_name, str):
            return col_name
        # Remove qualquer conteúdo entre parênteses (e espaços adjacentes)
        cleaned = re.sub(r'\s*\([^)]*\)\s*', ' ', col_name)
        return cleaned.strip()
