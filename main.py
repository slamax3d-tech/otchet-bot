from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
import calendar


app = FastAPI()


class DatesRequest(BaseModel):
    dates: list[str]


def parse_dates(dates: list[str]) -> set[str]:
    result = set()

    for date in dates:
        try:
            parts = date.split("-")

            if len(parts[2]) == 5:
                date = f"{parts[0]}-{parts[1]}-{parts[2][:4]}"

            dt = datetime.strptime(date, "%d-%m-%Y")

            result.add(
                dt.strftime("%d-%m-%Y")
            )

        except ValueError:
            continue

    return result


def create_calendar(selected_dates: set[str]) -> str:
    months = {}

    for item in selected_dates:
        dt = datetime.strptime(item, "%d-%m-%Y")

        key = (dt.year, dt.month)

        if key not in months:
            months[key] = set()

        months[key].add(dt.day)


    output = []

    for (year, month), marked_days in sorted(months.items()):

        output.append(
            f"{calendar.month_name[month]} {year}"
        )

        output.append(
            "пн вт ср чт пт сб вс"
        )

        cal = calendar.Calendar(
            firstweekday=0
        )

        weeks = cal.monthdayscalendar(
            year,
            month
        )

        for week in weeks:

            row = []

            for day in week:

                if day == 0:
                    row.append("")

                elif day in marked_days:
                    row.append("✔")

                else:
                    row.append(str(day))


            output.append(
                " ".join(
                    f"{x:>2}"
                    for x in row
                )
            )

        output.append("")

    return "\n".join(output)


@app.post("/calendar")
def generate_calendar(request: DatesRequest):

    dates = parse_dates(
        request.dates
    )

    result = create_calendar(
        dates
    )

    return {
        "calendar": result
    }
