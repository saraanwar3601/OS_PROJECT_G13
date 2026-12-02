"""
/****************************************************************
 Class SocialModule  ("Bond & Connect" - SRS Module 4)
 Implemented by: <Member 4 Name> (<Matric 4>)
 Superclass    : HealthModule (INHERITANCE)
 Class diagram : -friends: Friend[]  -activities: SocialActivity[]
                 -mood: str  -energy: int
                 +add_friend(name, interval_days=7) +modify_friend()
                 +delete_friend() +find_friend(str | int) +check_in(mood)
                 +suggest_outing() +get_icebreaker() +describe()
                 +overdue_friends() +calculate_score() +show_menu()
                 +save_to_json()
 Composition   : SocialModule 1 <>-- 0..* Friend
                 SocialModule 1 <>-- 0..* SocialActivity
 Overloaded    : add_friend(str | Friend), find_friend(str | int),
                 check_in(str mood | int level)
 Overridden    : calculate_score, show_menu, save_to_json, describe
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import random
from functools import singledispatchmethod

from youthvital.models.friend import Friend
from youthvital.models.health_module import HealthModule
from youthvital.models.social_activity import default_activities
from youthvital.utils import to_int, today_str, trace


class SocialModule(HealthModule):
    MOODS = {"Lonely": 30, "Exhausted": 40, "Normal": 70, "Socially Energized": 100}
    MOOD_LEVELS = ["Lonely", "Exhausted", "Normal", "Socially Energized"]     # check_in(int 1-4)
    ICEBREAKERS = ["What's one small win you had this week?", "Which song is on repeat for you lately?",
                   "If you could teleport anywhere for lunch, where?", "What's a skill you want to learn this sem?",
                   "What's the best cheap food spot near campus?"]

    def __init__(self, database, developer, matric):
        super().__init__("social", "Bond & Connect", database, developer, matric)
        self.__friends = []                         # composition: list[Friend]
        self.__activities = default_activities()    # composition: list[SocialActivity]
        self.__mood = ""
        self.__energy = 3
        self.__check_in_day = ""
        self.__load()

    # ------------------------------------------------------------ properties
    @property
    def friends(self):
        return list(self.__friends)

    @property
    def activities(self):
        return list(self.__activities)

    @property
    def mood(self):
        return self.__mood

    @property
    def energy(self):
        return self.__energy

    @property
    def check_in_day(self):
        return self.__check_in_day

    # ------------------------------------------------------------ JSON
    def __load(self):
        self.__friends = [Friend.from_dict(f) for f in self._database.read("social", "friends", [])]
        state = self._database.read("social", "check_in", {})
        self.__mood = state.get("mood", "")
        self.__energy = state.get("energy", 3)
        self.__check_in_day = state.get("day", "")

    def save_to_json(self):
        self._database.write("social", "friends", [f.to_dict() for f in self.__friends])
        self._database.write("social", "check_in", {"mood": self.__mood, "energy": self.__energy,
                                                    "day": self.__check_in_day})
        self._database.write("shared", "social_energy", self.__energy)
        trace(self, "save_to_json", f"{len(self.__friends)} friends, mood={self.__mood}")

    # ------------------------------------------------------------ CHECK-IN (overloaded, FR-4.1)
    @singledispatchmethod
    def check_in(self, mood, energy=3):
        raise TypeError("check_in() accepts a mood name (str) or a level 1-4 (int).")

    @check_in.register(str)
    def _(self, mood, energy=3):
        if mood not in self.MOODS:
            raise ValueError("Please choose how you feel from the list.")
        self.__mood = mood
        self.__energy = to_int(energy, "Social energy", 1, 5)
        self.__check_in_day = today_str()
        self.save_to_json()
        trace(self, "check_in", f"(str) {mood}, energy {self.__energy}")
        return self.calculate_score()

    @check_in.register(int)
    def _(self, mood, energy=3):
        if not 1 <= mood <= 4:
            raise ValueError("Mood level must be 1 (Lonely) to 4 (Socially Energized).")
        trace(self, "check_in", f"(int) level {mood}")
        return self.check_in(self.MOOD_LEVELS[mood - 1], energy)

    # ------------------------------------------------------------ FRIENDS (FR-4.2)
    @singledispatchmethod
    def add_friend(self, name, interval_days=7):
        raise TypeError("add_friend() accepts a name (str) or a Friend object.")

    @add_friend.register(str)
    def _(self, name, interval_days=7):
        trace(self, "add_friend", f"(str) {name}")
        return self.add_friend(Friend(name, interval_days))

    @add_friend.register(Friend)
    def _(self, name, interval_days=7):
        friend = name
        for existing in self.__friends:
            if existing.name.lower() == friend.name.lower():
                raise ValueError(f"{existing.name} is already in your friend list.")
        self.__friends.append(friend)
        self.save_to_json()
        trace(self, "add_friend", f"(Friend) {friend.name}")
        return friend

    def modify_friend(self, name, interval_days):
        friend = self.__require(name)
        friend.interval_days = interval_days
        self.save_to_json()
        trace(self, "modify_friend", f"{friend.name} every {friend.interval_days} days")
        return friend

    def delete_friend(self, name):
        friend = self.__require(name)
        self.__friends.remove(friend)
        self.save_to_json()
        trace(self, "delete_friend", friend.name)
        return True

    def mark_contacted(self, name):
        """(added) Friend.mark_contacted() + save."""
        friend = self.__require(name)
        friend.mark_contacted()
        self.save_to_json()
        trace(self, "mark_contacted", friend.name)
        return friend

    @singledispatchmethod
    def find_friend(self, query):
        raise TypeError("find_friend() accepts a str name or an int list position.")

    @find_friend.register(str)
    def _(self, query):
        return next((f for f in self.__friends if f.name.lower() == query.lower().strip()), None)

    @find_friend.register(int)
    def _(self, query):
        return self.__friends[query - 1] if 1 <= query <= len(self.__friends) else None

    def __require(self, name):
        friend = self.find_friend(name)
        if friend is None:
            raise KeyError(f"Friend '{name}' was not found.")
        return friend

    def overdue_friends(self):
        return [f for f in self.__friends if f.is_overdue()]

    # ------------------------------------------------------------ FR-4.3 outings + icebreakers
    def suggest_outing(self):
        """Activities whose suitable_for(energy) is True - polymorphic call on each SocialActivity."""
        matches = [a for a in self.__activities if a.suitable_for(self.__energy)]
        trace(self, "suggest_outing", f"energy {self.__energy}: {len(matches)} matches")
        return matches

    def get_icebreaker(self):
        return random.choice(self.ICEBREAKERS)

    # ------------------------------------------------------------ overridden
    def calculate_score(self, day=None):
        """60% mood + 40% connection (friends kept in touch; energy if no friends yet)."""
        if not self.__mood:
            return self._set_score(0)
        mood_part = self.MOODS[self.__mood]
        if self.__friends:
            connection = 100 * sum(1 for f in self.__friends if not f.is_overdue()) / len(self.__friends)
        else:
            connection = self.__energy * 20
        return self._set_score(0.6 * mood_part + 0.4 * connection)

    def show_menu(self):
        return self._print_menu(["Check In", "Add Friend", "Modify Friend", "Delete Friend", "Find Friend",
                                 "Mark Contacted", "Suggest Outing", "Get Icebreaker"])

    def describe(self):
        return f"{super().describe()} | {self.summary()}"

    def summary(self):
        mood = self.__mood or "No check-in"
        return f"{mood}  |  {len(self.overdue_friends())} friend(s) to ping"

    def advice(self):
        overdue = self.overdue_friends()
        if overdue:
            return f"You might be losing touch with {overdue[0].name} - send them a message today."
        if not self.__mood:
            return "Do a quick mood check-in to see your Connect score."
        options = self.suggest_outing()
        return f"Try: {options[0].describe()}" if options else "Take some time for yourself today."
