# QA Reporting & Database Automation

## Overview

A Python-based command-line application that automates software quality assurance reporting using MongoDB. The application imports Excel-based QA reports into two database collections and allows users to query, filter, and export results through command-line arguments.

Developed as part of COMP 467 – Multimedia System Design at California State University, Northridge (Fall 2026).

## Features

- Import Excel datasets into MongoDB collections.
- Retrieve all test reports associated with a specific user.
- Identify blocker bugs.
- Identify bugs that are both repeatable and blockers.
- Retrieve QA reports associated with a specific build date.
- Identify users without reports for a specified build date.
- Export query results to CSV and text files.
- View and clear database collections.
- Enable verbose output for debugging.

## Technologies Used

- Python
- MongoDB
- PyMongo
- Pandas
- Argparse
- CSV
- OpenPyXL

## Installation

1. Install Python and MongoDB.
2. Clone the repository.
3. Install the required Python dependencies using `pip install -r requirements.txt`.
4. Start the local MongoDB server on port 27017.

## Usage

### Import QA datasets

`python qa_reporting.py --files dataset1.xlsx dataset2.xlsx`

### Find all blocker bugs

`python qa_reporting.py --blocker`

### Find reports associated with a specific user

`python qa_reporting.py --user "Sample User"`

### Find repeatable blocker bugs

`python qa_reporting.py --repeatable`

### Find reports for a specific build date

`python qa_reporting.py --builddate "3/12/2024"`

### Identify users without reports for a specific build date

`python qa_reporting.py --builddate "3/18/2024" --reportedUsers`

### Enable verbose output

`python qa_reporting.py --blocker --verbose`

### View database collections

`python qa_reporting.py --view coll1`

## Output Files

| File | Description |
|---|---|
| Blocker.txt | All blocker bugs |
| Blocker_Repeatable.txt | Repeatable blocker bugs |
| Build_Date.txt | Reports matching a specified build date |
| Reported_Users.txt | Users without reports for a specified build date |
| Username.csv | User-specific QA reports |
| Username.txt | User-specific QA reports in text format |

## Learning Outcomes

- NoSQL database management
- Command-line application development
- Automated report generation
- Data ingestion and processing
- MongoDB query operations
- File handling and data exports

## Author

Henry Locke

California State University, Northridge – Computer Science
