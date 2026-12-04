"""Run the funnel query against a local CSV."""
import csv
import sqlite3
from pathlib import Path


def analyze(source):
    with sqlite3.connect(":memory:") as db:
        db.execute("""CREATE TABLE events (
            session_id INTEGER, device TEXT, event_time TEXT, event_name TEXT)""")
        with source.open(newline="", encoding="utf-8") as input_file:
            db.executemany("INSERT INTO events VALUES (?, ?, ?, ?)", (
                (row["session_id"], row["device"], row["event_time"], row["event_name"])
                for row in csv.DictReader(input_file)
            ))
        db.execute("CREATE INDEX event_step ON events(session_id, device, event_name, event_time)")
        result = db.execute(Path(__file__).with_name("sql").joinpath("funnel.sql").read_text())
        return [column[0] for column in result.description], result.fetchall()


if __name__ == "__main__":
    columns, rows = analyze(Path("events.csv"))
    with Path("funnel.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(columns)
        writer.writerows(rows)
