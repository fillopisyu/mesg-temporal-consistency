"""Loglama sistemi"""

import sys
from pathlib import Path
from loguru import logger
from typing import Optional


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = "logs/mesg.log",
    rotation: str = "1 day",
    retention: str = "7 days",
    format_string: Optional[str] = None
) -> logger:
    """
    Loguru tabanlı loglama sistemi kur
    
    Args:
        level: Log seviyesi (DEBUG, INFO, WARNING, ERROR)
        log_file: Log dosyası yolu
        rotation: Log rotasyon periyodu
        retention: Log saklama süresi
        format_string: Özel format string
        
    Returns:
        Konfigüre edilmiş logger
    """
    # Varsayılan logger'ı kaldır
    logger.remove()
    
    # Format
    if format_string is None:
        format_string = (
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        )
    
    # Console handler
    logger.add(
        sys.stderr,
        format=format_string,
        level=level,
        colorize=True
    )
    
    # File handler
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.add(
            log_file,
            format=format_string,
            level=level,
            rotation=rotation,
            retention=retention,
            compression="zip",
            encoding="utf-8"
        )
    
    logger.info(f"Loglama sistemi başlatıldı (seviye: {level})")
    return logger


def get_logger(name: Optional[str] = None) -> logger:
    """
    Belirli bir modül için logger al
    
    Args:
        name: Modül adı (opsiyonel)
        
    Returns:
        Logger instance
    """
    if name:
        return logger.bind(name=name)
    return logger










