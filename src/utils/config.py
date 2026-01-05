"""Konfigürasyon yönetimi"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()


class Config:
    """Global konfigürasyon yöneticisi"""
    
    _instance: Optional['Config'] = None
    _config: Dict[str, Any] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def load(self, config_path: str = "config.yaml") -> Dict[str, Any]:
        """YAML konfigürasyon dosyasını yükle"""
        config_file = Path(config_path)
        
        if not config_file.exists():
            raise FileNotFoundError(f"Konfigürasyon dosyası bulunamadı: {config_path}")
        
        with open(config_file, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
        
        # Çevre değişkenlerini ekle/override et
        self._override_with_env()
        
        return self._config
    
    def _override_with_env(self):
        """Çevre değişkenleriyle konfigürasyonu güncelle"""
        # OpenAI API Key
        if os.getenv("OPENAI_API_KEY"):
            if "llm" not in self._config:
                self._config["llm"] = {}
            self._config["llm"]["api_key"] = os.getenv("OPENAI_API_KEY")
        
        # Neo4j ayarları
        if os.getenv("NEO4J_URI"):
            if "graph" not in self._config:
                self._config["graph"] = {}
            if "neo4j" not in self._config["graph"]:
                self._config["graph"]["neo4j"] = {}
            self._config["graph"]["neo4j"]["uri"] = os.getenv("NEO4J_URI")
            self._config["graph"]["neo4j"]["user"] = os.getenv("NEO4J_USER", "neo4j")
            self._config["graph"]["neo4j"]["password"] = os.getenv("NEO4J_PASSWORD")
        
        # Loglama seviyesi
        if os.getenv("LOG_LEVEL"):
            if "logging" not in self._config:
                self._config["logging"] = {}
            self._config["logging"]["level"] = os.getenv("LOG_LEVEL")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Nested key erişimi (örn: 'llm.model')"""
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """Nested key güncelleme"""
        keys = key.split('.')
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    @property
    def all(self) -> Dict[str, Any]:
        """Tüm konfigürasyonu döndür"""
        return self._config


# Global instance
_config = Config()


def load_config(config_path: str = "config.yaml") -> Dict[str, Any]:
    """Konfigürasyon dosyasını yükle"""
    return _config.load(config_path)


def get_config() -> Config:
    """Global konfigürasyon instance'ını al"""
    return _config










