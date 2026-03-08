import pandas as pd
import numpy as np
from scipy.optimize import brentq
import sys
import os

# Adiciona o diretório raiz ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from graph_generator.use_cases.base_use_case import UseCase

class IrrBatteryUseCase(UseCase):
    """
    Use case para calcular a Taxa Interna de Retorno (TIR) do cenário com bateria.

    A TIR é a taxa de desconto que iguala o VPL a zero:
    VPL = -I + sum(FC_t / (1 + TIR)^t) = 0

    Onde:
    - I é o investimento inicial (FC em t=0, valor negativo)
    - FC_t é o fluxo de caixa em cada período t
    - T é o último período analisado
    - TIR é a taxa de desconto que torna o VPL nulo
    """

    def __init__(self, tma=0.10):
        """
        Inicializa o use case.

        Args:
            tma: Taxa Mínima de Atratividade (decimal, ex: 0.10 para 10%). Padrão: 10%
        """
        super().__init__(name='TIR - Cenário com Bateria')
        self.csv_file = 'data/cash_flow/battery-case.csv'
        self.tma = tma

    def set_tma(self, tma):
        """
        Define a Taxa Mínima de Atratividade.

        Args:
            tma: Taxa em decimal (ex: 0.10 para 10%)
        """
        self.tma = tma

    def load_data(self):
        """Carrega os dados do arquivo CSV de fluxo de caixa"""
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        data_path = os.path.join(base_path, self.csv_file)

        if not os.path.exists(data_path):
            raise FileNotFoundError(f"Arquivo não encontrado: {data_path}")

        return pd.read_csv(data_path, header=None)

    def run(self, plotter=None, unit=None, tma=None):
        """
        Executa o cálculo da TIR.

        Args:
            plotter: Não utilizado neste use case
            unit: Não utilizado neste use case
            tma: Taxa Mínima de Atratividade (decimal). Se None, usa o valor definido no construtor.
        """
        # Usa a TMA passada como parâmetro ou a definida no construtor
        if tma is not None:
            self.tma = tma

        # Carrega os dados
        data = self.load_data()

        # Encontra a linha com o fluxo de caixa
        cash_flow_row = None
        for idx, row in data.iterrows():
            if pd.notna(row.iloc[0]) and 'After-tax cash flow' in str(row.iloc[0]):
                cash_flow_row = row
                break

        if cash_flow_row is None:
            raise ValueError("Não foi possível encontrar a linha 'After-tax cash flow' no arquivo CSV")

        # Extrai os valores de fluxo de caixa (ignora a primeira coluna que é o nome)
        cash_flows = []
        for value in cash_flow_row.iloc[1:]:
            if pd.notna(value) and str(value).strip():
                # Remove vírgulas e converte para float
                clean_value = str(value).replace(',', '').replace('"', '')
                try:
                    cash_flows.append(float(clean_value))
                except ValueError:
                    continue

        if len(cash_flows) == 0:
            raise ValueError("Nenhum valor de fluxo de caixa foi encontrado")

        # Calcula a TIR
        irr = self.calculate_irr(cash_flows)

        # Calcula o VPL com diferentes taxas para verificação
        vpl_tma = self.calculate_npv(cash_flows, self.tma)
        vpl_zero = self.calculate_npv(cash_flows, 0)  # VPL sem desconto (soma simples)
        vpl_irr = self.calculate_npv(cash_flows, irr)  # Deve ser ~0

        # Exibe os resultados
        print("\n" + "="*70)
        print(f"TAXA INTERNA DE RETORNO - CENÁRIO COM BATERIA")
        print("="*70)
        print(f"\nInvestimento Inicial: ${abs(cash_flows[0]):,.2f}")
        print(f"Período de análise: {len(cash_flows)-1} anos")
        print(f"\n--- RESULTADOS ---")
        print(f"Taxa Interna de Retorno (TIR): {irr*100:.2f}%")
        print(f"Taxa Mínima de Atratividade (TMA): {self.tma*100:.2f}%")
        print(f"\nVPL (taxa = 0%): ${vpl_zero:,.2f}")
        print(f"VPL (TMA = {self.tma*100:.2f}%): ${vpl_tma:,.2f}")
        print(f"VPL (TIR = {irr*100:.2f}%): ${vpl_irr:,.2f} (deve ser ~0)")

        # Análise de viabilidade
        print(f"\n--- ANÁLISE DE VIABILIDADE ---")
        if irr > self.tma:
            print(f"✓ Projeto VIÁVEL: TIR ({irr*100:.2f}%) > TMA ({self.tma*100:.2f}%)")
        else:
            print(f"✗ Projeto NÃO VIÁVEL: TIR ({irr*100:.2f}%) < TMA ({self.tma*100:.2f}%)")

        print("\n" + "="*70)

        # Exibe os fluxos de caixa por ano
        print("\nFluxo de Caixa Anual:")
        print("-"*70)
        for i, fc in enumerate(cash_flows):
            if i == 0:
                print(f"Ano {i:2d} (Investimento Inicial): ${fc:>12,.2f}")
            else:
                print(f"Ano {i:2d}: ${fc:>12,.2f}")
        print("-"*70)
        print(f"Soma dos fluxos de caixa: ${sum(cash_flows):,.2f}")
        print("-"*70 + "\n")

        return {
            'irr': irr,
            'tma': self.tma,
            'vpl_tma': vpl_tma,
            'vpl_zero': vpl_zero,
            'cash_flows': cash_flows,
            'viable': irr > self.tma
        }

    def calculate_npv(self, cash_flows, rate):
        """
        Calcula o Valor Presente Líquido (VPL).

        VPL = sum(FC_t / (1 + rate)^t) para t = 0, 1, 2, ..., n

        Note: O investimento inicial (t=0) já está incluído como valor negativo
        no primeiro elemento de cash_flows.

        Args:
            cash_flows: Lista com os fluxos de caixa (primeiro valor é o investimento inicial, negativo)
            rate: Taxa de desconto (decimal, ex: 0.10 para 10%)

        Returns:
            float: O VPL calculado
        """
        npv = 0
        for t, cf in enumerate(cash_flows):
            npv += cf / ((1 + rate) ** t)
        return npv

    def calculate_irr(self, cash_flows):
        """
        Calcula a Taxa Interna de Retorno usando o método de Brent.

        A TIR é a taxa que faz VPL = 0.

        Args:
            cash_flows: Lista com os fluxos de caixa, onde o primeiro valor é o investimento inicial (negativo)

        Returns:
            float: A TIR como decimal (ex: 0.15 para 15%)
        """
        def npv_func(rate):
            """Calcula o VPL para uma dada taxa"""
            return sum(cf / (1 + rate)**t for t, cf in enumerate(cash_flows))

        try:
            # Usa o método de Brent para encontrar a raiz (mais robusto que Newton)
            # Procura a TIR entre -50% e 100%
            irr = brentq(npv_func, -0.5, 1.0)
            return irr
        except ValueError:
            # Se não encontrar no intervalo, tenta um intervalo maior
            try:
                irr = brentq(npv_func, -0.99, 10.0)
                return irr
            except:
                # Último recurso: busca por força bruta
                best_rate = 0
                best_npv = float('inf')
                for rate in np.linspace(-0.5, 2.0, 10000):
                    current_npv = abs(npv_func(rate))
                    if current_npv < best_npv:
                        best_npv = current_npv
                        best_rate = rate
                return best_rate
