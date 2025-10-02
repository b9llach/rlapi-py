"""Setup utilities for examples."""
import asyncio
import os
from pathlib import Path
from typing import Tuple

from rlapi import EGS, PsyNet, new_player_id, Platform, RocketLeagueClient
from rlapi.auth import auth_player


async def get_authenticated_client() -> Tuple[RocketLeagueClient, str]:
    """Get an authenticated RPC client and PlayerID for examples.

    Returns:
        Tuple of (RocketLeagueClient, PlayerID string)
    """
    egs = EGS()
    auth_token = None

    # Try to load refresh token from .rlshops file
    token_file = Path(".rlshops")
    if token_file.exists():
        refresh_token = token_file.read_text().strip()
        if refresh_token:
            try:
                auth = egs.authenticate_with_refresh_token(refresh_token)
                print("Authenticated using saved refresh token")
            except Exception as e:
                print(f"Failed to authenticate with refresh token: {e}")
                auth = authenticate_with_code(egs)
        else:
            auth = authenticate_with_code(egs)
    else:
        auth = authenticate_with_code(egs)

    # Save refresh token
    token_file.write_text(auth.refresh_token)

    # Get exchange code and EOS token
    code = egs.get_exchange_code(auth.access_token)
    auth_token = egs.exchange_eos_token(code)

    # Authenticate with PsyNet
    psy_net = PsyNet()
    rpc = await auth_player(psy_net, auth_token.access_token, auth_token.account_id, auth.display_name)

    # Convert to RocketLeagueClient
    from rlapi.client import RocketLeagueClient

    client = RocketLeagueClient(
        ws_conn=rpc.ws_conn,
        local_player_id=rpc.local_player_id,
        psy_token=rpc.psy_token,
        session_id=rpc.session_id,
        request_id=rpc.request_id,
        logger=rpc.logger,
    )
    client._lock = rpc._lock
    client._pending_reqs = rpc._pending_reqs
    client._pong_event = rpc._pong_event
    client._event_queue = rpc._event_queue
    client._connected = rpc._connected
    client._ping_task = rpc._ping_task
    client._read_task = rpc._read_task

    player_id = new_player_id(Platform.EPIC, auth_token.account_id)

    return client, str(player_id)


def authenticate_with_code(egs: EGS):
    """Authenticate using browser-based auth code flow.

    Args:
        egs: EGS client instance

    Returns:
        TokenResponse
    """
    auth_url = egs.get_auth_url()
    print(f"Please visit: {auth_url}")
    auth_code = input("Enter auth code: ").strip()

    auth = egs.authenticate_with_code(auth_code)
    print(f"Authenticated as: {auth.display_name}")
    return auth
