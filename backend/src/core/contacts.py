"""Contact fuzzy matching for Hindi names."""

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Contact

HINDI_HONORIFICS = [
    "ji", "sahab", "sahib", "bhai", "behen", "seth", "sir", "madam",
    "uncle", "aunty", "didi", "anna", "bhaiya", "saheb",
]


def normalize_name(name: str) -> str:
    """Lowercase, strip honorifics, collapse whitespace."""
    name = name.lower().strip()
    words = name.split()
    words = [w for w in words if w not in HINDI_HONORIFICS]
    return " ".join(words).strip()


@dataclass
class ContactMatchResult:
    match_type: str  # exact, fuzzy, multiple, none
    contact: Contact | None = None
    contacts: list[Contact] | None = None
    spoken_name: str = ""


async def find_contact(
    business_id: UUID, spoken_name: str, db: AsyncSession
) -> ContactMatchResult:
    """Find a contact by spoken name with fuzzy matching."""
    normalized = normalize_name(spoken_name)
    if not normalized:
        return ContactMatchResult(match_type="none", spoken_name=spoken_name)

    result = await db.execute(
        select(Contact).where(Contact.business_id == business_id)
    )
    contacts = list(result.scalars().all())

    if not contacts:
        return ContactMatchResult(match_type="none", spoken_name=spoken_name)

    # 1. Exact match on normalized name
    for c in contacts:
        if c.name_normalized == normalized:
            return ContactMatchResult(match_type="exact", contact=c, spoken_name=spoken_name)

    # 2. Contains match
    contains_matches = []
    for c in contacts:
        if normalized in c.name_normalized or c.name_normalized in normalized:
            contains_matches.append(c)

    if len(contains_matches) == 1:
        return ContactMatchResult(
            match_type="fuzzy", contact=contains_matches[0], spoken_name=spoken_name
        )

    # 3. Similarity match
    scored = []
    for c in contacts:
        ratio = SequenceMatcher(None, normalized, c.name_normalized).ratio()
        if ratio > 0.75:
            scored.append((c, ratio))

    scored.sort(key=lambda x: x[1], reverse=True)

    if len(scored) == 1:
        return ContactMatchResult(
            match_type="fuzzy", contact=scored[0][0], spoken_name=spoken_name
        )
    if len(scored) > 1:
        # Check if top match is significantly better
        if scored[0][1] - scored[1][1] > 0.15:
            return ContactMatchResult(
                match_type="fuzzy", contact=scored[0][0], spoken_name=spoken_name
            )
        return ContactMatchResult(
            match_type="multiple",
            contacts=[s[0] for s in scored[:5]],
            spoken_name=spoken_name,
        )

    # Also check contains matches if we have multiple
    if len(contains_matches) > 1:
        return ContactMatchResult(
            match_type="multiple", contacts=contains_matches[:5], spoken_name=spoken_name
        )

    return ContactMatchResult(match_type="none", spoken_name=spoken_name)


async def create_contact(
    business_id: UUID,
    name: str,
    contact_type: str = "customer",
    phone_number: str | None = None,
    db: AsyncSession = None,
) -> Contact:
    """Create a new contact."""
    contact = Contact(
        business_id=business_id,
        name=name,
        name_normalized=normalize_name(name),
        phone_number=phone_number,
        contact_type=contact_type,
    )
    db.add(contact)
    await db.flush()
    return contact


async def add_phone_to_contact(
    contact_id: UUID, phone_number: str, db: AsyncSession
):
    """Add phone number to existing contact."""
    result = await db.execute(select(Contact).where(Contact.id == contact_id))
    contact = result.scalar_one_or_none()
    if contact:
        contact.phone_number = phone_number
        await db.flush()
