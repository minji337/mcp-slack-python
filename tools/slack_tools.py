"""Slack-related MCP tools."""
from typing import Any

from .config import logger
from .utils import make_slack_request


async def list_slack_channels(bot_token: str, limit: int = 100) -> str:
    """List all channels in the Slack workspace.

    Args:
        bot_token: Slack bot token
        limit: Maximum number of channels to return (default 100, max 1000)

    Returns:
        Formatted string containing channel information
    """
    logger.info(f"Listing Slack channels with limit: {limit}")
    params = {
        "limit": min(limit, 1000),  # Enforce maximum limit
        "exclude_archived": True
    }
    
    data = await make_slack_request("conversations.list", bot_token, params=params)
    
    if not data or not data.get("ok"):
        error = data.get("error", "unknown error") if data else "unknown error"
        logger.warning(f"Failed to list channels: {error}")
        return f"Failed to list channels: {error}"
    
    channels = data.get("channels", [])
    if not channels:
        logger.info("No channels found")
        return "No channels found in the workspace"
    
    formatted_channels = []
    for channel in channels:
        channel_info = f"""
        Name: #{channel.get('name', 'unknown')}
        ID: {channel.get('id', 'unknown')}
        Topic: {channel.get('topic', {}).get('value', 'No topic set')}
        Members: {channel.get('num_members', 0)}
        """
        formatted_channels.append(channel_info)
    
    logger.info(f"Returning {len(channels)} channels")
    return "\n---\n".join(formatted_channels)


async def send_slack_message(bot_token: str, channel_id: str, text: str) -> str:
    """Send a message to a Slack channel.

    Args:
        bot_token: Slack bot token
        channel_id: The ID of the channel to send the message to
        text: The message text to send

    Returns:
        Status message indicating success or failure
    """
    logger.info(f"Sending message to channel: {channel_id}")
    json_data = {
        "channel": channel_id,
        "text": text
    }
    
    data = await make_slack_request("chat.postMessage", bot_token, json_data=json_data, method="POST")
    
    if not data or not data.get("ok"):
        error = data.get("error", "unknown error") if data else "unknown error"
        logger.warning(f"Failed to send message: {error}")
        return f"Failed to send message: {error}"
    
    logger.info(f"Successfully sent message to channel: {channel_id}")
    return "Message sent successfully"
