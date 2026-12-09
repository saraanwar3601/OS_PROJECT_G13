"""
/****************************************************************
 Classes SocialActivity (abstract), LowEnergyActivity,
         MediumEnergyActivity, HighEnergyActivity
 Implemented by: NUR SARA AISYAH (108409)  -- Social module
 Class diagram : SocialActivity
                   -title: str  -place: str  -duration_min: int  -cost: float
                   +suitable_for(energy)  +describe()  +to_dict()
                   +is_affordable(budget)
                 LowEnergyActivity     suitable_for(): energy <= 2
                 MediumEnergyActivity  suitable_for(): energy == 3
                 HighEnergyActivity    suitable_for(): energy >= 4
 Purpose : SocialModule is COMPOSED of SocialActivity objects. The module
           asks every activity suitable_for(energy) and each subclass
           answers by its own rule (POLYMORPHISM).
 AI Usage: <list the prompts you used, as the brief requires>
****************************************************************/
"""
from abc import ABC, abstractmethod


class SocialActivity(ABC):
    LEVEL = ""

    def __init__(self, title, place, duration_min, cost=0.0):
        self.__title = title
        self.__place = place
        self.__duration_min = int(duration_min)
        self.__cost = float(cost)

    # ------------------------------------------------------------ encapsulated attributes
    @property
    def title(self):
        return self.__title

    @property
    def place(self):
        return self.__place

    @property
    def duration_min(self):
        return self.__duration_min

    @property
    def cost(self):
        return self.__cost

    # ------------------------------------------------------------ behaviour
    @abstractmethod
    def suitable_for(self, energy):
        """True if this activity fits the user's social energy (1-5)."""

    def describe(self):
        price = "free" if self.__cost == 0 else f"RM{self.__cost:.0f}"
        return f"{self.__title} @ {self.__place} (~{self.__duration_min} min, {price})"

    def to_dict(self):
        return {
            "title": self.__title,
            "place": self.__place,
            "duration_min": self.__duration_min,
            "cost": self.__cost,
            "level": self.LEVEL,
        }

    def is_affordable(self, budget):
        """True if the activity costs no more than the budget (in RM)."""
        return self.__cost <= budget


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
        LowEnergyActivity("Virtual check-in call", "Online", 15, 0),
        LowEnergyActivity("Quick walk with one friend", "Campus lake", 15, 0),
        LowEnergyActivity("Send a voice note to a friend", "Anywhere", 5, 0),
        MediumEnergyActivity("Study session together", "Library", 60, 0),
        MediumEnergyActivity("Cheap kopi after class", "Local cafe", 45, 6),
        MediumEnergyActivity("Cook a simple meal together", "Hostel kitchen", 60, 10),
        HighEnergyActivity("Night market food hunt", "Night market", 90, 10),
        HighEnergyActivity("Badminton session", "Campus court", 60, 5),
        HighEnergyActivity("Join a club event", "Student centre", 120, 0),
    ]
