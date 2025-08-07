from logger import Log
import pandas as pd
from models import Settings
import os


class DataCollector:
    
    def __init__(self):
        self.log: Log = Log.get_logger()
        self.settings: Settings = Settings.get_instance()
    
    def get_remote_data(self) -> pd.DataFrame:
        self.log.info(f"Gathering DataSet from database. DATABASE DATASET NAME - {self.settings.dataset_used}")
        dataset_files: tuple = self.__get_files_used()
        return self.__get_dataset_from_files(dataset_files)
        
    def __get_files_used(self) -> list:
        files = os.listdir('./data')
        files_found: tuple = tuple(filter(lambda file: file.startswith(self.settings.dataset_used) , files))
        return files_found
    
    def __get_dataset_from_files(self, dataset_files: tuple) -> tuple:
        players_dataset_files = tuple(filter(lambda file: file.endswith('PLAYERS.csv'), dataset_files))
        players_datasets = pd.Series(map(lambda file: pd.read_csv(f'{self.settings.dataset_directory}/{file}'), players_dataset_files), tuple(f'player_dataset_{file.split('-')[1].split('_')[0]}_{file.split('-')[1].split('_')[1]}' for file in players_dataset_files))
        return players_datasets

    def get_datasets(self, players_dataset_files: tuple) -> pd.Series:
        players_datasets = pd.Series(map(lambda file: pd.read_csv(file), players_dataset_files), tuple(f'player_dataset_{file.split('/')[-1].split('_')[2]}_{file.split('/')[-1].split('_')[3].split('.')[0]}' for file in players_dataset_files))
        return players_datasets
    
    def remove_all_datasets_files(self) -> None:
        self.log.info('Removing all datasets files')
        files = os.listdir('./temp/datasets')
        for file in files:
            os.remove(f'./temp/datasets/{file}')
        self.log.info('All datasets files removed')
    