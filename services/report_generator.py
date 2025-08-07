from logger import Log
from matplotlib import cm
import pandas as pd
from reportlab.pdfgen import canvas as pdf_gen
from reportlab.pdfgen.canvas import Canvas as Pdf
import matplotlib.pyplot as plt
from enums import PlayerColumnNamesEnum
from models import Settings
from plottable.cmap import normed_cmap
# from plottable.formatters import decimal_to_percent
from mplsoccer import PyPizza, add_image, FontManager, Radar, grid
from plottable.plots import bar
from uuid import uuid4
from plottable import Table, ColumnDefinition
import matplotlib
import os


class ReportGenerator:
    
    def __init__(self):
        self.log: Log = Log.get_logger()
        self.settings: Settings = Settings.get_instance()

    def generate_reports(self, players_datasets: pd.Series) -> None:
        self.log.info(f"Generating Reports.")
        tuple(self.generate_player_report(player_dataset_name, players_dataset) for player_dataset_name, players_dataset in players_datasets.items())
        self.log.info(f"Reports Generated. It can be located in: {"/".join([os.getcwd(),'reports'])}")
    
    def generate_player_report(self, player_dataset_file_name: str, player_datasets: pd.DataFrame) -> str:
        league_name: str = player_datasets[PlayerColumnNamesEnum.league.value][0]
        season: str = player_dataset_file_name.split('_')[-1]
        file_name: str = f'{player_dataset_file_name}_report.pdf'
        writer: Pdf = pdf_gen.Canvas(f'{"/".join([os.getcwd(), 'temp' ,'reports', file_name])}')
        self.__draw_separator_line(writer, 0, 810)
        self.__draw_header(writer, league_name, season)
        self.__draw_separator_line(writer, 0, 660)
        self.__draw_top_20_players(writer, player_datasets, player_dataset_file_name)
        self.__draw_separator_line(writer, 0, 190)
        writer.showPage() # End of first Page
        self.__draw_separator_line(writer, 0, 810)
        self.__draw_players_statistics_radar(writer, player_datasets, player_dataset_file_name)
        writer.save()
        return file_name

    def __draw_separator_line(self, writer: Pdf, x: int, y: int, quantity: int = 200, font: str = 'Times-Bold', font_size: int = 20) -> None:
        writer.setFont(font, font_size)
        writer.drawString(x, y, "_" * quantity)
        
    def __draw_header(self, writer: Pdf, league_name: str, season: str) -> None:
        logo_directory: str = '/'.join([os.getcwd(), 'assets', 'logos', f'{league_name.split('-')[1].lower()}_logo.png'])
        writer.setFont('Times-Bold', 22)
        writer.drawString(190, 790, f'Relatório de Jogadores') # 200[x] Largura e 800[y] Altura invertida: Posição
        writer.setFont('Times-Roman', 14)
        writer.drawString(205, 760, f'Liga: {league_name} - {season}')
        writer.drawImage(logo_directory, 225, 670, height=80, width=120, mask='auto')
    
    def __draw_basic_statistics(self, writer: Pdf, players_dataset: pd.DataFrame) -> None:
        best_strikers = players_dataset[players_dataset[PlayerColumnNamesEnum.goals.value] >= players_dataset[PlayerColumnNamesEnum.goals.value].max()][[PlayerColumnNamesEnum.name.value, PlayerColumnNamesEnum.goals.value]]
        best_supporters = players_dataset[players_dataset[PlayerColumnNamesEnum.assists.value] >= players_dataset[PlayerColumnNamesEnum.assists.value].max()][[PlayerColumnNamesEnum.name.value, PlayerColumnNamesEnum.assists.value]]
        player_with_most_kp = players_dataset[players_dataset[PlayerColumnNamesEnum.key_passes.value] >= players_dataset[PlayerColumnNamesEnum.key_passes.value].max()][[PlayerColumnNamesEnum.name.value, PlayerColumnNamesEnum.key_passes.value]]
        writer.setFont('Times-Bold', 14)
        writer.drawString(30, 645, 'Jogadores mais bem avaliados por estatisticas:')
        writer.setFont('Times-Roman', 12)
        writer.drawString(45, 625, f'Artilheiro: {" | ".join((f"{striker[0]} - Gols: {striker[1]} " for striker in best_strikers.values))}')
        writer.drawString(45, 605, f'Líder de assistências: {" | ".join((f"{best_supporter[0]} - Assistências: {best_supporter[1]} " for best_supporter in best_supporters.values))}')
        writer.drawString(45, 585, f'Mais passes chaves: {" | ".join((f"{player[0]} -  Passes Chaves: {player[1]} " for player in player_with_most_kp.values))}')
        
    def __draw_top_20_players(self, writer: Pdf, players_dataset: pd.DataFrame, player_dataset_file_name: str) -> None:        
        writer.setFont('Times-Bold', 14)
        writer.drawString(30, 645, 'Top 20 Jogadores com melhores participações ofensivas ')
        filtered_dataset = players_dataset[players_dataset[PlayerColumnNamesEnum.opi.value] >= players_dataset[PlayerColumnNamesEnum.opi.value].mean()]
        plot_name_file:str = self.__create_player_table_with_data(filtered_dataset, player_dataset_file_name, 20)
        writer.drawImage(f'{"/".join([os.getcwd(), "temp", "plots", plot_name_file])}', 0, 230, height=410, width=600, mask='auto')
        os.remove(f'{"/".join([os.getcwd(), "temp", "plots", plot_name_file])}')
        self.__mean_statistics(writer, players_dataset)
        
    def __create_player_table_with_data(self,  players_dataset: pd.DataFrame, player_dataset_file_name: str, max_data_length: int = 10) -> str:
        plot_name = 'plot_'+str(uuid4())+'_'+player_dataset_file_name.split('_')[2] + player_dataset_file_name.split('_')[3].split('.')[0]
        header_values: dict = {
            PlayerColumnNamesEnum.name.value: 'Jogador',
            PlayerColumnNamesEnum.team.value: 'Time',
            PlayerColumnNamesEnum.position.value: 'Posição',
            PlayerColumnNamesEnum.goals.value: 'Gols',
            PlayerColumnNamesEnum.np_goals.value: 'Gols S/P',
            PlayerColumnNamesEnum.expected_goals.value: 'Gols Esperados S/P', 
            PlayerColumnNamesEnum.assists.value: 'Assistências',
            PlayerColumnNamesEnum.expected_assist.value: 'Assistências Esperadas',
            PlayerColumnNamesEnum.key_passes.value: 'Passes Chaves',
            PlayerColumnNamesEnum.progressive_passes.value: 'Passes Progressivos',
            PlayerColumnNamesEnum.GCA.value: 'GCA',
            PlayerColumnNamesEnum.SCA.value: 'SCA', 
            PlayerColumnNamesEnum.opi.value: 'OPI',
            PlayerColumnNamesEnum.playing_time_percentage.value: 'Porcentagem de Tempo Jogado'
        }
        columns = [
                ColumnDefinition(PlayerColumnNamesEnum.name.value,
                                textprops={'ha': 'left'},
                                width=1.8,
                                title=header_values.get(PlayerColumnNamesEnum.name.value)),
                ColumnDefinition(PlayerColumnNamesEnum.team.value,
                                textprops={'ha': 'left'},
                                width=1,
                                title=header_values.get(PlayerColumnNamesEnum.team.value)),
                ColumnDefinition(PlayerColumnNamesEnum.position.value,
                                textprops={'ha': 'left'},
                                width=1,
                                title=header_values.get(PlayerColumnNamesEnum.position.value)),
                ColumnDefinition(PlayerColumnNamesEnum.goals.value,
                                textprops={'ha': 'center'},
                                width=1,
                                title=header_values.get(PlayerColumnNamesEnum.goals.value)),
                ColumnDefinition(PlayerColumnNamesEnum.np_goals.value,
                                textprops={'ha': 'center'},
                                width=1.3,
                                title=header_values.get(PlayerColumnNamesEnum.np_goals.value)),
                ColumnDefinition(PlayerColumnNamesEnum.expected_goals.value,
                                textprops={'ha': 'center'},
                                width=1.3,
                                title=header_values.get(PlayerColumnNamesEnum.expected_goals.value)),
                ColumnDefinition(PlayerColumnNamesEnum.assists.value,
                                textprops={'ha': 'center'},
                                width=1,
                                title=header_values.get(PlayerColumnNamesEnum.assists.value)),
                ColumnDefinition(PlayerColumnNamesEnum.expected_assist.value,
                                textprops={'ha': 'center'},
                                width=1.2,
                                title=header_values.get(PlayerColumnNamesEnum.expected_assist.value)),
                ColumnDefinition(PlayerColumnNamesEnum.key_passes.value,
                                textprops={'ha': 'center'},
                                width=1.2,
                                title=header_values.get(PlayerColumnNamesEnum.key_passes.value)),
                ColumnDefinition(PlayerColumnNamesEnum.progressive_passes.value,
                                textprops={'ha': 'center'},
                                width=1.2,
                                title=header_values.get(PlayerColumnNamesEnum.progressive_passes.value)),
                ColumnDefinition(PlayerColumnNamesEnum.GCA.value,
                                textprops={'ha': 'center'},
                                width=1,
                                title=header_values.get(PlayerColumnNamesEnum.GCA.value)),
                ColumnDefinition(PlayerColumnNamesEnum.SCA.value,
                                textprops={'ha': 'center'},
                                width=1,
                                title=header_values.get(PlayerColumnNamesEnum.SCA.value)),
                ColumnDefinition(PlayerColumnNamesEnum.opi.value,
                                textprops={'ha': 'center', "bbox": {"boxstyle": "circle", "pad": 0.35}},
                                
                                cmap=normed_cmap(players_dataset[PlayerColumnNamesEnum.opi.value],
                                                cmap=cm.get_cmap("PRGn"), num_stds=2.5),
                                width=1,
                                title=header_values.get(PlayerColumnNamesEnum.opi.value)),
                ColumnDefinition(PlayerColumnNamesEnum.playing_time_percentage.value,
                                width=2,
                                title=header_values.get(PlayerColumnNamesEnum.playing_time_percentage.value),
                                plot_fn=bar,
                                plot_kw={
                                        "cmap": cm.get_cmap("Greens"),
                                        "textprops": {"color": "black"},
                                        "plot_bg_bar": True,
                                        "annotate": True,
                                        "height": 2.9, 
                                        "lw": 1, 
                                        "formatter": lambda x: f"{int(round((x * 100), 0))}%",
                                    },),
                   ]
        matplotlib.use('Agg')
        fig, ax = plt.subplots(figsize=(38, 16))
        ax.axis('tight')
        ax.axis('off')
        plt.annotate("GCA: Chances de Gols Geradas - SCA: Chances de Chutes Geradas - OPI: Indice de Participação Ofensiva - S/P: Sem Penaltis", xy=(0, -1), fontsize=18, weight='bold')
        table:Table = Table(players_dataset[list(key for key in header_values.keys() if not key in [PlayerColumnNamesEnum.GCA90.value, PlayerColumnNamesEnum.SCA90.value, PlayerColumnNamesEnum.key_passes90.value])].sort_values(by=PlayerColumnNamesEnum.opi.value, ascending=False)[0:max_data_length],
                            index_col=PlayerColumnNamesEnum.name.value,
                            column_definitions=columns,
                            ax=ax,
                            textprops={'fontsize': 12, 'weight': 'bold'}).autoset_fontcolors(colnames=tuple(key for key in header_values.keys() if not key in [PlayerColumnNamesEnum.GCA90.value, PlayerColumnNamesEnum.SCA90.value, PlayerColumnNamesEnum.key_passes90.value]))
        
        tuple(table.rows[i].set_facecolor("#ffb3b3") if i % 2 == 0 else table.rows[i].set_facecolor("#d9d9d9") for i in range(len(table.rows)))
        
        plt.savefig("/".join((os.getcwd(), 'temp', 'plots', plot_name)), dpi=300, bbox_inches="tight")
        return f'{plot_name}.png'
    
    def __mean_statistics(self, writer: Pdf, players_dataset: pd.DataFrame) -> None:
        self.__draw_separator_line(writer, 45, 230, 45, font_size=10)
        writer.setFont('Times-Roman', 10)
        writer.drawString(45, 220, f'|Média de Indíce de Participação Ofensiva da Liga: {round(players_dataset[PlayerColumnNamesEnum.opi.value].mean(), 2)}')
        self.__draw_separator_line(writer, 45, 219, 45, font_size=10)
        writer.setFont('Times-Roman', 10)
        writer.drawString(45, 210, f'|Indíce de Participação Ofensiva elevado: {round(players_dataset[PlayerColumnNamesEnum.opi.value].mean() * 1.40, 2)}')
        self.__draw_separator_line(writer, 45, 208, 45, font_size=10)
        writer.setFont('Times-Roman', 10)
        writer.drawString(45, 200, f'|Indíce de Participação Ofensiva insuficiente: {round(players_dataset[PlayerColumnNamesEnum.opi.value].mean() * 0.40, 2)}')
        self.__draw_separator_line(writer, 45, 199, 45, font_size=10)
        writer.setFont('Times-Roman', 10)
        self.__draw_separator_line(writer, 300, 230, 45, font_size=10)
        writer.setFont('Times-Roman', 10)
        writer.drawString(300, 220, f'|Média de Passes Chave: {int(players_dataset[PlayerColumnNamesEnum.key_passes.value].mean())}')
        self.__draw_separator_line(writer, 300, 219, 45, font_size=10)
        writer.setFont('Times-Roman', 10)
        writer.drawString(300, 210, f'|Média de Chances de Gols Geradas: {int(players_dataset[PlayerColumnNamesEnum.GCA.value].mean())}')
        self.__draw_separator_line(writer, 300, 208, 45, font_size=10)
        writer.setFont('Times-Roman', 10)
        writer.drawString(300, 200, f'|Média de Chances de Chutes Geradas: {int(players_dataset[PlayerColumnNamesEnum.SCA.value].mean())}')
        self.__draw_separator_line(writer, 300, 199, 45, font_size=10)
    
    def __draw_players_statistics_radar(self, writer: Pdf, players_dataset: pd.DataFrame, player_dataset_file_name: str ) -> None:
        plot_name_file_1: str = self.__get_players_chart(players_dataset, player_dataset_file_name)
        plot_name_file_2: str = self.__get_players_chart(players_dataset, player_dataset_file_name, 0, 2, '#1A78CF', '#D135DB')
        writer.setFont('Times-Bold', 14)
        writer.drawString(120, 790, 'Comparação entre melhor jogador e segundo e terceiro melhor jogador.')
        writer.drawImage(f'{"/".join([os.getcwd(), "temp", "plots", plot_name_file_1])}', 0, 382, height=380, width=580, mask='auto')
        self.__draw_separator_line(writer, 0, 381)
        writer.drawImage(f'{"/".join([os.getcwd(), "temp", "plots", plot_name_file_2])}', 0, -1, height=380, width=580, mask='auto')
        # tuple(os.remove(f'{"/".join([os.getcwd(), "temp", "plots", plot_name_file])}') for plot_name_file in [plot_name_file_1, plot_name_file_2])
        
    def __get_players_chart(self, players_dataset: pd.DataFrame, player_dataset_file_name: str, first_player_index: int = 0, second_player_index: int = 1, first_color: str = '#1A78CF', second_color: str = '#FF9300') -> str:
        plot_name = 'plot_'+str(uuid4())+'_'+player_dataset_file_name.split('_')[2] + player_dataset_file_name.split('_')[3].split('.')[0]
        columns: dict = {
            PlayerColumnNamesEnum.goals.value: 'Gols',
            PlayerColumnNamesEnum.np_goals.value: 'Gols Sem Penalti',
            PlayerColumnNamesEnum.expected_goals.value: 'Gols Esperados Sem Penaltis', 
            PlayerColumnNamesEnum.shots.value : 'Finalizações',
            PlayerColumnNamesEnum.shot_precision.value : 'Precisão na Finalização',
            PlayerColumnNamesEnum.assists.value: 'Assistências',
            PlayerColumnNamesEnum.expected_assist.value: 'Assistências Esperadas',
            PlayerColumnNamesEnum.key_passes.value: 'Passes Chaves',
            PlayerColumnNamesEnum.key_passes90.value: 'Passes Chaves/90',
            PlayerColumnNamesEnum.GCA.value: 'GCA',
            PlayerColumnNamesEnum.GCA90.value: 'GCA/90',
            PlayerColumnNamesEnum.SCA.value: 'SCA', 
            PlayerColumnNamesEnum.SCA90.value: 'SCA/90',
            PlayerColumnNamesEnum.progressive_passes.value : 'Passes Progressivos',
            PlayerColumnNamesEnum.opi.value: 'OPI',
        }
        players_dataset = players_dataset[players_dataset[PlayerColumnNamesEnum.opi.value] >= players_dataset[PlayerColumnNamesEnum.opi.value].mean()].sort_values(by=PlayerColumnNamesEnum.opi.value, ascending=False)
        
        best_player_name = players_dataset[PlayerColumnNamesEnum.name.value].iloc[first_player_index]
        best_player_team = players_dataset[PlayerColumnNamesEnum.team.value].iloc[first_player_index]
        second_best_player_name = players_dataset[PlayerColumnNamesEnum.name.value].iloc[second_player_index]
        second_best_player_team = players_dataset[PlayerColumnNamesEnum.team.value].iloc[second_player_index]
        
        data_percentiles = players_dataset[columns.keys()].rank(pct=True) * 100
        best_player_percentiles = data_percentiles.iloc[first_player_index].round(1)
        second_best_player_percentiles = data_percentiles.iloc[second_player_index].round(1)

        common_range = len(columns.values())

        radar = Radar(
            params=list(columns.values()),
            min_range=[0]*common_range,
            max_range=[100]*common_range,
            lower_is_better=[],  # Nenhuma métrica onde menor é melhor
            round_int=[True]*common_range,
            num_rings=4,  # Número de anéis no radar
            ring_width=1,  # Largura dos anéis
            center_circle_radius=1  # Raio do círculo central
        )
        
        fig, axs = grid(figheight=14, grid_height=0.915, title_height=0.06, endnote_height=0.025,
                title_space=0, endnote_space=0, grid_key='radar', axis=False)
        
        radar.setup_axis(ax=axs['radar'])
        
        rings_inner = radar.draw_circles(ax=axs['radar'], facecolor='#737373', edgecolor='#fc5f5f', alpha=0.5)
        radar_output = radar.draw_radar_compare(
            best_player_percentiles.values, second_best_player_percentiles.values, ax=axs['radar'],
            kwargs_radar={'facecolor': first_color, 'alpha': 0.6},
            kwargs_compare={'facecolor': second_color, 'alpha': 0.6}
        )
        
        vertices1, vertices2 = radar_output[2], radar_output[3]
        axs['radar'].scatter(vertices1[:, 0], vertices1[:, 1],
                            c=first_color, edgecolors='#6d6c6d', marker='o', s=150, zorder=2)
        axs['radar'].scatter(vertices2[:, 0], vertices2[:, 1],
                            c=second_color, edgecolors='#6d6c6d', marker='o', s=150, zorder=2)

        axs['title'].text(0.01, 0.65, f'{best_player_name}', fontsize=25, color=first_color,
                        # fontproperties=font_bold.prop,
                        ha='left', va='center')
        axs['title'].text(0.01, 0.25, f'{best_player_team}', fontsize=20,
                        # fontproperties=font_normal.prop,
                        ha='left', va='center', color=first_color)
        axs['title'].text(0.99, 0.65, f'{second_best_player_name}', fontsize=25,
                        # fontproperties=font_bold.prop,
                        ha='right', va='center', color=second_color)
        axs['title'].text(0.99, 0.25, f'{second_best_player_team}', fontsize=20,
                        # fontproperties=font_normal.prop,
                        ha='right', va='center', color=second_color)
        
        radar.draw_param_labels(ax=axs['radar'], fontsize=15, color='#000000')
        
        plt.savefig("/".join((os.getcwd(), 'temp', 'plots', plot_name)), dpi=300, bbox_inches="tight")
        del players_dataset
        return f'{plot_name}.png'
    