"""Tournament schedule monitor example.

Fetches and displays the tournament schedule for your region.
"""
import asyncio
import json
import logging
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from examples.setup import get_authenticated_client


# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    """Main function."""
    # Get authenticated client
    client, player_id = await get_authenticated_client()

    try:
        # Get tournament schedule region
        logger.info("Fetching tournament schedule region...")
        region = await client.get_tournament_schedule_region(timeout=15.0)
        logger.info(f"Tournament region: {region}")

        # Get tournament schedule for the region
        logger.info(f"Fetching tournament schedule for region {region}...")
        schedules = await client.get_tournament_schedule(region, timeout=15.0)

        # Pretty print the schedules
        schedules_pretty = json.dumps(schedules, indent=2)
        print("\nTournament Schedule:")
        print(schedules_pretty)
        print()

        logger.info(f"Found {len(schedules)} tournament(s)")

    except Exception as e:
        logger.error(f"Failed to fetch tournament schedule: {e}")
        raise
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
