import logging
from abc import ABC, abstractmethod
from typing import Dict, Any

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def generate_personalized_email(
        self, prospect_data: Dict[str, Any], campaign_context: Dict[str, Any]
    ) -> str:
        """Generate a personalized email body given prospect data and campaign context."""
        pass

    @abstractmethod
    def generate_research_summary(self, raw_data: Dict[str, Any]) -> str:
        """Generate a research summary from raw prospect data."""
        pass


class ClaudeProvider(LLMProvider):
    """Anthropic Claude LLM provider."""

    def __init__(self) -> None:
        self.api_key = settings.ANTHROPIC_API_KEY
        self._client = None

    @property
    def client(self):
        if self._client is None and self.api_key:
            import anthropic
            self._client = anthropic.Anthropic(api_key=self.api_key)
        return self._client

    def generate_personalized_email(
        self, prospect_data: Dict[str, Any], campaign_context: Dict[str, Any]
    ) -> str:
        if not self.client:
            return self._mock_personalized_email(prospect_data, campaign_context)

        try:
            prompt = self._build_email_prompt(prospect_data, campaign_context)
            message = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"Claude API error: {e}")
            return self._mock_personalized_email(prospect_data, campaign_context)

    def generate_research_summary(self, raw_data: Dict[str, Any]) -> str:
        if not self.client:
            return self._mock_research_summary(raw_data)

        try:
            prompt = self._build_research_prompt(raw_data)
            message = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"Claude API error: {e}")
            return self._mock_research_summary(raw_data)

    def _build_email_prompt(
        self, prospect_data: Dict[str, Any], campaign_context: Dict[str, Any]
    ) -> str:
        return f"""Write a personalized cold email based on the following prospect information and campaign context.

Prospect Information:
- Name: {prospect_data.get('first_name', '')} {prospect_data.get('last_name', '')}
- Company: {prospect_data.get('company', 'Unknown')}
- Title: {prospect_data.get('title', 'Unknown')}
- Research Summary: {prospect_data.get('research_summary', 'No research available')}

Campaign Context:
- Campaign Name: {campaign_context.get('campaign_name', '')}
- Subject Template: {campaign_context.get('subject_template', '')}
- Body Template: {campaign_context.get('body_template', '')}
- Tone: {campaign_context.get('tone', 'professional and friendly')}

Write a natural, personalized email that references specific details about the prospect. Keep it concise (3-5 paragraphs). Do not use generic filler - every sentence should feel tailored."""

    def _build_research_prompt(self, raw_data: Dict[str, Any]) -> str:
        return f"""Summarize the following prospect research data into a concise profile that a sales representative could use to personalize outreach.

Raw Data:
{raw_data}

Provide a 2-3 paragraph summary covering:
1. Professional background and current role
2. Recent company news or achievements
3. Potential pain points or interests relevant to outreach"""

    def _mock_personalized_email(
        self, prospect_data: Dict[str, Any], campaign_context: Dict[str, Any]
    ) -> str:
        first_name = prospect_data.get("first_name", "there")
        company = prospect_data.get("company", "your company")
        title = prospect_data.get("title", "your role")
        return f"""Hi {first_name},

I came across {company} and was impressed by the work your team has been doing. As someone in {title}, I imagine you're always looking for ways to streamline your outreach and improve response rates.

We've been helping companies like {company} increase their email engagement by 3x through AI-powered personalization. Our platform analyzes prospect data and crafts messages that feel genuinely personal - not templated.

Would you be open to a quick 15-minute call this week to explore if this could be valuable for your team?

Best regards"""

    def _mock_research_summary(self, raw_data: Dict[str, Any]) -> str:
        name = raw_data.get("name", "The prospect")
        company = raw_data.get("company", "their company")
        title = raw_data.get("title", "a leadership role")
        return f"""{name} serves as {title} at {company}. They have a strong background in technology and business development, with experience spanning multiple industries. Their LinkedIn profile indicates active engagement with content related to sales automation and AI-driven tools.

{company} has been growing steadily, with recent announcements about expanding their product line and entering new markets. The company appears to prioritize innovation and has a track record of adopting cutting-edge technologies to maintain competitive advantage.

Key areas of interest include operational efficiency, team productivity, and revenue growth. Given their role, they likely face challenges around scaling outreach efforts while maintaining personalization quality - a common pain point for growing organizations."""


class OpenAIProvider(LLMProvider):
    """OpenAI GPT LLM provider."""

    def __init__(self) -> None:
        self.api_key = settings.OPENAI_API_KEY
        self._client = None

    @property
    def client(self):
        if self._client is None and self.api_key:
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key)
        return self._client

    def generate_personalized_email(
        self, prospect_data: Dict[str, Any], campaign_context: Dict[str, Any]
    ) -> str:
        if not self.client:
            return self._mock_personalized_email(prospect_data, campaign_context)

        try:
            prompt = self._build_email_prompt(prospect_data, campaign_context)
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert cold email copywriter. Write personalized, natural-sounding emails.",
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=1024,
                temperature=0.7,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return self._mock_personalized_email(prospect_data, campaign_context)

    def generate_research_summary(self, raw_data: Dict[str, Any]) -> str:
        if not self.client:
            return self._mock_research_summary(raw_data)

        try:
            prompt = self._build_research_prompt(raw_data)
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a research analyst. Provide concise, actionable prospect summaries.",
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=1024,
                temperature=0.3,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return self._mock_research_summary(raw_data)

    def _build_email_prompt(
        self, prospect_data: Dict[str, Any], campaign_context: Dict[str, Any]
    ) -> str:
        return f"""Write a personalized cold email.

Prospect: {prospect_data.get('first_name', '')} {prospect_data.get('last_name', '')}
Company: {prospect_data.get('company', 'Unknown')}
Title: {prospect_data.get('title', 'Unknown')}
Research: {prospect_data.get('research_summary', 'None')}

Template subject: {campaign_context.get('subject_template', '')}
Template body: {campaign_context.get('body_template', '')}

Make it natural and personalized. 3-5 paragraphs max."""

    def _build_research_prompt(self, raw_data: Dict[str, Any]) -> str:
        return f"""Summarize this prospect data for sales outreach:

{raw_data}

Cover: background, recent news, potential pain points. 2-3 paragraphs."""

    def _mock_personalized_email(
        self, prospect_data: Dict[str, Any], campaign_context: Dict[str, Any]
    ) -> str:
        first_name = prospect_data.get("first_name", "there")
        company = prospect_data.get("company", "your company")
        title = prospect_data.get("title", "your role")
        return f"""Hi {first_name},

I noticed that {company} has been making great strides recently. In {title}, you're likely juggling multiple priorities when it comes to growth and efficiency.

Our team has helped similar organizations reduce manual outreach time by 60% while actually improving personalization. The results speak for themselves - our clients typically see a 40% increase in response rates within the first month.

I'd love to share some specific ideas tailored to {company}'s situation. Would you have 15 minutes for a quick chat this week?

Looking forward to connecting."""

    def _mock_research_summary(self, raw_data: Dict[str, Any]) -> str:
        name = raw_data.get("name", "The prospect")
        company = raw_data.get("company", "their company")
        title = raw_data.get("title", "a key role")
        return f"""{name} holds {title} at {company}, bringing extensive experience in their field. Their professional trajectory suggests a focus on growth, innovation, and operational excellence.

{company} has been actively expanding, with recent developments indicating a focus on scaling operations and adopting new technologies. Industry publications have highlighted the company's commitment to staying ahead of market trends.

Based on their profile, key areas of opportunity include improving team efficiency, scaling personalized communications, and leveraging data-driven insights for better decision-making."""


def get_llm_provider(provider: str = "claude") -> LLMProvider:
    """Factory function to get the appropriate LLM provider."""
    if provider == "openai":
        return OpenAIProvider()
    return ClaudeProvider()
