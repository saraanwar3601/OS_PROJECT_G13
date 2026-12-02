"""
/****************************************************************
 Classes SocialActivity (abstract), LowEnergyActivity,
         MediumEnergyActivity, HighEnergyActivity
 Implemented by: <Member 4 Name> (<Matric 4>)  -- Social module
 Class diagram : SocialActivity: +suitable_for(energy) +describe()
                 LowEnergyActivity     suitable_for(): energy <= 2
                 MediumEnergyActivity  suitable_for(): energy == 3
                 HighEnergyActivity    suitable_for(): energy >= 4
                 (added attributes: -title -place -duration_min, so each
                  activity has something to show)
 Purpose : SocialModule is COMPOSED of SocialActivity objects. The
           module asks every activity suitable_for(energy) - each
           subclass answers differently (POLYMORPHISM).
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
from abc import ABC, abstractmethod


class SocialActivity(ABC):
    LEVEL = ""

    def __init__(self, title, place, duration_min):
        self.__title = title
        self.__place = place
        self.__duration_min = int(duration_min)

    @property
    def title(self):
        return self.__title

    @property
    def place(self):
        return self.__place

    @property
    def duration_min(self):
        return self.__duration_min

    @abstractmethod
    def suitable_for(self, energy):
        """True if this activity fits the user's social energy (1-5)."""

    def describe(self):
        return f"{self.__title} @ {self.__place} (~{self.__duration_min} min)"


class LowEnergyActivity(SocialActivity):
    LEVEL = "Low"

    def suitable_for(self, energy):
        return energy <= 2

    def describe(self):
        return "Low-key: " + super().describe()


class MediumEnergyActivity(SocialActivity):
    LEVEL = "Medium"

    def suitable_for(self, energy):
        return energy == 3

    def describe(self):
        return "Chill: " + super().describe()


class HighEnergyActivity(SocialActivity):
    LEVEL = "High"

    def suitable_for(self, energy):
        return energy >= 4

    def describe(self):
        return "Go big: " + super().describe()


def default_activities():
    """The activity catalogue owned by SocialModule (FR-4.3 low-pressure outings)."""
    return [
        LowEnergyActivity("Virtual check-in call", "Online", 15),
        LowEnergyActivity("Quick walk with one friend", "Campus lake", 15),
        LowEnergyActivity("Send a voice note to a friend", "Anywhere", 5),
        MediumEnergyActivity("Study session together", "Library", 60),
        MediumEnergyActivity("Cheap kopi after class", "Local cafe", 45),
        MediumEnergyActivity("Cook a simple meal together", "Hostel kitchen", 60),
        HighEnergyActivity("Night market food hunt (RM10 budget)", "Night market", 90),
        HighEnergyActivity("Badminton session", "Campus court", 60),
        HighEnergyActivity("Join a club event", "Student centre", 120),
    ]
