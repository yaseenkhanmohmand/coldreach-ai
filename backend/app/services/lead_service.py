import io
import logging
from typing import List, Optional, Dict, Tuple
from uuid import UUID

import pandas as pd
from sqlalchemy.orm import Session

from app.models.lead import Lead, LeadSource, LeadStatus
from app.schemas.lead import LeadCreate, LeadImportResponse

logger = logging.getLogger(__name__)

# Common CSV column name mappings
COLUMN_MAPPINGS: Dict[str, str] = {
    # email variants
    "email": "email",
    "email_address": "email",
    "e-mail": "email",
    "emailaddress": "email",
    "mail": "email",
    # first name variants
    "first_name": "first_name",
    "firstname": "first_name",
    "first name": "first_name",
    "fname": "first_name",
    "given_name": "first_name",
    "given name": "first_name",
    # last name variants
    "last_name": "last_name",
    "lastname": "last_name",
    "last name": "last_name",
    "lname": "last_name",
    "surname": "last_name",
    "family_name": "last_name",
    "family name": "last_name",
    # company variants
    "company": "company",
    "company_name": "company",
    "company name": "company",
    "organization": "company",
    "org": "company",
    # title variants
    "title": "title",
    "job_title": "title",
    "job title": "title",
    "position": "title",
    "role": "title",
    # phone variants
    "phone": "phone",
    "phone_number": "phone",
    "phone number": "phone",
    "telephone": "phone",
    "mobile": "phone",
    "cell": "phone",
}


class LeadService:
    """Service for lead management including CSV import."""

    def auto_map_columns(self, columns: List[str]) -> Dict[str, str]:
        """Auto-map CSV columns to lead fields.
        Returns a dict mapping original column names to lead field names.
        """
        mapping = {}
        for col in columns:
            normalized = col.strip().lower()
            if normalized in COLUMN_MAPPINGS:
                mapping[col] = COLUMN_MAPPINGS[normalized]
        return mapping

    def parse_csv(
        self,
        file_content: bytes,
        user_id: UUID,
        column_mapping: Optional[Dict[str, str]] = None,
    ) -> Tuple[List[LeadCreate], List[str]]:
        """Parse CSV file content and return a list of LeadCreate objects.
        Returns (leads, errors).
        """
        errors: List[str] = []
        leads: List[LeadCreate] = []

        try:
            df = pd.read_csv(io.BytesIO(file_content))
        except Exception as e:
            errors.append(f"Failed to parse CSV: {str(e)}")
            return leads, errors

        if df.empty:
            errors.append("CSV file is empty")
            return leads, errors

        # Auto-map columns if no mapping provided
        if column_mapping is None:
            column_mapping = self.auto_map_columns(df.columns.tolist())

        if "email" not in column_mapping.values():
            errors.append(
                "No email column found. CSV must contain an 'email' column."
            )
            return leads, errors

        # Rename columns according to mapping
        rename_map = {k: v for k, v in column_mapping.items() if k in df.columns}
        df = df.rename(columns=rename_map)

        for idx, row in df.iterrows():
            row_num = idx + 2  # 1-indexed, +1 for header row
            email = row.get("email")

            if pd.isna(email) or not isinstance(email, str) or "@" not in email:
                errors.append(f"Row {row_num}: Invalid or missing email")
                continue

            email = email.strip().lower()

            lead = LeadCreate(
                email=email,
                first_name=self._clean_field(row.get("first_name")),
                last_name=self._clean_field(row.get("last_name")),
                company=self._clean_field(row.get("company")),
                title=self._clean_field(row.get("title")),
                phone=self._clean_field(row.get("phone")),
                source="csv_import",
            )
            leads.append(lead)

        return leads, errors

    def _clean_field(self, value) -> Optional[str]:
        """Clean a field value from pandas, converting NaN to None."""
        if pd.isna(value):
            return None
        return str(value).strip() if value else None

    def detect_duplicates(
        self, db: Session, user_id: UUID, emails: List[str]
    ) -> set:
        """Find emails that already exist for this user.
        Returns a set of duplicate email addresses.
        """
        if not emails:
            return set()

        existing = (
            db.query(Lead.email)
            .filter(Lead.user_id == user_id, Lead.email.in_(emails))
            .all()
        )
        return {e.email for e in existing}

    def bulk_insert(
        self,
        db: Session,
        user_id: UUID,
        leads: List[LeadCreate],
        skip_duplicates: bool = True,
    ) -> LeadImportResponse:
        """Bulk insert leads, optionally skipping duplicates.
        Returns an import summary.
        """
        if not leads:
            return LeadImportResponse(
                total_rows=0, imported=0, duplicates=0, errors=0
            )

        emails = [lead.email for lead in leads]
        duplicate_emails = self.detect_duplicates(db, user_id, emails)

        imported = 0
        duplicates = 0
        error_count = 0
        error_details: List[str] = []

        for lead_data in leads:
            if lead_data.email in duplicate_emails:
                duplicates += 1
                if skip_duplicates:
                    continue

            try:
                source_value = LeadSource.CSV_IMPORT
                try:
                    source_value = LeadSource(lead_data.source)
                except ValueError:
                    source_value = LeadSource.CSV_IMPORT

                db_lead = Lead(
                    user_id=user_id,
                    email=lead_data.email,
                    first_name=lead_data.first_name,
                    last_name=lead_data.last_name,
                    company=lead_data.company,
                    title=lead_data.title,
                    phone=lead_data.phone,
                    source=source_value,
                    tags=lead_data.tags or [],
                    custom_fields=lead_data.custom_fields or {},
                    status=LeadStatus.ACTIVE,
                )
                db.add(db_lead)
                imported += 1
            except Exception as e:
                error_count += 1
                error_details.append(f"Error inserting {lead_data.email}: {str(e)}")

        try:
            db.commit()
        except Exception as e:
            db.rollback()
            error_details.append(f"Database commit error: {str(e)}")
            return LeadImportResponse(
                total_rows=len(leads),
                imported=0,
                duplicates=duplicates,
                errors=len(leads),
                error_details=error_details,
            )

        return LeadImportResponse(
            total_rows=len(leads),
            imported=imported,
            duplicates=duplicates,
            errors=error_count,
            error_details=error_details,
        )


lead_service = LeadService()
