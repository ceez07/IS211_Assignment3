import argparse
import urllib.request
import sys
import csv
import re
from collections import Counter
from datetime import datetime


def downloadData(url: str) -> str:
    """
    Download the weblog CSV from the given URL and return it as text.
    Per assignment style: do NOT catch exceptions here.
    """
    with urllib.request.urlopen(url) as response:
        return response.read().decode("utf-8")


def is_image_request(path: str) -> bool:
    """
    True if path ends with .jpg, .gif, or .png (regex required).
    """
    return re.search(r"\.(jpg|gif|png)$", path.strip(), re.IGNORECASE) is not None


def detect_browser(user_agent: str) -> str:
    """
    Determine browser from the User-Agent string (regex required).
    Only needs: Firefox, Chrome, Internet Explorer, Safari
    """
    ua = user_agent.strip()

    if re.search(r"Firefox", ua, re.IGNORECASE):
        return "Firefox"

    # Chrome UA often contains "Safari" too, so check Chrome first
    if re.search(r"Chrome", ua, re.IGNORECASE):
        return "Chrome"

    # Internet Explorer often shows as "MSIE" or "Trident"
    if re.search(r"MSIE|Trident", ua, re.IGNORECASE):
        return "Internet Explorer"

    # Safari typically has "Safari" but not "Chrome"
    if re.search(r"Safari", ua, re.IGNORECASE) and not re.search(r"Chrome", ua, re.IGNORECASE):
        return "Safari"

    # If it doesn't match the 4 required, ignore/track as Other
    return "Other"


def process_log(csv_text: str):
    """
    Process CSV log data using csv.reader.
    Returns:
      total_hits (int)
      image_hits (int)
      browser_counts (Counter)
      hour_counts (Counter)  # 0-23
    """
    total_hits = 0
    image_hits = 0
    browser_counts = Counter()
    hour_counts = Counter()

    reader = csv.reader(csv_text.splitlines())

    for row in reader:
        # Expect: path, datetime, user-agent, status, size
        if not row or len(row) < 5:
            continue

        path = row[0].strip()
        dt_str = row[1].strip()
        user_agent = row[2].strip()

        total_hits += 1

        # Part III: image hit?
        if is_image_request(path):
            image_hits += 1

        # Part IV: browser detection
        browser = detect_browser(user_agent)
        if browser != "Other":
            browser_counts[browser] += 1

        # Extra credit
        try:
            dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
            hour_counts[dt.hour] += 1
        except ValueError:
            # If a datetime is malformed, skip hour counting
            pass

    return total_hits, image_hits, browser_counts, hour_counts


def main(url: str, show_hours: bool):
    try:
        csv_text = downloadData(url)
    except Exception as e:
        print(f"Error downloading data: {e}")
        sys.exit(1)

    total_hits, image_hits, browser_counts, hour_counts = process_log(csv_text)

    if total_hits == 0:
        print("No requests found in the log file.")
        return

    # Part III output
    image_pct = (image_hits / total_hits) * 100
    print(f"Image requests account for {image_pct:.1f}% of all requests")

    # Part IV output
    if browser_counts:
        most_popular = max(browser_counts.items(), key=lambda kv: kv[1])[0]
        print(f"The most popular browser is {most_popular}")
    else:
        print("The most popular browser could not be determined.")

    # Extra credit output (all 24 hours, sorted by hits)
    if show_hours:
        # Ensure all hours exist (including 0-hit hours)
        for h in range(24):
            hour_counts[h] += 0

        for hour, hits in sorted(hour_counts.items(), key=lambda kv: kv[1], reverse=True):
            print(f"Hour {hour:02d} has {hits} hits")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IS211 Assignment 3 - Web Log Processing")
    parser.add_argument("--url", required=True, type=str, help="URL to the weblog CSV file")
    parser.add_argument("--hours", action="store_true", help="Print hits per hour (extra credit)")
    args = parser.parse_args()

    main(args.url, args.hours)
