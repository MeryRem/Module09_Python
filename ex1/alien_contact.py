from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, ValidationError, model_validator


class ContactType(str, Enum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(min_length=5, max_length=15)
    timestamp: datetime
    location: str = Field(min_length=3, max_length=100)
    contact_type: ContactType
    signal_strength: float = Field(ge=0.0, le=10.0)
    duration_minutes: int = Field(ge=1, le=1440)
    witness_count: int = Field(ge=1, le=100)
    message_received: Optional[str] = Field(default=None, max_length=500)
    is_verified: bool = False

    @model_validator(mode="after")
    def check_business_rules(self):
        if not self.contact_id.startswith("AC"):
            raise ValueError('Contact ID must start with "AC"')

        if self.contact_type == ContactType.PHYSICAL and not self.is_verified:
            raise ValueError("Physical contact reports must be verified")

        if self.contact_type == ContactType.TELEPATHIC and self.witness_count < 3:
            raise ValueError("Telepathic contact requires at least 3 witnesses")

        if self.signal_strength > 7.0 and not self.message_received:
            raise ValueError("Strong signals (> 7.0) should include received messages")

        return self


def show_error(title: str, data: dict) -> None:
    print(f"\n{title}")
    try:
        AlienContact(**data)
    except ValidationError as e:
        msg = e.errors()[0]["msg"].replace("Value error, ", "")
        print(f"Error: {msg}")


def main() -> None:
    print("Alien Contact Log Validation")
    print("=" * 38)

    valid = AlienContact(
        contact_id="AC_2024_001",
        timestamp=datetime(2024, 5, 1, 22, 30),
        location="Area 51, Nevada",
        contact_type=ContactType.RADIO,
        signal_strength=8.5,
        duration_minutes=45,
        witness_count=5,
        message_received="Greetings from Zeta Reticuli",
    )
    print("Valid contact report:")
    print(f"ID: {valid.contact_id}")
    print(f"Type: {valid.contact_type.value}")
    print(f"Location: {valid.location}")
    print(f"Signal: {valid.signal_strength}/10")
    print(f"Duration: {valid.duration_minutes} minutes")
    print(f"Witnesses: {valid.witness_count}")
    print(f"Message: '{valid.message_received}'")
    print("=" * 38)

    base = {
        "contact_id": "AC_2024_002",
        "timestamp": datetime(2024, 5, 2, 3, 15),
        "location": "Roswell, New Mexico",
        "contact_type": "radio",
        "signal_strength": 5.0,
        "duration_minutes": 30,
        "witness_count": 4,
    }

    show_error("Telepathic with few witnesses:",
               {**base, "contact_type": "telepathic", "witness_count": 2})
    show_error("Physical not verified:",
               {**base, "contact_type": "physical", "is_verified": False})
    show_error("Wrong ID:",
               {**base, "contact_id": "XX_2024_003"})
    show_error("Strong signal without message:",
               {**base, "signal_strength": 9.0})


if __name__ == "__main__":
    main()
