import asyncio
from parser.e_parser import EpicFreeGamesParser, print_games

async def main():
    parser = EpicFreeGamesParser()
    await parser.parse()

    current, future = parser.free_games
    return current, future


if __name__ == "__main__":
    current, future = asyncio.run(main())
    print("=== Поточні безкоштовні ігри ===")
    print_games(current)
    print("=== Майбутні безкоштовні ігри ===")
    print_games(future)
