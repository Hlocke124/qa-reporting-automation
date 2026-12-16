import argparse
import pymongo
import datetime
import pandas as pd
import csv
import re

# MongoDB connection
myclient = pymongo.MongoClient("mongodb://localhost:27017/")

# Database and collections
mydb = myclient["qa_database"]
coll1 = mydb["QA_Reports_1"]
coll2 = mydb["QA_Reports_2"]

# Command-line arguments
p = argparse.ArgumentParser(
    description="QA Reporting and Database Automation Tool"
)

p.add_argument("--files", "-f", dest="workFiles", nargs=2,
               help="Two Excel QA datasets to import")

p.add_argument("--verbose", action="store_true",
               help="Display query results in the terminal")

p.add_argument("--blocker", action="store_true",
               help="Find all blocker bugs")

p.add_argument("--user",
               help="Find reports associated with a specific user")

p.add_argument("--repeatable", action="store_true",
               help="Find repeatable blocker bugs")

p.add_argument("--builddate",
               help="Find reports for a specific build date")

p.add_argument("--reportedUsers", action="store_true",
               help="Find users without reports on a specified date")

p.add_argument("--view", choices=["coll1", "coll2"],
               help="View a database collection")

p.add_argument("--delete", action="store_true",
               help="Clear both database collections")

args = p.parse_args()


# Import Excel datasets into MongoDB
def importFiles():
    df1 = pd.read_excel(args.workFiles[0], dtype={"Test #": "Int64"})
    df2 = pd.read_excel(args.workFiles[1], dtype={"Test #": "Int64"})

    df1 = df1.astype(object).fillna("")
    df2 = df2.astype(object).fillna("")

    data1 = df1.to_dict(orient="records")
    data2 = df2.to_dict(orient="records")

    # Replace existing records
    coll1.delete_many({})
    coll2.delete_many({})

    if data1:
        coll1.insert_many(data1)

    if data2:
        coll2.insert_many(data2)

    print("Files imported successfully!")


# Query both MongoDB collections
def queryCollections(query, projection=None):
    if projection is None:
        projection = {"_id": 0}

    d1 = list(coll1.find(query, projection))
    d2 = list(coll2.find(query, projection))

    return d1 + d2


# Export results to a text file
def exportText(results, filename):
    with open(filename, "w", encoding="utf-8") as file:
        for x in results:
            file.write(str(x) + "\n")

    print(f"Exported {len(results)} results to {filename}")

    if args.verbose:
        for x in results:
            print(x)


# Convert user input into a datetime object
def parseDate(value):
    clean = value.strip()

    for dateFormat in ["%m/%d/%y", "%m/%d/%Y"]:
        try:
            return datetime.datetime.strptime(clean, dateFormat)
        except ValueError:
            continue

    p.error("Invalid date. Use MM/DD/YYYY or MM/DD/YY.")


# Find all blocker bugs
def blocker():
    q = {
        "Blocker?": {
            "$in": ["Yes", "yes", "y"]
        }
    }

    combined = queryCollections(q)

    exportText(combined, "Blocker.txt")


# Find reports associated with a specific user
def user():
    q = {
        "Test Owner": {
            "$regex": re.escape(args.user),
            "$options": "i"
        }
    }

    combined = queryCollections(q)

    fields = [
        "Test #",
        "Build #",
        "Category",
        "Test Case",
        "Expected Result",
        "Actual Result",
        "Repeatable?",
        "Blocker?",
        "Test Owner"
    ]

    # Export CSV report
    filename = f"{args.user}.csv"

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            restval="",
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(combined)

    print(f"Exported {len(combined)} results to {filename}")

    # Export text report
    exportText(combined, f"{args.user}.txt")


# Find repeatable blocker bugs
def repeatable():
    q = {
        "$and": [
            {"Blocker?": {"$in": ["Yes", "yes", "y"]}},
            {"Repeatable?": {"$in": ["Yes", "yes", "y"]}}
        ]
    }

    combined = queryCollections(q)

    exportText(combined, "Blocker_Repeatable.txt")


# Find reports for a specific build date
def builddate():
    date = parseDate(args.builddate)

    q = {"Build #": date}

    combined = queryCollections(q)

    exportText(combined, "Build_Date.txt")


# Find users without reports on a specific build date
def reportedUsers():
    date = parseDate(args.builddate)

    projection = {
        "_id": 0,
        "Test Owner": 1
    }

    # Retrieve all users
    findAllUsers = queryCollections({}, projection)

    # Retrieve users who reported on the specified date
    combined = queryCollections(
        {"Build #": date},
        projection
    )

    allUsers = {
        x["Test Owner"].strip()
        for x in findAllUsers
        if isinstance(x.get("Test Owner"), str)
        and x["Test Owner"].strip()
    }

    reported = {
        x["Test Owner"].strip()
        for x in combined
        if isinstance(x.get("Test Owner"), str)
        and x["Test Owner"].strip()
    }

    # Identify users without reports
    missingUsers = sorted(allUsers - reported)

    exportText(missingUsers, "Missing_Reports.txt")


# View database collections
def viewCollection():
    if args.view == "coll1":
        for x in coll1.find():
            print(x)

    elif args.view == "coll2":
        for x in coll2.find():
            print(x)


# Clear database collections
def deleteCollections():
    confirm = input(
        "Clear all records from both QA collections? (y/n): "
    )

    if confirm.lower().strip() == "y":
        coll1.delete_many({})
        coll2.delete_many({})

        print("Collections cleared successfully!")
    else:
        print("Operation cancelled.")


# Main program
def main():
    if args.reportedUsers and not args.builddate:
        p.error("--reportedUsers requires --builddate")

    if args.workFiles:
        importFiles()

    if args.view:
        viewCollection()

    if args.delete:
        deleteCollections()

    if args.blocker:
        blocker()

    if args.user:
        user()

    if args.repeatable:
        repeatable()

    if args.builddate:
        builddate()

    if args.reportedUsers:
        reportedUsers()


if __name__ == "__main__":
    main()