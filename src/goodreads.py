import csv
import datetime
import logging as log

"""
Converts a Goodreads library export (CSV) into the list of books
expected in the data file.

Goodreads exports do not include the date a book was started, so it is
estimated: the day after the previously finished book, or the date the
book was added to Goodreads when that is the only option available.
"""

DATE_FORMAT = "%Y/%m/%d"


def _parse_date(value):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return datetime.datetime.strptime(value, DATE_FORMAT).date()
    except ValueError:
        return None


def _parse_int(value):
    try:
        return int(str(value).strip())
    except ValueError:
        return None


def _get_category(row, category_ids):
    shelves = [s.strip() for s in row.get("Bookshelves", "").split(",")]
    for shelf in shelves:
        if shelf in category_ids:
            return shelf
    return None


def read_goodreads(path, category_ids=()):
    try:
        with open(path, newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
    except IOError:
        log.error("Could not load %s." % path)
        exit(1)

    read_rows = []
    undated = 0
    for row in rows:
        if row.get("Exclusive Shelf") != "read":
            continue
        finished = _parse_date(row.get("Date Read"))
        if finished is None:
            log.debug("Book %s has no read date and is being ignored" % row["Title"])
            undated += 1
            continue
        read_rows.append((finished, row))
    if undated:
        log.warning("%d read books without a read date are being ignored" % undated)
    read_rows.sort(key=lambda item: item[0])

    books = []
    previous_finish = None
    for finished, row in read_rows:
        added = _parse_date(row.get("Date Added"))
        if previous_finish is not None and previous_finish < finished:
            started = previous_finish + datetime.timedelta(days=1)
        elif added is not None and added <= finished:
            started = added
        else:
            started = finished
        previous_finish = finished

        book = {
            "title": row["Title"].strip(),
            "author": row["Author"].strip(),
            "started": started,
            "finished": finished,
        }

        year = _parse_int(row.get("Original Publication Year")) or _parse_int(
            row.get("Year Published")
        )
        if year is not None and year <= started.year:
            book["publication_year"] = year

        rating = _parse_int(row.get("My Rating"))
        if rating:
            book["score"] = rating * 2

        category = _get_category(row, category_ids)
        if category is not None:
            book["category"] = category

        book_id = (row.get("Book Id") or "").strip()
        if book_id:
            book["link"] = "https://www.goodreads.com/book/show/%s" % book_id

        books.append(book)

    log.info("Read %d books from %s" % (len(books), path))
    return books
