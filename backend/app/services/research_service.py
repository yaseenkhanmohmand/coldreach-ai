import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Any

from sqlalchemy.orm import Session

from app.models.lead import Lead
from app.models.prospect_research import ProspectResearch
from app.services.llm_service import get_llm_provider

logger = logging.getLogger(__name__)


class ResearchService:
    """Service for enriching leads with external data and AI-generated summaries."""

    def enrich_from_apollo(self, lead: Lead) -> Dict[str, Any]:
        """Enrich lead data using Apollo.io API (mock implementation).
        Returns realistic fake enrichment data.
        """
        logger.info(f"Enriching lead {lead.email} from Apollo (mock)")

        first_name = lead.first_name or "John"
        last_name = lead.last_name or "Doe"
        company = lead.company or "Acme Corp"
        domain = lead.email.split("@")[-1] if "@" in lead.email else "example.com"

        enrichment_data = {
            "source": "apollo",
            "person": {
                "first_name": first_name,
                "last_name": last_name,
                "name": f"{first_name} {last_name}",
                "title": lead.title or "VP of Engineering",
                "email": lead.email,
                "phone": lead.phone or "+1-555-0142",
                "linkedin_url": f"https://linkedin.com/in/{first_name.lower()}-{last_name.lower()}",
                "city": "San Francisco",
                "state": "California",
                "country": "United States",
                "seniority": "VP",
                "departments": ["engineering", "technology"],
            },
            "company": {
                "name": company,
                "domain": domain,
                "industry": "Software & Technology",
                "employee_count": 250,
                "estimated_revenue": "$25M-$50M",
                "founded_year": 2015,
                "linkedin_url": f"https://linkedin.com/company/{company.lower().replace(' ', '-')}",
                "description": f"{company} is a fast-growing technology company specializing in enterprise solutions.",
                "technologies": [
                    "Python",
                    "React",
                    "AWS",
                    "PostgreSQL",
                    "Kubernetes",
                ],
                "recent_funding": {
                    "round": "Series B",
                    "amount": "$30M",
                    "date": "2024-06-15",
                },
            },
            "enriched_at": datetime.now(timezone.utc).isoformat(),
        }

        return enrichment_data

    def scrape_web_presence(self, lead: Lead) -> Dict[str, Any]:
        """Scrape public web presence for the lead (mock implementation).
        Returns realistic fake scraped data.
        """
        logger.info(f"Scraping web presence for {lead.email} (mock)")

        first_name = lead.first_name or "John"
        last_name = lead.last_name or "Doe"
        company = lead.company or "Acme Corp"

        web_data = {
            "linkedin_posts": [
                {
                    "date": "2024-11-15",
                    "content": f"Excited to announce that {company} has reached a major milestone in our product development journey. Grateful for our amazing team!",
                    "likes": 142,
                    "comments": 23,
                },
                {
                    "date": "2024-10-28",
                    "content": "Just attended an incredible AI conference. The future of personalized communication is here. Key takeaway: automation without losing the human touch.",
                    "likes": 87,
                    "comments": 15,
                },
                {
                    "date": "2024-10-10",
                    "content": f"We're hiring! {company} is looking for talented engineers to join our growing team. DM me if interested.",
                    "likes": 205,
                    "comments": 45,
                },
            ],
            "company_news": [
                {
                    "title": f"{company} Raises Series B Funding",
                    "source": "TechCrunch",
                    "date": "2024-06-15",
                    "summary": f"{company} announced today that it has closed a $30 million Series B funding round led by Sequoia Capital.",
                },
                {
                    "title": f"{company} Launches New Enterprise Platform",
                    "source": "VentureBeat",
                    "date": "2024-09-01",
                    "summary": f"{company} unveiled its next-generation enterprise platform, featuring AI-powered analytics and automation.",
                },
            ],
            "twitter_activity": {
                "handle": f"@{first_name.lower()}{last_name.lower()}",
                "followers": 2340,
                "recent_topics": [
                    "AI",
                    "SaaS",
                    "startup growth",
                    "product management",
                ],
            },
            "scraped_at": datetime.now(timezone.utc).isoformat(),
        }

        return web_data

    def research_prospect(
        self, db: Session, lead: Lead, force_refresh: bool = False
    ) -> ProspectResearch:
        """Full prospect research pipeline: enrich, scrape, summarize with LLM.
        Returns the ProspectResearch record.
        """
        # Check for existing non-expired research
        if not force_refresh:
            existing = (
                db.query(ProspectResearch)
                .filter(
                    ProspectResearch.lead_id == lead.id,
                    ProspectResearch.expires_at > datetime.now(timezone.utc),
                )
                .first()
            )
            if existing:
                logger.info(f"Using cached research for lead {lead.id}")
                return existing

        # Gather raw data
        apollo_data = self.enrich_from_apollo(lead)
        web_data = self.scrape_web_presence(lead)

        raw_data = {
            "apollo_enrichment": apollo_data,
            "web_presence": web_data,
        }

        # Update lead enrichment data
        lead.enrichment_data = apollo_data

        # Generate LLM summary
        llm = get_llm_provider()
        summary_input = {
            "name": f"{lead.first_name or ''} {lead.last_name or ''}".strip(),
            "company": lead.company or "Unknown",
            "title": lead.title or "Unknown",
            "enrichment": apollo_data,
            "web_presence": web_data,
        }
        llm_summary = llm.generate_research_summary(summary_input)

        # Update lead research summary
        lead.research_summary = llm_summary

        # Create or update research record
        sources = [
            "apollo.io",
            "linkedin.com",
            "twitter.com",
            "techcrunch.com",
            "venturebeat.com",
        ]

        research = ProspectResearch(
            lead_id=lead.id,
            raw_data=raw_data,
            llm_summary=llm_summary,
            sources=sources,
            fetched_at=datetime.now(timezone.utc),
            expires_at=datetime.now(timezone.utc) + timedelta(days=30),
        )
        db.add(research)
        db.commit()
        db.refresh(research)

        return research


research_service = ResearchService()
