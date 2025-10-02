"""Item shop monitor example.

Polls the item shop every 5 minutes and logs when changes are detected.
For more durability, auth tokens should be automatically refreshed,
and connections re-established on disconnect.
"""
import asyncio
import hashlib
import json
import logging
import signal
import sys
from datetime import datetime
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


async def poll_shops(client, last_hash: dict):
    """Poll the item shop and detect changes.

    Args:
        client: Authenticated RocketLeagueClient
        last_hash: Dictionary with 'value' key containing last hash

    Returns:
        None
    """
    try:
        # Get shops
        shops_resp = await client.get_standard_shops(timeout=15.0)

        shop_ids = [shop["ID"] for shop in shops_resp.get("Shops", [])]

        # Get catalogue
        catalogue_resp = await client.get_shop_catalogue(shop_ids, timeout=15.0)

        # Create hash of catalog content for change detection
        catalogue_json = json.dumps(catalogue_resp, sort_keys=True).encode()
        hash_value = hashlib.sha256(catalogue_json).hexdigest()

        if last_hash["value"] is None:
            logger.info("Initial item shop data loaded")
            last_hash["value"] = hash_value
        elif last_hash["value"] != hash_value:
            logger.info("CHANGE DETECTED: Item shop has been updated!")
            last_hash["value"] = hash_value

            # Pretty print the updated catalog
            catalogue_pretty = json.dumps(catalogue_resp, indent=2)
            print("\nUpdated Item Shop Catalog:")
            print(catalogue_pretty)
            print()
        else:
            logger.debug(f"No changes detected (checked at {datetime.now().strftime('%H:%M:%S')})")

    except Exception as e:
        logger.error(f"Failed to poll shops: {e}")


async def main():
    """Main function."""
    # Get authenticated client
    client, player_id = await get_authenticated_client()

    last_hash = {"value": None}
    shutdown_event = asyncio.Event()

    # Set up signal handlers
    def signal_handler(sig, frame):
        logger.info("Shutting down item shop monitor")
        shutdown_event.set()

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Initial poll
    await poll_shops(client, last_hash)

    # Poll every 5 minutes
    poll_interval = 5 * 60  # 5 minutes in seconds

    try:
        while not shutdown_event.is_set():
            try:
                await asyncio.wait_for(shutdown_event.wait(), timeout=poll_interval)
            except asyncio.TimeoutError:
                await poll_shops(client, last_hash)
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
