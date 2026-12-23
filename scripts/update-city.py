import html
import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRIBUTIONS_QUERY = """
query($login: String!) {
    user(login: $login) {
        contributionsCollection {
            contributionCalendar {
                weeks {
                    contributionDays {
                        date
                        contributionCount
                        weekday
                    }
                }
            }
        }
    }
}
"""


def fetch_weeks(token, user):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({
            "query": CONTRIBUTIONS_QUERY,
            "variables": {"login": user},
        }).encode(),
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
            "User-Agent": "crimson-city",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)

    if data.get("errors"):
        raise RuntimeError(str(data["errors"]))

    weeks = []
    calendar = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    for week in calendar["weeks"]:
        slots = [(None, 0)] * 7
        for day in week["contributionDays"]:
            slots[day["weekday"]] = (day["date"], day["contributionCount"])
        weeks.append(slots)

    return weeks


def render(days, demo=False):
    total = sum(count for week in days for _, count in week)
    label = "DEMO DATA" if demo else f"{total} CONTRIBUTIONS"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 390" role="img">',
        '<title>Crimson contribution city</title>',
        '<rect width="1000" height="390" rx="16" fill="#141416"/>',
        '<g font-family="monospace" fill="#fafafa">',
        '<text x="30" y="35" font-size="15" fill="#fb7185">04 / ACTIVITY LOG</text>',
        '<text x="30" y="65" font-size="28" font-weight="bold">CRIMSON CITY</text>',
        f'<text x="970" y="38" text-anchor="end" font-size="14">{label}</text></g>',
    ]

    for index in range(70):
        x = (index * 137) % 940 + 30
        y = 80 + (index * 31) % 70
        svg.append(f'<rect x="{x}" y="{y}" width="2" height="2" fill="#713344"/>')

    # Draw two districts in painter order, from back to front.
    for district in range(2):
        weeks = days[district * 27:(district + 1) * 27]
        for row in range(7):
            for column, week in enumerate(weeks):
                if row >= len(week) or week[row][0] is None:
                    continue

                date, count = week[row]
                x = 95 + column * 30 - row * 8
                y = 145 + district * 115 + row * 8
                svg.extend(render_plot(date, count, x, y))

    svg.extend([
        '<g font-family="monospace" font-size="13" fill="#a1a1aa">',
        '<text x="30" y="350">Each plot = one day / taller buildings = more contributions</text>',
        '<text x="30" y="372">Oldest district first · zero activity = empty land</text>',
        '</g></svg>',
    ])
    return "".join(svg)


def render_plot(date, count, x, y):
    height = 0 if count == 0 else min(58, 8 + int(count ** 0.5 * 9))
    roof_color = "#fb7185" if count >= 10 else "#be3454"
    plot = [
        f'<g><title>{html.escape(date)}: {count} contributions</title>',
        f'<path d="M{x-13} {y}l13 -6 13 6 -13 6Z" fill="#38252e"/>',
    ]

    if height:
        plot.extend([
            f'<path d="M{x-11} {y-height}l11 5v{height}l-11 -5Z" fill="#9f1239"/>',
            f'<path d="M{x} {y-height+5}l11 -5v{height}l-11 5Z" fill="#591d2d"/>',
            f'<path d="M{x-11} {y-height}l11 -5 11 5 -11 5Z" fill="{roof_color}"/>',
        ])
        for offset in range(5, height - 4, 9):
            plot.append(
                f'<path d="M{x-8} {y-height+offset}l3 1v3l-3 -1Z '
                f'M{x+3} {y-height+offset+3}l3 -1v3l-3 1Z" fill="#fda4af"/>'
            )

    plot.append("</g>")
    return plot


def main():
    token = os.environ["PROFILE_TOKEN"]
    user = os.environ.get("PROFILE_USER", "Ahmd-Amn")
    weeks = fetch_weeks(token, user)
    (ROOT / "assets/contribution-city.svg").write_text(render(weeks))


if __name__ == "__main__":
    main()
