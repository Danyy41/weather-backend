

\# Weather Backend API



A RESTful weather backend developed for the PM Accelerator

AI Engineer Internship Technical Assessment.



The application retrieves weather forecasts, validates user

inputs, stores weather records in a persistent database,

and supports data export and external API integrations.



\## Features



\- City search and geographic coordinate resolution

\- Current weather information

\- Date-range weather forecasts

\- Location and date validation

\- Persistent SQLite database

\- Full CRUD operations

\- Nearby places through the Wikipedia API

\- JSON and CSV data export

\- Automated testing and error handling

\- Interactive Swagger API documentation



\## Technology Stack



\- Python 3.11

\- FastAPI

\- Uvicorn

\- SQLAlchemy

\- SQLite

\- HTTPX

\- Open-Meteo API

\- Wikipedia API

\- Pytest



\## Architecture



The backend follows a modular architecture that separates

API endpoints, external integrations, database models,

and automated tests.



```text

weather-backend/

├── app/

│   ├── main.py

│   ├── geocoding.py

│   ├── weather.py

│   ├── forecast.py

│   ├── database.py

│   ├── models.py

│   └── places.py

├── tests/

│   ├── test\_api.py

│   ├── test\_crud.py

│   ├── test\_external\_apis.py

│   └── test\_errors.py

├── requirements.txt

├── .gitignore

└── README.md

```



\## Installation



Create a virtual environment:



```bash

python -m venv .venv

```



Activate it on Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



Install dependencies:



```bash

python -m pip install -r requirements.txt

```



Initialize the database:



```bash

python -c "from app.database import Base, engine; import app.models; Base.metadata.create\_all(bind=engine)"

```



Start the application:



```bash

python -m uvicorn app.main:app --reload

```



Open the interactive API documentation:



http://127.0.0.1:8000/docs



\## API Endpoints



| Method | Endpoint | Description |

|--------|----------|-------------|

| GET | / | Application status |

| GET | /health | Health check |

| GET | /location | Search for a city |

| GET | /weather/current | Current weather |

| GET | /weather/forecast | Date-range forecast |

| POST | /records | Create weather record |

| GET | /records | Retrieve saved records |

| PUT | /records/{record\_id} | Update record |

| DELETE | /records/{record\_id} | Delete record |

| GET | /location/places | Find nearby places |

| GET | /records/export/json | Export JSON |

| GET | /records/export/csv | Export CSV |



\## Database



SQLite is used for persistent storage, with SQLAlchemy

providing database access and object-relational mapping.



Each weather record contains location information,

geographic coordinates, requested dates, and forecast data.



\## Testing



Run the automated test suite:



```bash

python -m pytest tests -v

```



The suite contains 21 tests covering:



| Category | Tests |

|----------|-------|

| Basic API functionality | 4 |

| CRUD and database operations | 3 |

| External API behavior | 4 |

| Data export | 4 |

| Error handling | 6 |

| Total | 21 |



Database tests use temporary SQLite databases.

External API responses are simulated during automated

testing to reduce dependency on network availability.



\## External Data Sources



\- Open-Meteo: https://open-meteo.com/

\- Wikipedia: https://www.wikipedia.org/



No API keys are required for the implemented integrations.



\## Limitations



\- Forecast availability depends on Open-Meteo.

\- External services may impose access or rate limits.

\- The application is intended for local demonstration.

\- Authentication is outside the current project scope.



\## Author



Dany



GitHub: https://github.com/Danyy41



Developed for the PM Accelerator Technical Assessment.



