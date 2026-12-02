"""
/****************************************************************
 Class Friend
 Implemented by: <Member 4 Name> (<Matric 4>)  -- Social module
 Class diagram : -name: str  -interval_days: int  -last_contact: date
                 +mark_contacted(contact_date=None) +days_since_contact()
                 +is_overdue() +to_dict()
 Purpose : A close friend for the Friendship Connection Pinger
           (FR-4.2). SocialModule is COMPOSED of Friend objects.
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
from datetime import date

from youthvital.utils import check_day, parse_date, to_int, today_str


class Friend:
    def __init__(self, name, interval_days=7, last_contact=None):
        if not str(name).strip():
            raise ValueError("Friend name cannot be empty.")
        self.__name = str(name).strip()
        self.__interval_days = to_int(interval_days, "Interval (days)", 1, 90)
        self.__last_contact = check_day(last_contact or today_str())

    @property
    def name(self):
        return self.__name

    @property
    def interval_days(self):
        return self.__interval_days

    @interval_days.setter
    def interval_days(self, value):
        self.__interval_days = to_int(value, "Interval (days)", 1, 90)

    @property
    def last_contact(self):
        return self.__last_contact

    def mark_contacted(self, contact_date=None):
        self.__last_contact = check_day(contact_date or today_str())

    def days_since_contact(self):
        return (date.today() - parse_date(self.__last_contact)).days

    def is_overdue(self):
        return self.days_since_contact() > self.__interval_days

    def status_text(self):
        days = self.days_since_contact()
        return f"Losing touch ({days} days)" if self.is_overdue() else f"OK ({days}/{self.__interval_days} days)"

    def to_dict(self):
        return {"name": self.__name, "interval_days": self.__interval_days, "last_contact": self.__last_contact}

    @classmethod
    def from_dict(cls, raw):
        return cls(raw["name"], raw.get("interval_days", 7), raw.get("last_contact"))
