"""Authentication example.

Demonstrates the authentication flow for connecting to the Rocket League API.
"""
import asyncio
import logging
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from rlapi import EGS, PsyNet, new_player_id, Platform
from rlapi.auth import auth_player


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    """Main authentication example."""
    # Step 1: Create EGS client
    egs = EGS()

    # Step 2: Get authentication URL
    auth_url = egs.get_auth_url()
    print(f"\nPlease visit the following URL to authenticate:")
    print(auth_url)
    print()

    # Step 3: Get authorization code from user
    auth_code = input("Enter the authorization code: ").strip()

    # Step 4: Exchange code for EGS token
    logger.info("Exchanging authorization code for EGS token...")
    egs_token = egs.authenticate_with_code(auth_code)
    logger.info(f"Authenticated as: {egs_token.display_name}")
    logger.info(f"Account ID: {egs_token.account_id}")

    # Step 5: Get exchange code
    logger.info("Getting exchange code...")
    exchange_code = egs.get_exchange_code(egs_token.access_token)

    # Step 6: Exchange for EOS token
    logger.info("Exchanging for EOS token...")
    eos_token = egs.exchange_eos_token(exchange_code)
    logger.info(f"EOS Account ID: {eos_token.account_id}")

    # Step 7: Authenticate with PsyNet
    logger.info("Authenticating with PsyNet...")
    psy_net = PsyNet()
    rpc = await auth_player(
        psy_net,
        eos_token.access_token,
        eos_token.account_id,
        egs_token.display_name,
    )

    logger.info("Successfully authenticated with PsyNet!")
    logger.info(f"Local Player ID: {rpc.local_player_id}")

    # Step 8: Test the connection by fetching XP info
    try:
        logger.info("Testing connection by fetching player XP...")
        xp_info = await rpc.get_xp(timeout=10.0)
        logger.info(f"Player Level: {xp_info.get('XPLevel', 'N/A')}")
        logger.info(f"Total XP: {xp_info.get('TotalXP', 'N/A')}")
    except Exception as e:
        logger.error(f"Failed to fetch XP info: {e}")

    # Clean up
    await rpc.close()
    logger.info("Connection closed")


if __name__ == "__main__":
    asyncio.run(main())
