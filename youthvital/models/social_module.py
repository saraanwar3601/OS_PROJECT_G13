"""
/****************************************************************
 Class SocialModule  ("Bond & Connect" - SRS Module 4)
 Implemented by: NUR SARA AISYAH (108409)
 Superclass    : HealthModule (INHERITANCE)
 Class diagram : -friends: Friend[]  -activities: SocialActivity[]
                 -mood: str  -energy: int
                 +add_friend(name, interval_days=7) +modify_friend()
                 +delete_friend() +find_friend(str | int) +check_in(mood)
                 +suggest_outing() +get_icebreaker() +overdue_friends()
                 +calculate_score() +show_menu() +save_to_json() +describe()
 Composition   : SocialModule 1 <>-- 0..* Friend
                 SocialModule 1 <>-- 0..* SocialActivity
 Overloaded    : add_friend(str | Friend), find_friend(str | int),
                 check_in(str mood | int level), suggest_outing(max_cost=None)
 Overridden    : calculate_score, show_menu, save_to_json, describe
 AI Usage: <list the prompts you used, as the brief requires>
****************************************************************/
"""
import random
from functools import singledispatchmethod

from youthvital.models.friend import Friend
from youthvital.models.health_module import HealthModule
from youthvital.models.social_activity import default_activities
from youthvital.utils import today_str, trace


class SocialModule(HealthModule):
    # mood -> points for the score (FR-4.1)
    MOODS = {"Lonely": 30, "Exhausted": 40, "Normal": 70, "Socially Energized": 100}
    MOOD_LEVELS = ["Lonely", "Exhausted", "Normal", "Socially Energized"]      # check_in(int 1-4)
    # mood -> social energy 1-5 (used when the caller does not give an energy)
    MOOD_ENERGY = {"Exhausted": 1, "Lonely": 2, "Normal": 3, "Socially Energized": 5}
    ICEBREAKERS = ["What's one small win you had this week?",
                   "Which song is on repeat for you lately?",
                   "If you could teleport anywhere for lunch, where?",
                   "What's a skill you want to learn this sem?",
                   "What's the best cheap food spot near campus?"]

    def __init__(self, database, developer, matric):
        super().__init__("social", "Bond & Connect", database, developer, matric)
        self.__friends = []                         # composition: list[Friend]
        self.__activities = default_activities()    # composition: list[SocialActivity]
        self.__mood = ""
        self.__energy = 3
        self.__check_in_day = ""
        self.__load()

    # ------------------------------------------------------------ read-only properties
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

    # ------------------------------------------------------------ JSON (FR-4.4)
    def __load(self):
        saved = self._database.read("social", "friends", [])
        self.__friends = []
        for item in saved if isinstance(saved, list) else []:
            try:
                self.__friends.append(Friend.from_dict(item))
            except (KeyError, TypeError, ValueError):
                continue                            # skip a broken entry
        for friend in self.__friends:               # old saves had no friend_id
            if friend.friend_id == 0:
                friend.friend_id = self._next_id(self.__friends, "friend_id")

        state = self._database.read("social", "check_in", {})
        if isinstance(state, dict) and state.get("mood") in self.MOODS:
            self.__mood = state["mood"]
            energy = state.get("energy", 3)
            self.__energy = energy if isinstance(energy, int) and 1 <= energy <= 5 else 3
            self.__check_in_day = state.get("day", "")

    def __engagement(self):
        """Connection part of the score, 0-100: share of friends kept in touch."""
        if self.__friends:
            on_track = sum(1 for f in self.__friends if not f.is_overdue())
            return round(100 * on_track / len(self.__friends), 1)
        return self.__energy * 20                   # no friends yet: use the energy level

    def save_to_json(self):
        score = self.calculate_score()
        self._database.write("social", "friends", [f.to_dict() for f in self.__friends])
        self._database.write("social", "check_in", {"mood": self.__mood, "energy": self.__energy,
                                                    "day": self.__check_in_day})
        self._database.write("social", "wellbeing_score", score)
        self._database.write("social", "engagement_score", self.__engagement())
        self._database.write("shared", "social_energy", self.__energy)
        trace(self, "save_to_json", f"{len(self.__friends)} friends, mood={self.__mood or '-'}, score={score}")

    # ------------------------------------------------------------ CHECK-IN (overloaded, FR-4.1)
    @staticmethod
    def __valid_energy(value):
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValueError("Energy must be a whole number from 1 to 5.")
        if not 1 <= value <= 5:
            raise ValueError("Energy must be from 1 (drained) to 5 (very social).")
        return value

    @singledispatchmethod
    def check_in(self, mood, energy=None):
        raise TypeError("check_in() accepts a mood name (str) or a level 1-4 (int).")

    @check_in.register(str)
    def _(self, mood, energy=None):
        if mood not in self.MOODS:
            raise ValueError("Please choose how you feel from the list.")
        new_energy = self.MOOD_ENERGY[mood] if energy is None else self.__valid_energy(energy)
        self.__mood = mood
        self.__energy = new_energy
        self.__check_in_day = today_str()
        self.save_to_json()
        trace(self, "check_in", f"(str) {mood}, energy {self.__energy}")
        return self.calculate_score()

    @check_in.register(int)
    def _(self, mood, energy=None):
        if not 1 <= mood <= len(self.MOOD_LEVELS):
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
        if friend.friend_id == 0 or friend.friend_id in {f.friend_id for f in self.__friends}:
            friend.friend_id = self._next_id(self.__friends, "friend_id")
        self.__friends.append(friend)
        self.save_to_json()
        trace(self, "add_friend", f"(Friend) {friend.name} id {friend.friend_id}")
        return friend

    def modify_friend(self, who, interval_days, new_name=None):
        """Change a friend's interval (and optionally the name). `who` = name or id."""
        friend = self.__require(who)
        Friend(friend.name if new_name is None else new_name, interval_days)   # validates both
        if new_name is not None:
            for other in self.__friends:
                if other is not friend and other.name.lower() == str(new_name).strip().lower():
                    raise ValueError(f"{other.name} is already in your friend list.")
            friend.name = new_name
        friend.interval_days = interval_days
        self.save_to_json()
        trace(self, "modify_friend", f"{friend.name} every {friend.interval_days} days")
        return friend

    def delete_friend(self, who):
        friend = self.__require(who)
        self.__friends.remove(friend)
        self.save_to_json()
        trace(self, "delete_friend", friend.name)
        return True

    def mark_contacted(self, who):
        """(added) Friend.mark_contacted() and save."""
        friend = self.__require(who)
        friend.mark_contacted()
        self.save_to_json()
        trace(self, "mark_contacted", friend.name)
        return friend

    @singledispatchmethod
    def find_friend(self, query):
        raise TypeError("find_friend() accepts a str name or an int friend id.")

    @find_friend.register(str)
    def _(self, query):
        return next((f for f in self.__friends if f.name.lower() == query.lower().strip()), None)

    @find_friend.register(int)
    def _(self, query):
        return next((f for f in self.__friends if f.friend_id == query), None)

    def __require(self, who):
        friend = self.find_friend(who)
        if friend is None:
            raise KeyError(f"Friend '{who}' was not found.")
        return friend

    def overdue_friends(self):
        return [f for f in self.__friends if f.is_overdue()]

    # ------------------------------------------------------------ FR-4.3 outings + icebreakers
    def suggest_outing(self, max_cost=None):
        """Activities whose suitable_for(energy) is True (polymorphic call on each one).
        Optional max_cost (RM) keeps only the affordable ones."""
        matches = [a for a in self.__activities if a.suitable_for(self.__energy)]
        if max_cost is not None:
            matches = [a for a in matches if a.is_affordable(max_cost)]
        trace(self, "suggest_outing", f"energy {self.__energy}: {len(matches)} matches")
        return matches

    def get_icebreaker(self):
        return random.choice(self.ICEBREAKERS)

    # ------------------------------------------------------------ overridden from HealthModule
    def calculate_score(self, day=None):
        """60% mood + 40% connection. No check-in yet means no data (0)."""
        if not self.__mood:
            return self._set_score(0)
        return self._set_score(0.6 * self.MOODS[self.__mood] + 0.4 * self.__engagement())

    def show_menu(self):
        return self._print_menu(["Check In", "Add Friend", "Modify Friend", "Delete Friend", "Find Friend",
                                 "Mark Contacted", "Suggest Outing", "Get Icebreaker"])

    def describe(self):
        return f"{super().describe()} | {self.summary()}"

    # ------------------------------------------------------------ used by the Dashboard / GUI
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

























