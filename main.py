from models import Settings
from services import DataCollector, DataAnalysis, ReportGenerator
from textual.app import App
import sys

if __name__ == '__main__':
    settings: Settings = Settings.get_instance()
    data_collector_service: DataCollector = DataCollector()
    data_analysis_service: DataAnalysis = DataAnalysis()
    report_generator_service: ReportGenerator = ReportGenerator()
    players_data = data_collector_service.get_remote_data()
    new_player_datasets_file = data_analysis_service.analyze_data(players_data)
    del players_data
    players_dataset = data_collector_service.get_datasets(new_player_datasets_file)
    report_generator_service.generate_reports(players_dataset)
    data_collector_service.remove_all_datasets_files()
    