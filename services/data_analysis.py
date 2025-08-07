from logger import Log
from enums import PlayerColumnNamesEnum
import pandas as pd
from models import Settings
import os


class DataAnalysis:
    
    def __init__(self):
        self.log: Log = Log.get_logger()
        self.settings: Settings = Settings.get_instance()
    
    def analyze_data(self, players_datasets: pd.Series) -> tuple:
        self.log.info(f"Analyzing DataSets.")
        player_dataset_files = tuple(self.analyze_players(player_dataset_name, players_dataset) for player_dataset_name, players_dataset in players_datasets.items())
        return player_dataset_files
    
    def analyze_players(self, player_dataset_name: str, players_dataset: pd.DataFrame) -> list:
        self.log.info(f'Beginning Analysis of dataset: {player_dataset_name}')
        players_dataset: pd.DataFrame = self.__get_custom_statistics_value(players_dataset[players_dataset[PlayerColumnNamesEnum.position.value] != 'GK'])
        self.log.info(f'Analysis of dataset: {player_dataset_name} Ended Analysis')
        player_dataset_file_name: str = f'{player_dataset_name}.csv'
        dataset_file_directory = "/".join([os.getcwd(), 'temp', 'datasets', player_dataset_file_name])
        players_dataset.to_csv(dataset_file_directory)
        self.log.info(f'Analysis saved in: {dataset_file_directory}')
        return dataset_file_directory
        
    def __get_custom_statistics_value(self, players_dataset: pd.DataFrame) -> pd.DataFrame:
        self.log.info('Calculating OPI')
        players_dataset = players_dataset[players_dataset[PlayerColumnNamesEnum.position.value] != 'GK']
        players_dataset = players_dataset[players_dataset[PlayerColumnNamesEnum.playing_time.value] >= 900]
        total_matches = (len(players_dataset[PlayerColumnNamesEnum.team.value].unique()) - 1) * 2
        players_dataset = self.__get_opi_value(players_dataset, total_matches)
        players_dataset = self.__get_ocpi_value(players_dataset, total_matches)
        columns_used = list(column.value for column in PlayerColumnNamesEnum.__members__.values())
        return players_dataset[columns_used]
    
    # [NOTE]: OFFENSIVE PARTICIPATION INDEX
    def __get_opi_value(self, players_dataset: pd.DataFrame, total_matches: int) -> pd.DataFrame:
        players_dataset = self.__normalize_data_unnormalized(players_dataset, total_matches)
        first_part = (players_dataset[PlayerColumnNamesEnum.np_goals.value] * 2) + (players_dataset[PlayerColumnNamesEnum.assists.value] * 1.5) + (players_dataset[PlayerColumnNamesEnum.GCA.value] * 1.5) + (players_dataset[PlayerColumnNamesEnum.SCA.value] * 1.10) + (players_dataset[PlayerColumnNamesEnum.key_passes.value] * 1.25)
        second_part = (players_dataset[PlayerColumnNamesEnum.expected_goals.value] * 2) + (players_dataset[PlayerColumnNamesEnum.expected_assist.value] * 1.5) + (players_dataset[PlayerColumnNamesEnum.GCA90.value] * 1.25) + (players_dataset[PlayerColumnNamesEnum.SCA90.value] * 1.10) +  (players_dataset[PlayerColumnNamesEnum.key_passes90.value] * 1.25) 
        players_dataset[PlayerColumnNamesEnum.opi.value] = round((first_part + second_part) / total_matches, 2)
        return players_dataset

    # [NOTE]: OFFENSIVE PARTICIPATION INDEX
    def __get_ocpi_value(self, players_dataset: pd.DataFrame, total_matches: int) -> pd.DataFrame:
        players_dataset = self.__normalize_data_unnormalized(players_dataset, total_matches)
        first_part = (players_dataset[PlayerColumnNamesEnum.assists.value] * 2) + (players_dataset[PlayerColumnNamesEnum.GCA.value] * 1.5) + (players_dataset[PlayerColumnNamesEnum.SCA.value] * 1.25) + (players_dataset[PlayerColumnNamesEnum.key_passes.value] * 1.5)
        second_part = (players_dataset[PlayerColumnNamesEnum.expected_assist.value] * 1.5) + (players_dataset[PlayerColumnNamesEnum.GCA90.value] * 1.25) + (players_dataset[PlayerColumnNamesEnum.SCA90.value] * 1.10) +  (players_dataset[PlayerColumnNamesEnum.key_passes90.value] * 1.25) 
        players_dataset[PlayerColumnNamesEnum.ocpi.value] = round((first_part + second_part) / total_matches, 2)
        return players_dataset
    
    def __normalize_data_unnormalized(self, players_dataset, total_matches: int = None):
        players_dataset[PlayerColumnNamesEnum.key_passes90.value] = players_dataset[PlayerColumnNamesEnum.key_passes.value] / players_dataset[PlayerColumnNamesEnum.playing_time90.value]
        players_dataset[PlayerColumnNamesEnum.np_goals.value] = players_dataset[PlayerColumnNamesEnum.goals.value] - players_dataset[PlayerColumnNamesEnum.penalty_kicks_goals.value]
        if total_matches != None:
            players_dataset[PlayerColumnNamesEnum.playing_time_percentage.value] =  players_dataset[PlayerColumnNamesEnum.playing_time.value] / (total_matches * 90) 
        return players_dataset
