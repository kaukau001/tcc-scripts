from .base_use_case import UseCase

class SolarBatteryUseCase(UseCase):
    def __init__(self):
        super().__init__("solar-battery-use-case")

    def run(self, plotter, target_unit='kWh'):
        df = self._load_data('battery-case.csv')
        if df is None:
            return

        x_col = 'Time of day (Annual average)'
        if x_col not in df.columns:
            print(f"Erro: Coluna '{x_col}' não encontrada no arquivo CSV.")
            return

        # Filtra as colunas que possuem a unidade desejada
        y_cols = self._filter_columns_by_unit(df, x_col, target_unit)

        if not y_cols:
            print(f"Aviso: Nenhuma coluna encontrada com a unidade '{target_unit}'")
            return

        # Cria legendas limpas (sem a unidade entre parênteses)
        custom_labels = [self._clean_column_name(col) for col in y_cols]

        plotter.plot(
            data=df,
            x_column=x_col,
            y_columns=y_cols,
            title=f"Solar Battery Use Case - {target_unit}",
            x_label="Tempo (h)",
            y_label=target_unit,
            custom_labels=custom_labels
        )

def run(plot_func):
    pass