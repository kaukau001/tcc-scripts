import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from  graph_generator.plotter import  GraphPlotter
from graph_generator.use_cases.solar_default import SolarDefaultUseCase
from graph_generator.use_cases.solar_battery import SolarBatteryUseCase
from tir.use_cases.irr_default import IrrDefaultUseCase
from tir.use_cases.irr_battery import IrrBatteryUseCase


class UseCaseSelector:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("TCC Scripts")
        self.window.geometry("500x450")
        self.window.resizable(False, False)

        # Centraliza a janela na tela
        self._center_window()

        # Configura o protocolo de fechamento da janela
        self.window.protocol("WM_DELETE_WINDOW", self._on_closing)

        # Dicionário de use cases disponíveis
        self.use_cases = {
            "Solar Default": SolarDefaultUseCase,
            "Solar Battery": SolarBatteryUseCase,
            "TIR - Cenário Padrão": IrrDefaultUseCase,
            "TIR - Cenário com Bateria": IrrBatteryUseCase,
        }

        # Use cases que são de TIR (para mostrar/ocultar campo TMA)
        self.tir_use_cases = ["TIR - Cenário Padrão", "TIR - Cenário com Bateria"]

        # Variável para armazenar a unidade selecionada
        self.selected_unit = tk.StringVar(value="kWh")

        # Variável para armazenar a TMA
        self.tma_value = tk.StringVar(value="10.0")

        self._create_widgets()

    def _center_window(self):
        """Centraliza a janela na tela"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')

    def _create_widgets(self):
        """Cria os widgets da interface"""
        # Frame principal
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        title_label = ttk.Label(
            main_frame,
            text="Sistema de Geração de Gráficos",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=(0, 10))

        # Subtítulo
        subtitle_label = ttk.Label(
            main_frame,
            text="Selecione o cenário que deseja visualizar:",
            font=("Arial", 10)
        )
        subtitle_label.pack(pady=(0, 20))

        # Frame para a lista de use cases
        listbox_frame = ttk.Frame(main_frame)
        listbox_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        # Scrollbar
        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Listbox com os use cases
        self.listbox = tk.Listbox(
            listbox_frame,
            yscrollcommand=scrollbar.set,
            font=("Arial", 11),
            height=6,
            selectmode=tk.SINGLE
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)

        # Adiciona os use cases na listbox
        for use_case_name in self.use_cases.keys():
            self.listbox.insert(tk.END, use_case_name)

        # Seleciona o primeiro item por padrão
        self.listbox.selection_set(0)

        # Evento de duplo clique
        self.listbox.bind('<Double-Button-1>', lambda e: self._run_selected_use_case())

        # Evento de seleção para mostrar/ocultar campos
        self.listbox.bind('<<ListboxSelect>>', self._on_selection_change)

        # Frame para seleção de unidade
        unit_frame = ttk.LabelFrame(main_frame, text="Unidade de Medida", padding="10")
        unit_frame.pack(fill=tk.X, pady=(0, 10))

        # Radio buttons para selecionar a unidade
        kwh_radio = ttk.Radiobutton(
            unit_frame,
            text="kWh (Energia)",
            variable=self.selected_unit,
            value="kWh"
        )
        kwh_radio.pack(side=tk.LEFT, padx=20)

        kw_radio = ttk.Radiobutton(
            unit_frame,
            text="kW (Potência)",
            variable=self.selected_unit,
            value="kW"
        )
        kw_radio.pack(side=tk.LEFT, padx=20)

        # Frame para TMA (Taxa Mínima de Atratividade)
        self.tma_frame = ttk.LabelFrame(main_frame, text="Taxa Mínima de Atratividade (TMA)", padding="10")
        self.tma_frame.pack(fill=tk.X, pady=(0, 10))

        tma_label = ttk.Label(
            self.tma_frame,
            text="TMA (%):",
            font=("Arial", 10)
        )
        tma_label.pack(side=tk.LEFT, padx=(0, 10))

        tma_entry = ttk.Entry(
            self.tma_frame,
            textvariable=self.tma_value,
            width=10,
            font=("Arial", 10)
        )
        tma_entry.pack(side=tk.LEFT)

        tma_info = ttk.Label(
            self.tma_frame,
            text="(ex: 10.0 para 10%)",
            font=("Arial", 9),
            foreground="gray"
        )
        tma_info.pack(side=tk.LEFT, padx=(10, 0))

        # Inicialmente oculta o frame TMA (será mostrado apenas para use cases de TIR)
        self.tma_frame.pack_forget()

        # Label de status
        self.status_label = ttk.Label(
            main_frame,
            text="",
            font=("Arial", 9),
            foreground="green"
        )
        self.status_label.pack(pady=(0, 10))

        # Frame para os botões
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)

        # Botão de executar
        self.run_button = ttk.Button(
            button_frame,
            text="Executar",
            command=self._run_selected_use_case
        )
        self.run_button.pack(side=tk.LEFT, expand=True, padx=(0, 5))

        # Botão de fechar
        close_button = ttk.Button(
            button_frame,
            text="Fechar",
            command=self._on_closing
        )
        close_button.pack(side=tk.RIGHT, expand=True, padx=(5, 0))

    def _on_selection_change(self, event):
        """Atualiza a interface quando a seleção muda"""
        selection = self.listbox.curselection()
        if not selection:
            return

        selected_index = selection[0]
        use_case_name = self.listbox.get(selected_index)

        # Mostra ou oculta o frame TMA baseado no use case selecionado
        if use_case_name in self.tir_use_cases:
            # Mostra o frame TMA
            self.tma_frame.pack(fill=tk.X, pady=(0, 10))
        else:
            # Oculta o frame TMA
            self.tma_frame.pack_forget()

    def _run_selected_use_case(self):
        """Executa o use case selecionado"""
        selection = self.listbox.curselection()

        if not selection:
            messagebox.showwarning(
                "Aviso",
                "Por favor, selecione um cenário para executar."
            )
            return

        # Obtém o nome do use case selecionado
        selected_index = selection[0]
        use_case_name = self.listbox.get(selected_index)

        # Obtém a unidade selecionada
        unit = self.selected_unit.get()

        # Obtém a TMA se for um use case de TIR
        tma = None
        if use_case_name in self.tir_use_cases:
            try:
                tma = float(self.tma_value.get()) / 100.0  # Converte de % para decimal
                if tma < 0 or tma > 1:
                    messagebox.showwarning(
                        "Aviso",
                        "A TMA deve estar entre 0% e 100%."
                    )
                    return
            except ValueError:
                messagebox.showwarning(
                    "Aviso",
                    "Por favor, insira um valor numérico válido para a TMA."
                )
                return

        # Atualiza o status
        self.status_label.config(text=f"Executando {use_case_name}...", foreground="blue")
        self.window.update()

        # Desabilita o botão durante a execução
        self.run_button.config(state="disabled")

        # Executa em uma thread separada para não travar a GUI
        def execute_use_case():
            try:
                print(f"\nExecutando use case: {use_case_name}")
                print(f"Unidade selecionada: {unit}")
                if tma is not None:
                    print(f"TMA: {tma*100:.2f}%")

                plotter = GraphPlotter()
                use_case_class = self.use_cases[use_case_name]
                use_case = use_case_class()

                # Passa a TMA se for um use case de TIR
                if tma is not None:
                    use_case.run(plotter, unit, tma=tma)
                else:
                    use_case.run(plotter, unit)

                # Atualiza o status após sucesso
                self.window.after(0, lambda: self.status_label.config(
                    text=f"✓ {use_case_name} executado com sucesso!",
                    foreground="green"
                ))
                self.window.after(0, lambda: self.run_button.config(state="normal"))

            except Exception as e:
                err_str = str(e)
                print(f"Erro ao executar o use case '{use_case_name}': {err_str}")
                import traceback
                traceback.print_exc()

                # Atualiza o status após erro
                self.window.after(0, lambda: self.status_label.config(
                    text=f"✗ Erro ao executar {use_case_name}",
                    foreground="red"
                ))
                self.window.after(0, lambda: self.run_button.config(state="normal"))
                # captura err_str no argumento default para evitar referência a variável fora do escopo
                self.window.after(0, lambda msg=err_str: messagebox.showerror(
                    "Erro",
                    f"Erro ao executar o use case:\n{msg}"
                ))

        # Inicia a thread
        thread = threading.Thread(target=execute_use_case, daemon=True)
        thread.start()

    def _on_closing(self):
        """Ação a ser executada ao fechar a janela"""
        if messagebox.askokcancel("Sair", "Você tem certeza que deseja sair?"):
            self.window.destroy()

    def run(self):
        """Inicia a interface gráfica"""
        self.window.mainloop()


def main():
    selector = UseCaseSelector()
    selector.run()


if __name__ == "__main__":
    main()
