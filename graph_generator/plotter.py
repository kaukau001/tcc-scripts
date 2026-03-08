import matplotlib.pyplot as plt
import os
import re

class GraphPlotter:
    def __init__(self, figsize=(10, 6.5)):
        self.figsize = figsize
        self.fig = None
        self.ax = None
        self.lines = []
        self.data = None
        self.x_column = None
        self.map_legend_to_line = {}
        self.map_origline_to_legend = {}

    def plot(self, data, x_column, y_columns, title, x_label, y_label, custom_labels=None, output_file=None):
        self.fig, self.ax = plt.subplots(figsize=self.figsize)
        self.data = data
        self.x_column = x_column
        self.lines = []

        # style cycles to improve accessibility (different linestyles and markers)
        linestyles = ['-', '--', '-.', ':']
        markers = ['o', 's', '^', 'D', 'v', 'P', 'X', '*']

        # Plot all columns with the same unit
        for idx, col in enumerate(y_columns):
            if col in data.columns:
                # determine label: custom label if provided, otherwise original column name
                label = None
                if custom_labels is not None and idx < len(custom_labels):
                    label = custom_labels[idx]
                else:
                    label = col

                ls = linestyles[idx % len(linestyles)]
                mk = markers[idx % len(markers)]

                # Plot with both line and markers to aid visual discrimination
                line, = self.ax.plot(data[x_column], data[col], label=label, linestyle=ls, marker=mk, markersize=4)
                self.lines.append(line)
            else:
                print(f"Aviso: Coluna '{col}' não encontrada nos dados.")

        # Common settings
        self.ax.set_title(title)
        self.ax.set_xlabel(x_label)
        self.ax.set_ylabel(y_label)
        self.ax.grid(True)

        # X limits - fixo de 0 a 23 horas
        self.ax.set_xlim(0, 23)
        self.ax.set_xticks(range(24))

        # Y limits initial update
        self._update_ylim()

        # Legend
        self._setup_legend()

        plt.tight_layout()

        if output_file:
            self._save(output_file)
        else:
            self._show()

    def _update_ylim(self):
        current_y_max = float('-inf')
        current_y_min = float('inf')
        any_visible = False

        for line in self.lines:
            if line.get_visible():
                y_data = line.get_ydata()
                if len(y_data) > 0:
                    # ensure numpy arrays are comparable
                    try:
                        y_max = float(y_data.max())
                        y_min = float(y_data.min())
                    except Exception:
                        # fallback to Python max/min
                        y_max = max(y_data)
                        y_min = min(y_data)

                    current_y_max = max(current_y_max, y_max)
                    current_y_min = min(current_y_min, y_min)
                    any_visible = True

        if any_visible:
            y_range = current_y_max - current_y_min
            if y_range == 0:
                y_range = 1.0
            margin = y_range * 0.30
            bottom_margin = y_range * 0.05
            self.ax.set_ylim(bottom=current_y_min - bottom_margin, top=current_y_max + margin)

    def _setup_legend(self):
        labels = [l.get_label() for l in self.lines]
        leg = self.ax.legend(self.lines, labels, fancybox=True, shadow=True)
        leg.set_zorder(100)

        self.map_legend_to_line = {}
        self.map_origline_to_legend = {}

        for legline, legtext, origline in zip(leg.get_lines(), leg.get_texts(), self.lines):
            legline.set_picker(10)
            legtext.set_picker(10)
            self.map_legend_to_line[legline] = origline
            self.map_legend_to_line[legtext] = origline
            self.map_origline_to_legend[origline] = (legline, legtext)

        self.fig.canvas.mpl_connect('pick_event', self._on_pick)

    def _on_pick(self, event):
        artist = event.artist
        if artist not in self.map_legend_to_line:
            return

        origline = self.map_legend_to_line[artist]
        vis = not origline.get_visible()
        origline.set_visible(vis)

        if origline in self.map_origline_to_legend:
            legline, legtext = self.map_origline_to_legend[origline]
            alpha = 1.0 if vis else 0.2
            legline.set_alpha(alpha)
            legtext.set_alpha(alpha)

        print(f"Alterando visibilidade de: {origline.get_label()} para {vis}")
        self._update_ylim()
        self.fig.canvas.draw()

    def _save(self, output_file):
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        plt.savefig(output_file)
        print(f"Gráfico salvo em {output_file}")
        plt.close()

    def _show(self):
        try:
            manager = plt.get_current_fig_manager()
            if hasattr(manager, 'window') and hasattr(manager.window, 'winfo_screenwidth'):
                window = manager.window
                screen_width = window.winfo_screenwidth()
                screen_height = window.winfo_screenheight()
                fig_width, fig_height = self.fig.get_size_inches() * self.fig.get_dpi()
                x = int((screen_width - fig_width) / 2)
                y = int((screen_height - fig_height) / 2)
                window.geometry(f"+{x}+{y}")
        except Exception:
            pass
        print("Dica: Clique nos itens da legenda para ocultar/mostrar as linhas.")
        plt.show()
        plt.close()
