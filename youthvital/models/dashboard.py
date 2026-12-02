"""
/****************************************************************
 Class Dashboard
 Implemented by: All members (integration)
 Class diagram : -modules: HealthModule[]  -database: JSONDatabase
                 +show_dashboard() +vitality_score() +weakest_module()
 Aggregation   : Dashboard <>-- HealthModule (4 modules)
 Purpose : Combines the 4 modules with the SRS formula
             Vitality = Food*0.25 + Sleep*0.25 + Movement*0.25 + Connection*0.25
           It only calls the HealthModule interface (calculate_score,
           describe) - it never needs to know which subclass it is
           talking to (POLYMORPHISM + low coupling).
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
from youthvital.utils import trace


class Dashboard:
    WEIGHT = 0.25

    def __init__(self, modules, database):
        self.__modules = list(modules)      # aggregation: HealthModule[]
        self.__database = database

    @property
    def modules(self):
        return list(self.__modules)

    @property
    def database(self):
        return self.__database

    def get_module(self, key):
        """(added) find a module by its key, e.g. 'food'."""
        return next(m for m in self.__modules if m.key == key)

    def vitality_score(self):
        score = round(sum(m.calculate_score() * self.WEIGHT for m in self.__modules))
        self.__database.write("shared", "vitality_score", score)
        trace(self, "vitality_score", str(score))
        return score

    def weakest_module(self):
        return min(self.__modules, key=lambda m: m.calculate_score())

    @staticmethod
    def grade(score):
        if score >= 80:
            return "Thriving"
        if score >= 60:
            return "Balanced"
        if score >= 40:
            return "Getting there"
        return "Needs attention"

    def show_dashboard(self):
        """Returns a summary dict and prints it (used by the GUI and the console driver)."""
        data = {m.key: m.calculate_score() for m in self.__modules}
        data["vitality"] = self.vitality_score()
        print("=" * 52)
        for m in self.__modules:
            print(f"  {m.name:<16} {m.score:>5.1f}%   {m.summary()}")
        print(f"  VITALITY SCORE   {data['vitality']:>5}%   ({self.grade(data['vitality'])})")
        print(f"  Weakest module:  {self.weakest_module().name}")
        print("=" * 52)
        return data
