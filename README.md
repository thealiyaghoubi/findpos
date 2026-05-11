# FindPos — Scholarship Finder and Auto-Publishing Blog

FindPos is a backend-focused Django project for collecting, classifying, and publishing scholarship opportunities. It combines web scraping, custom spaCy NER, currency handling, and a Django REST API to turn raw scholarship text into structured blog posts.

The project was written during my bachelor’s degree and partly assisted by ChatGPT 3.5. So yes, some parts of the code may look like they passed the final exam with coffee and courage rather than clean architecture — but the idea is practical, and the pipeline is complete enough to be improved into a cleaner production system.

## Main Idea

Scholarship information is usually scattered across websites and written in inconsistent formats. FindPos collects raw scholarship data, extracts important entities from the text, classifies each opportunity, and publishes it automatically in a Django blog.

The bot is not a separate public user. It works as an admin-side automation that creates classified blog posts through the backend API.

## What the System Does

- Collects scholarship posts from multiple online scholarship sources.
- Stores raw scraped data in a database.
- Uses spaCy NER models to extract scholarship-related information.
- Detects entities such as university, degree level, field of study, country, organization, and funding amount.
- Converts extracted raw scholarship information into structured Django blog posts.
- Automatically publishes classified posts through a Django REST API endpoint.
- Supports blog search and filtering by scholarship attributes such as university, location, funding amount, field, degree, and currency.
- Supports currency conversion and currency-based search using stored exchange-rate factors. Currency rates can be updated through an external API, although the current API integration may require replacement.

## NER Component

The project uses custom Named Entity Recognition for scholarship-specific entities.

Custom entities include:

- `UNIVERSITY`
- `DEGREE`
- `FIELD`

The data collection process included approximately:

- 10k raw records collected from search-engine results
- 2k records collected from Twitter
- around 1.5k cleaned (in Spacy data format) and annotated records used for NER training

In the current scripts, the project uses:

- `final_model_5` for custom scholarship-specific entities such as university, degree, and field
- `final_model_6` for general entities such as organization, country/location, and money
Both model folders are not included in this repository. They can be downloaded from Google Drive: https://drive.google.com/drive/folders/1g1UxnnlQAr6PWDBly6lHHm8FDFGgQzmQ?usp=sharing

The training script saves the custom model to:

```text
final_model_5/
```

> Note: the current training script initializes a blank English spaCy pipeline and trains custom labels. If you want strict pretrained-model fine-tuning, replace `spacy.blank("en")` with a loaded pretrained spaCy model and then add/update the custom NER labels.

## Data Pipeline

```text
Scholarship websites
        ↓
Scraper scripts
        ↓
Raw data database
        ↓
spaCy NER processing
        ↓
Structured scholarship fields
        ↓
Django REST API auto-create endpoint
        ↓
Published blog post
```

## Main Data Sources

The scraping scripts currently target these sources:

- ScholarshipDB
- Scholarships Corner
- Scholars4Dev

Each scraper checks existing page links to avoid inserting duplicate records into the raw-data database.

## Extracted Post Fields

The automatic processing script builds a structured post object with fields such as:

```json
{
  "title": "Scholarship title or organization",
  "content": "Raw scholarship description",
  "university": "Detected university",
  "field": "Detected field of study",
  "money": "Detected funding amount",
  "currency": "Detected currency id",
  "status": true,
  "author": 1,
  "country": "Detected country id",
  "degree": ["Detected degree ids"],
  "reference": "Original scholarship link",
  "raw_data_id": "Raw database record id"
}
```

## Backend Blog


Relevant backend structure:

```text
findpos/
├── manage.py
├── db.sqlite3
├── findpos/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── blog/
    ├── admin.py
    ├── apps.py
    ├── filters.py
    ├── models.py
    ├── permissions.py
    ├── serializers.py
    ├── urls.py
    ├── views.py
    └── migrations/
```

The backend is built as a full blog system. The automated scholarship poster is only one part of the system and acts like an admin-side posting bot.

## Standalone Scripts

```text
currency.py              Updates currency conversion factors.
functions.py             Shared helpers for DB connection, NER extraction, currency detection, similarity matching, API login, and post creation.
ner_train_data.py        Manual annotation helper for creating NER training records.
process.py               Main processing script: reads raw data, runs NER, builds post payloads, and posts to Django API.
save_model.py            Trains and saves the custom spaCy NER model.
scholars4dev.py          Scraper for Scholars4Dev.
scholarshipdb.py         Scraper for ScholarshipDB.
scholarshipscorner.py    Scraper for Scholarships Corner.
main.py                  Main automation runner for the data pipeline. It runs the scholarship scrapers, then processes the collected raw data with the NER models and posts classified results to the Django blog.
```

## Database Assumptions

The automation scripts assume local MySQL databases.

Expected database names include:

```text
ner
raw_data
findpos
```

The raw-data database is expected to include source tables such as:

```text
scholarshipdb
scholarshipscorner
scholars4dev
```

The Django/blog database includes blog-related tables such as posts, currencies, countries, degrees, fields, and universities.

## API Workflow

The automation script follows this backend workflow:

1. Read unprocessed raw scholarship records from the raw-data tables.
2. Run NER over the scholarship text.
3. Normalize fields such as degree, country, money, and currency.
4. Login to the Django API using token authentication.
5. Send the structured post to the auto-create endpoint.
6. Mark the raw record as processed if the API returns success.

Current API endpoints used by the script:

```text
POST /api-token-auth/
POST /autocreate/
```

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install the main dependencies:

```bash
pip install django djangorestframework django-filter django-property-filter mysqlclient mysql-connector-python requests beautifulsoup4 spacy python-Levenshtein urllib3
```

If you use a pretrained spaCy model, install it separately, for example:

```bash
python -m spacy download en_core_web_sm
```

## Running the Django Backend

Go to the Django project directory:

```bash
cd findpos
```

Apply migrations:

```bash
python manage.py migrate
```

Create an admin user:

```bash
python manage.py createsuperuser
```

Run the backend server:

```bash
python manage.py runserver 8080
```

## Training the Custom NER Model

Prepare or annotate training records, then run:

```bash
python save_model.py
```

The trained model is saved as:

```text
final_model_5/
```

## Collecting Scholarship Data

Run the scraper scripts:

```bash
python scholarshipdb.py
python scholarshipscorner.py
python scholars4dev.py
```

These scripts collect raw scholarship text and save it into the `raw_data` database.

## Processing and Auto-Publishing Posts

After raw data is collected and the Django backend is running, run:

```bash
python process.py
```

This script loads the NER models, extracts scholarship attributes, creates structured post payloads, and sends them to the Django blog API.

## Updating Currency Factors

Run:

```bash
python currency.py
```

This updates currency conversion factors in the blog currency table using an external exchange-rate API.

## Search and Filtering

The blog backend supports searching/filtering scholarship posts by fields such as:

- university
- country/location
- funding amount
- currency
- degree level
- field of study

This allows users to search for scholarships based on practical conditions such as location, money, field, and preferred currency.


## Known Limitations

- The code was developed as a bachelor project, so some scripts are research/prototype style rather than production-clean.
- Several configuration values are currently hardcoded.
- Scrapers depend on the current HTML structure of external websites.
- The NER annotation process is manual and should be improved for larger datasets.
- Error handling and logging are basic.
- There is no formal test suite yet.

## Suggested Improvements

- Refactor configuration into environment variables.
- Add Docker Compose for Django, MySQL, and background workers.


## Project Status

This project is a working prototype of a scholarship discovery and auto-publishing system. It shows how a custom NER model can be connected with a real backend blog to classify and publish scholarship opportunities automatically.

The code is not fully production-clean, but the core idea is strong: collect raw scholarship text, extract structured information with NLP, and make scholarship search easier for users.
