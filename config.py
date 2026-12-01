#Loads the .env file and makes the variables availible to the rest of the app, while also being a safety check 
import os                   
from dotenv import load_dotenv

load_dotenv()                                           #Reads all the lines 

DATABASE_URL = os.getenv("DATABASE_URL")                #Checks for URL enviornment variable 
BOOKS_API_KEY = os.getenv("BOOKS_API_KEY")              #Checks for API Key enviornment variable 
FRED_API_KEY = os.getenv("FRED_API_KEY")                #Checks for FRED Key, but app will still start without it

if not DATABASE_URL: 
    raise ValueError("ERROR: DATABASE_URL missing from the .env file")  #Crash if the URL is missing 
if not BOOKS_API_KEY:
    raise ValueError("ERROR: BOOKS_API_KEY missing from the .env file ")    #Crash if the API Key is Missing