# tests/test_skill_engine.py
"""Test suite for Workspace Skill Engine (Loader, Registry, Executor)"""

from __future__ import annotations

import pytest
import os
from pathlib import Path
from unittest.mock import MagicMock, AsyncMock

from src.skills import SkillLoader, SkillRegistry, SkillExecutor
from src.skills.connectors.registry import ConnectorRegistry, BaseConnector


# Mock connectors
class MockGmailConnector(BaseConnector):
    def __init__(self, **kwargs):
        super().__init__("gmail", kwargs)
        self.sent_emails = []

    async def authenticate(self) -> bool:
        self._authenticated = True
        return True

    async def health_check(self) -> bool:
        return True

    def get_description(self) -> str:
        return "Mock Gmail"

    async def send_email(self, to: str, subject: str, body: str, cc=None) -> bool:
        self.sent_emails.append({"to": to, "subject": subject, "body": body})
        return True

    async def search_emails(self, query: str, max_results: int = 10):
        return [
            {
                "id": "123",
                "thread_id": "thread_123",
                "subject": "Mock Invoice",
                "sender": "billing@test.com",
                "date": "2026-06-27",
                "body": "Please pay 100 USD immediately."
            }
        ]


class MockSheetsConnector(BaseConnector):
    def __init__(self, **kwargs):
        super().__init__("sheets", kwargs)

    async def authenticate(self) -> bool:
        self._authenticated = True
        return True

    async def health_check(self) -> bool:
        return True

    def get_description(self) -> str:
        return "Mock Sheets"

    async def read_sheet(self, sheet_name: str, worksheet: str = "Sheet1"):
        return [
            ["Month", "Revenue", "Expenses"],
            ["Jan", "1000", "800"],
            ["Feb", "1200", "850"],
            ["Mar", "1500", "900"]
        ]


class MockDriveConnector(BaseConnector):
    def __init__(self, **kwargs):
        super().__init__("drive", kwargs)

    async def authenticate(self) -> bool:
        self._authenticated = True
        return True

    async def health_check(self) -> bool:
        return True

    def get_description(self) -> str:
        return "Mock Drive"

    async def download_file_text(self, file_id: str) -> str:
        return "Speaker 1: Hi. Speaker 2: We must implement Google Sheets. Speaker 1: OK."

    async def upload_file(self, file_name: str, content: bytes, mime_type: str):
        return {"webViewLink": f"https://drive.google.com/mock_{file_name}"}


class MockBrowserConnector(BaseConnector):
    def __init__(self, **kwargs):
        super().__init__("browser", kwargs)

    async def authenticate(self) -> bool:
        self._authenticated = True
        return True

    async def health_check(self) -> bool:
        return True

    def get_description(self) -> str:
        return "Mock Browser"

    async def open(self, url: str):
        return {
            "title": "Mock Title",
            "url": url,
            "html": "<html><body><h1>Mock Title</h1><p>Important results show 45% increase</p></body></html>",
            "screenshot_path": "storage/charts/mock_screenshot.png"
        }

    async def click(self, selector: str) -> bool:
        return True

    async def fill(self, selector: str, value: str) -> bool:
        return True


@pytest.fixture(autouse=True)
def setup_mock_connectors():
    """Register mock connectors in ConnectorRegistry"""
    # Save original connector classes
    orig_connectors = ConnectorRegistry._connectors.copy()
    orig_instances = ConnectorRegistry._instances.copy()
    
    # Clear instances and register mocks
    ConnectorRegistry._instances.clear()
    ConnectorRegistry._connectors.clear()
    
    ConnectorRegistry.register("gmail", MockGmailConnector)
    ConnectorRegistry.register("sheets", MockSheetsConnector)
    ConnectorRegistry.register("drive", MockDriveConnector)
    ConnectorRegistry.register("browser", MockBrowserConnector)
    
    yield
    
    # Restore original connectors
    ConnectorRegistry._connectors = orig_connectors
    ConnectorRegistry._instances = orig_instances


def test_skill_loader_loads_skills():
    """Test that loader successfully parses SKILL.md files"""
    SkillRegistry.clear()
    loader = SkillLoader()
    count = loader.load_all_skills()
    
    assert count >= 6
    
    # Verify that all 6 skills are registered
    skills = SkillRegistry.get_all()
    skill_names = [s.name for s in skills]
    
    assert "meeting-summarizer" in skill_names
    assert "email-processor" in skill_names
    assert "research-analysis" in skill_names
    assert "browser-automation" in skill_names
    assert "report-generator" in skill_names
    assert "data-analyzer" in skill_names


def test_skill_registry_prompt():
    """Test registry prompt generation"""
    loader = SkillLoader()
    loader.load_all_skills()
    
    prompt = SkillRegistry.get_agent_description_prompt()
    assert "meeting-summarizer" in prompt
    assert "email-processor" in prompt
    assert "browser-automation" in prompt


@pytest.mark.asyncio
async def test_execute_email_processor_read():
    """Test executing email-processor read action"""
    loader = SkillLoader()
    loader.load_all_skills()
    
    executor = SkillExecutor()
    result = await executor.execute_skill(
        "email-processor",
        {"action": "read", "query": "subject:Invoice", "max_results": 2}
    )
    
    assert result["status"] == "completed"
    assert len(result["emails"]) == 1
    assert result["emails"][0]["subject"] == "Mock Invoice"
    assert "Invoice" in result["emails"][0]["summary"]


@pytest.mark.asyncio
async def test_execute_email_processor_send():
    """Test executing email-processor send action"""
    loader = SkillLoader()
    loader.load_all_skills()
    
    executor = SkillExecutor()
    result = await executor.execute_skill(
        "email-processor",
        {"action": "send", "to": "test@test.com", "subject": "Test Subj", "body": "Hello"}
    )
    
    assert result["status"] == "completed"
    assert result["sent"]["to"] == "test@test.com"


@pytest.mark.asyncio
async def test_execute_data_analyzer():
    """Test executing data-analyzer skill"""
    loader = SkillLoader()
    loader.load_all_skills()
    
    executor = SkillExecutor()
    result = await executor.execute_skill(
        "data-analyzer",
        {"sheet_name": "Mock Sheet", "generate_charts": True}
    )
    
    assert result["status"] == "completed"
    assert result["summary"]["rows"] == 3
    assert "Month" in result["summary"]["columns"]
    assert "Revenue" in result["statistics"]
    assert result["statistics"]["Revenue"]["mean"] == 1233.3333333333333


@pytest.mark.asyncio
async def test_execute_meeting_summarizer():
    """Test executing meeting-summarizer skill"""
    loader = SkillLoader()
    loader.load_all_skills()
    
    executor = SkillExecutor()
    result = await executor.execute_skill(
        "meeting-summarizer",
        {"drive_file_id": "file_123", "save_to_drive": True, "share_email": "boss@company.com"}
    )
    
    assert result["status"] == "completed"
    assert result["email_sent"] is True
    assert "drive_link" in result
    assert result["drive_link"].startswith("https://drive.google.com/mock_")
