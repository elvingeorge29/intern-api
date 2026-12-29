import logging 
from pathlib import Path  

def setup_logging(name):
    base_dir = Path(__file__).resolve().parent    #Path of the folder with this file
    logs_dir = base_dir / "logs"                  #Build the logs folder path by the code 
    logs_dir.mkdir(exist_ok=True)                 #If the logs folder doesn't exist, create the folder

    logger = logging.getLogger()      #Root Logger Returned so child loggers inherit the handlers
    logger.setLevel(logging.INFO)     #Set Min level to INFO 

    log_file = logs_dir / f"{name}.log"   #Builds the directory path for target log file 

    for handler in logger.handlers[:]:    #Loop over a copy of handler lists 
        handler.close()                   #Closes the handler 
        logger.removeHandler(handler)     #Removes the handler from logger's handlers list 
      
    formatter = logging.Formatter(
      "%(asctime)s - %(levelname)s - %(name)s - %(message)s"  #Log Format: time, level, name, message
    )
    file_handler = logging.FileHandler(logs_dir / f"{name}.log")  #Where the logs are being written to
    file_handler.setLevel(logging.INFO)             #File Handler captures INFO 
    file_handler.setFormatter(formatter)            #Apply the formatter to the file handler
    
    console_handler = logging.StreamHandler()       #Print logs to the console 
    console_handler.setLevel(logging.INFO)          #Console handler captures INFO 
    console_handler.setFormatter(formatter)         #Apply the formatter to the console
    
    logger.addHandler(file_handler)           #Add the file handler to logger 
    logger.addHandler(console_handler)        #Add the console handler to logger 
    
    return logger