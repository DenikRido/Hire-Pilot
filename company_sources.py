import json
from urllib.error import URLError
from urllib.request import urlopen

from pydantic import BaseModel, Field


class LeverSource(BaseModel):
    company: str
    board: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    max_jobs: int = Field(default=10, gt=0)

    @property
    def source_id(self) -> str:
        return f"lever:{self.board}"

    @property
    def url(self) -> str:
        return f"https://api.lever.co/v0/postings/{self.board}"


SOURCES = [
    LeverSource(
        company="Palantir",
        board="palantir",
        max_jobs=35
    ),
    LeverSource(
        company="Veeva Systems",
        board="veeva",
        max_jobs=25
    ),
    LeverSource(
        company="Zoox",
        board="zoox",
        max_jobs=45
    ),
    LeverSource(
        company="Match Group",
        board="matchgroup",
        max_jobs=40
    ),
    LeverSource(
        company="Binance",
        board="binance",
        max_jobs=5
    ),
]


def check_board(source: LeverSource) -> None:
    try:
        with urlopen(f"{source.url}?mode=json&limit=1", timeout=15) as response:
            jobs = json.load(response)

    except (URLError, TimeoutError, ValueError) as error:
        print(f"{source.company}: check failed - {error}")
        return

    if jobs == []:
        print(f"{source.company}: no public jobs returned")
        return

    if not isinstance(jobs, list) or not isinstance(jobs[0], dict):
        print(f"{source.company}: unexpected response")
        return

    title = jobs[0].get("text")

    if not title:
        print(f"{source.company}: missing job title")
        return

    print(f"{source.source_id} | {title} | target: {source.max_jobs}")


if __name__ == "__main__":
    for source in SOURCES:
        check_board(source)