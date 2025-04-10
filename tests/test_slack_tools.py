"""Tests for Slack tools."""
import pytest
from unittest.mock import patch, AsyncMock

from tools.slack_tools import list_slack_channels, send_slack_message


@pytest.mark.asyncio
async def test_list_slack_channels_success(mock_slack_bot_token):
    """Test successful channel listing."""
    mock_response = {
        "ok": True,
        "channels": [
            {
                "id": "C1234",
                "name": "general",
                "topic": {"value": "Company-wide announcements"},
                "num_members": 50
            }
        ]
    }
    
    with patch('tools.utils.make_slack_request', new_callable=AsyncMock) as mock_request:
        mock_request.return_value = mock_response
        result = await list_slack_channels(mock_slack_bot_token)
        
        assert "general" in result
        assert "C1234" in result
        assert "Company-wide announcements" in result
        assert "50" in result
        
        mock_request.assert_called_once_with(
            "conversations.list",
            mock_slack_bot_token,
            params={"limit": 100, "exclude_archived": True}
        )


@pytest.mark.asyncio
async def test_list_slack_channels_failure(mock_slack_bot_token):
    """Test channel listing failure."""
    with patch('tools.utils.make_slack_request', new_callable=AsyncMock) as mock_request:
        mock_request.return_value = {"ok": False, "error": "invalid_auth"}
        result = await list_slack_channels(mock_slack_bot_token)
        
        assert "Failed to list channels" in result
        assert "invalid_auth" in result


@pytest.mark.asyncio
async def test_send_slack_message_success(mock_slack_bot_token):
    """Test successful message sending."""
    mock_response = {"ok": True, "ts": "1234.5678"}
    channel_id = "C1234"
    message = "Hello, world!"
    
    with patch('tools.utils.make_slack_request', new_callable=AsyncMock) as mock_request:
        mock_request.return_value = mock_response
        result = await send_slack_message(mock_slack_bot_token, channel_id, message)
        
        assert "Message sent successfully" in result
        
        mock_request.assert_called_once_with(
            "chat.postMessage",
            mock_slack_bot_token,
            json_data={"channel": channel_id, "text": message},
            method="POST"
        )


@pytest.mark.asyncio
async def test_send_slack_message_failure(mock_slack_bot_token):
    """Test message sending failure."""
    with patch('tools.utils.make_slack_request', new_callable=AsyncMock) as mock_request:
        mock_request.return_value = {"ok": False, "error": "channel_not_found"}
        result = await send_slack_message(mock_slack_bot_token, "invalid-channel", "test")
        
        assert "Failed to send message" in result
        assert "channel_not_found" in result
