import urllib.parse
from yaml import load, Loader

class Settings:

    _instance = None
    
    VERSION: str = '0.1.0'
    
    def __load_all_settings__(self) -> None:
        data = load(open('settings.yml', 'r').read(), Loader=Loader)
        self.dataset_used: str = data.get('dataset_used')
        self.dataset_directory: str = data.get('dataset_directory')
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
            cls._instance.__load_all_settings__()
        return cls._instance
    