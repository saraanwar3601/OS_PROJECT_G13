"""
/****************************************************************
 Class Friend
 Implemented by: NUR SARA AISYAH (108409)  -- Social module
 Class diagram : -friend_id: int  -name: str  -interval_days: int
                 -last_contact: date
                 +mark_contacted(contact_date=None) +days_since_contact()
                 +is_overdue() +status_text() +to_dict()
                 (added: from_dict(), the reverse of to_dict(), so saved
                  friends can be loaded back from the JSON file)
 Purpose : One registered friend and how often the user wants to meet
           them (FR-4.2). SocialModule is COMPOSED of Friend objects.
 AI Usage: <list the prompts you used, as the brief requires>
****************************************************************/
"""
from datetime import date


class Friend:
    def __init__(self, name, interval_days=7, last_contact=None, friend_id=0):
        self.__friend_id = 0
        self.__name = ""
        self.__interval_days = 7
        self.__last_contact = last_contact or date.today()
        self.name = name                    # the setters check the values
        self.interval_days = interval_days
        self.friend_id = friend_id

    # ------------------------------------------------------------ encapsulated attributes
    @property
    def friend_id(self):
        return self.__friend_id

    @friend_id.setter
    def friend_id(self, value):
        value = int(value)
        if value < 0:
            raise ValueError("Friend id cannot be negative.")
        self.__friend_id = value

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        value = str(value).strip()
        if not value:
            raise ValueError("Friend name cannot be empty.")
        self.__name = value

    @property
    def interval_days(self):
        return self.__interval_days

    @interval_days.setter
    def interval_days(self, value):
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValueError("Interval must be a whole number of days.")
        if value < 1:
            raise ValueError("Interval must be at least 1 day.")
        self.__interval_days = value

    @property
    def last_contact(self):
        return self.__last_contact

    # ------------------------------------------------------------ behaviour
    def mark_contacted(self, contact_date=None):
        """Record a meeting or call (today unless a date is given)."""
        self.__last_contact = contact_date or date.today()

    def days_since_contact(self):
        return (date.today() - self.__last_contact).days

    def is_overdue(self):
        return self.days_since_contact() > self.__interval_days

    def status_text(self):
        """Short text for the Status column of the friends table."""
        days_left = self.__interval_days - self.days_since_contact()
        if days_left < 0:
            return f"Overdue by {-days_left} day{'' if days_left == -1 else 's'}"
        if days_left == 0:
            return "Due today"
        return f"OK - {days_left} day{'' if days_left == 1 else 's'} left"

    def to_dict(self):
        return {
            "friend_id": self.__friend_id,
            "name": self.__name,
            "interval_days": self.__interval_days,
            "last_contact": self.__last_contact.isoformat(),
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild a Friend from to_dict() output (friend_id may be missing in old saves)."""
        return cls(data["name"], data["interval_days"],
                   date.fromisoformat(data["last_contact"]),
                   data.get("friend_id", 0))

    def __str__(self):
        return f"{self.__name} (every {self.__interval_days} days)"
