"""
/****************************************************************
 Classes SleepLog (abstract), NightSleepLog, NapLog
 Implemented by: Azizah Hana Binti Abdul Hafiz (102460)  -- Sleep module
 Class diagram : SleepLog: -log_id -day -bed_time -wake_time
                           -quality (1-5) -screen_free_min: int
                           +hours() +counted_hours() +describe() +to_dict()
                 NightSleepLog  counted_hours() = hours
                 NapLog         counted_hours() = hours x 0.5
 Purpose : SleepModule is COMPOSED of SleepLog objects. Subclasses
           OVERRIDE counted_hours() and describe().
 AI Usage: Used Claude (Anthropic) for the SleepLog design: abstract class with
 NightSleepLog and NapLog subclasses (counted_hours override). Used: the class
 structure and method names. Changed by me: checked the code against our class
 diagram and aligned the names. Reviewed and tested by me against TC-S01 to TC-S04.
****************************************************************/
"""
from abc import ABC, abstractmethod

from youthvital.utils import check_day, parse_time, to_int


class SleepLog(ABC):
    TYPE = "Sleep"

    def __init__(self, log_id, day, bed_time, wake_time, quality, screen_free_min=0):
        parse_time(bed_time)
        parse_time(wake_time)
        self.__log_id = int(log_id)
        self.__day = check_day(day)
        self.__bed_time = str(bed_time).strip()
        self.__wake_time = str(wake_time).strip()
        self.__quality = to_int(quality, "Sleep quality", 1, 5)
        self.__screen_free_min = to_int(screen_free_min, "Screen-free minutes", 0, 240)
        if self.hours() > 16:
            raise ValueError("Sleep longer than 16 hours looks wrong - please check the times.")

    @property
    def log_id(self):
        return self.__log_id

    @property
    def day(self):
        return self.__day

    @property
    def bed_time(self):
        return self.__bed_time

    @property
    def wake_time(self):
        return self.__wake_time

    @property
    def quality(self):
        return self.__quality

    @property
    def screen_free_min(self):
        return self.__screen_free_min

    def hours(self):
        bh, bm = parse_time(self.__bed_time)
        wh, wm = parse_time(self.__wake_time)
        minutes = (wh * 60 + wm) - (bh * 60 + bm)
        if minutes <= 0:
            minutes += 24 * 60          # slept past midnight
        return round(minutes / 60, 2)

    @abstractmethod
    def counted_hours(self):
        """Hours that count towards the sleep target."""

    def describe(self):
        return (f"#{self.__log_id} {self.__day} {self.__bed_time}-{self.__wake_time} "
                f"{self.hours()}h quality {self.__quality}/5")

    def to_dict(self):
        return {"log_id": self.__log_id, "day": self.__day, "bed_time": self.__bed_time,
                "wake_time": self.__wake_time, "quality": self.__quality,
                "screen_free_min": self.__screen_free_min, "type": self.TYPE}

    @staticmethod
    def create(log_type, log_id, day, bed_time, wake_time, quality, screen_free_min=0):
        classes = {NightSleepLog.TYPE: NightSleepLog, NapLog.TYPE: NapLog}
        if log_type not in classes:
            raise ValueError("Please choose Night sleep or Nap.")
        return classes[log_type](log_id, day, bed_time, wake_time, quality, screen_free_min)

    @staticmethod
    def from_dict(raw):
        return SleepLog.create(raw["type"], raw["log_id"], raw["day"], raw["bed_time"], raw["wake_time"],
                               raw["quality"], raw.get("screen_free_min", 0))


class NightSleepLog(SleepLog):
    TYPE = "Night sleep"

    def counted_hours(self):
        return self.hours()

    def describe(self):
        return "Night: " + super().describe()


class NapLog(SleepLog):
    TYPE = "Nap"

    def counted_hours(self):
        return round(self.hours() * 0.5, 2)

    def describe(self):
        return f"Nap: {super().describe()} (counts {self.counted_hours()}h)"


LOG_TYPES = [NightSleepLog.TYPE, NapLog.TYPE]
