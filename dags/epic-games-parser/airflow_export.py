"""Adapt the parser's async main() result to Airflow XCom JSON."""

import asyncio
import json
from dataclasses import asdict

from main import main


if __name__ == "__main__":
    current, future = asyncio.run(main())
    print(json.dumps({
        "current": [asdict(game) for game in current],
        "future": [asdict(game) for game in future],
    }, ensure_ascii=False))
