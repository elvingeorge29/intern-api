#Shared Room for all the tests to run
import os
import pytest
import requests
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

os.environ["BOOKS_API_KEY"] = "test_api_key_123"                #Set the test environment API Key before importing the app
os.environ["DATABASE_URL"] = "postgresql+psycopg2://booksuser:bookspass@localhost:5432/booksdb_test" #Set the test Environment URL before importing the app 

from main import app                        #Import the App 
from database import Base, get_db           #Import the Database

TEST_DB_URL = os.environ["DATABASE_URL"]    #Safely check; makes sure that tests are pointing at the correlating databases
if not TEST_DB_URL.endswith("_test"):       #If it doesn't pass the test, raise error to stop proceeding
    raise RuntimeError("ERROR: Tests must only run against a database ending in '_test'")

test_engine = create_engine(TEST_DB_URL)    #Create the test engine
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture(scope="session")
def setup_database():
    Base.metadata.drop_all(bind=test_engine)    #Create the tables in the test DB
    Base.metadata.create_all(bind=test_engine)  #Recreates the empty books table in the DB; clean empty table for use
    yield
    Base.metadata.drop_all(bind=test_engine)    #Drop tables after all tests are done (optional cleanup)

@pytest.fixture
def clean_db():                                                     #The name/label for this database
    with test_engine.connect() as conn:                             #Before every single test, empty the table
        conn.execute(Base.metadata.tables["books"].delete())        #Run SQL Delete for books table so next test starts with a blank slate
        conn.execute(Base.metadata.tables["daily_weather"].delete())
        conn.execute(Base.metadata.tables["commodity_prices"].delete())
        conn.commit()                                               #Commit the transaction so the deletion isn't rolled back
    yield

@pytest.fixture
def client():                       #Name of this setup is Client 
    def override_get_db():          #Override the get_db dependency so the app uses the TEST database
        db = TestingSessionLocal()  #Opens connection to the test database 
        try:
            yield db                #Let the database go through for testing 
        finally:                    #Continue on the next line 
            db.close()              #Close the database connection
    
    app.dependency_overrides[get_db] = override_get_db  #When endpoint asks for connection, ignore get_db and use override_get_db
    
    with TestClient(app) as c:      #Give the test the client
        yield c                     #Hand the fake browser to the test
    
    app.dependency_overrides.clear()    #Clear the overrides after the test

@pytest.fixture                                     #Fixture = reusable setup tool
def api_key_headers():                              #Defines the fixture 
    return {"X-API-Key": "test_api_key_123"}        #Returns the headers needed to pass the API Key Check


@pytest.fixture                                                 #Fixture = reusable setup tool 
def created_book(client, api_key_headers):                      #Defines the new fixture while also referencing previous fixtures (client, api_headers)
    response = client.post(                                     #Uses the fake test client to send a POST Request to API 
        "/books",                                               #URL path for the end point
        json = {"title": "Test Book", "author": "Test Author"}, #Body section for the POST endpoint, data to save 
        headers = api_key_headers                               #Passes in the dictionary from the first fixture
    )
    return response.json()                                      #Returns the server's JSON response

class MockResponse:
    def __init__(self, json_data, status_code, url="", headers=None):         #Runs when creating a new MockResponse
        self.json_data = json_data                              #Save fake data so .json() can return 
        self.status_code = status_code                          #Save the status code so raise_for_status can check it 
        self.text = "Mock error text"                           #Fake error text for errors
        self.url = url                                          #Save URL
        self.headers = headers or {}                            #Save Headers 

    def json(self):                         #Mimics .json() method 
        return self.json_data               #Returns saved fake data 

    def raise_for_status(self):             #Mimics the real raise method
        if self.status_code >= 400:         #Returns the fake data saved 
            error = requests.exceptions.HTTPError(f"{self.status_code} Error")
            error.response = self           #Attach error to the response 
            raise error                     #Throw error message 

@pytest.fixture                 
def db():
    db = TestingSessionLocal()          #Open session to test database 
    try: 
        yield db                        #Hand the session to the test 
    finally:
        db.close()                  

@pytest.fixture(autouse=True)
def no_real_requests(monkeypatch):      
    def mock_get(*args, **kwargs):      #Create a fake version of requests.get
        pytest.fail("Test tried to make a real network request!")       #If a test calls, fail the test 
    monkeypatch.setattr(requests, "get", mock_get)      #Replace the real requests with the fake one

@pytest.fixture(autouse=True)
def no_real_db_sessions(monkeypatch):       
    def mock_session():                 #Create a fake version of session local 
        pytest.fail("Test tried to open a real database session!")      #If a test calls, fail the test 
    monkeypatch.setattr("etl.weather.SessionLocal", mock_session)
    monkeypatch.setattr("etl.fred.SessionLocal", mock_session)

@pytest.fixture(autouse=True)
def no_real_sleep(monkeypatch):     #Prevents tests from sleeping and records delays to verify
    recorded_delays = []
    def mock_sleep(seconds):
        recorded_delays.append(seconds)
    monkeypatch.setattr("time.sleep", mock_sleep)
    return recorded_delays