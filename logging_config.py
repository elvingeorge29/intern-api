import logging 
import os 

def setup_logging(name):
    os.makedirs("logs", exist_ok = True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
      "%(asctime)s - %(levelname)s - %(name)s - %(message)s"  
    )
    file_handler = logging.FileHandler(f"logs/{name}.log")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger