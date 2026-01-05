import json
from datetime import date
import datetime
import time


lav = 0.0550
høj = 0.1650
spids = 0.3299 

nettarif = 0.0610
systemtarif = 0.0740

class SolisPricePlan():
    def __init__(self, date_start):
        self.DayPrices = []
        self.start_date = date_start
        self.this_year = 2026
        self.week_start = ""
        self.week_end = ""
        self.dateRules = []
        
    def DateRules(self, start, end, dayRules):
        dateRules = {
            "startDate": start,
            "endDate":end,
            "activeDay":"All",
            "dayRules": dayRules
        }
        return dateRules    

    def DayRule(self, price, start, end):
        rule = {
            "startDaytime": start,
            "endDaytime": end,
            "priceRules": [
                {
                "price": 0,
                "priceTop": 0,
                "priceOffset1": 0,
                "priceOffset2": price + nettarif + systemtarif,
                "priceCoefficient1": 1
                }
            ]
        }
        return rule
    
    def ResetWeekDates(self):
        self.week_start = ""
        self.week_end = ""
    
    def BuildWeekdays(self):
        day_rule = []
        day_rule.append(self.DayRule(lav, "00:00:00", "06:00:00"))
        day_rule.append(self.DayRule(spids, "06:00:00", "21:00:00"))
        day_rule.append(self.DayRule(høj, "21:00:00", "00:00:00"))
        return self.DateRules(self.week_start, self.week_end, day_rule)
        
    def BuildWeekends(self):
        day_rule = []
        day_rule.append(self.DayRule(lav, "00:00:00", "06:00:00"))
        day_rule.append(self.DayRule(høj, "06:00:00", "00:00:00"))
        return self.DateRules(self.week_start, self.week_end, day_rule)

    def BuildWeeks(self):
        date_time = datetime.datetime.strptime(f"{self.start_date};{self.this_year}", "%d-%m;%Y")
        self.week_start = self.start_date
        for day in range(0, 31):            
            if date_time.year > self.this_year:
                date_time += datetime.timedelta(days=-1)
                self.week_end = date_time.strftime("%m-%d")
                if date_time.weekday() < 5:
                    self.dateRules.append(self.BuildWeekdays())
                    self.ResetWeekDates()
                else:
                    self.dateRules.append(self.BuildWeekends())
                    self.ResetWeekDates()
                break

            if date_time.weekday() == 1 or date_time.weekday() == 2 or date_time.weekday() == 3 or date_time.weekday() == 4 or date_time.weekday() == 0:
                if date_time.weekday() == 0:
                    self.week_start = date_time.strftime("%m-%d")
                elif date_time.weekday() == 4:
                    self.week_end = date_time.strftime("%m-%d")

                    self.dateRules.append(self.BuildWeekdays())
                    self.ResetWeekDates()

            elif date_time.weekday() == 5 or date_time.weekday() == 6:
                if date_time.weekday() == 5:
                    self.week_start = date_time.strftime("%m-%d")
                elif date_time.weekday() == 6:
                    self.week_end = date_time.strftime("%m-%d")

                    self.dateRules.append(self.BuildWeekends())
                    self.ResetWeekDates()
            date_time += datetime.timedelta(days=1)


    def BuildPayLoad(self):
        with open('payload.json') as f:
            d = json.load(f)
            d["importPriceConf"]["groups"][0]["dateRules"] = self.dateRules
            d["localTime"] = str(int(time.time()))
            print(json.dumps(d))

if __name__ == "__main__":
    day = SolisPricePlan("01-01")
    day.BuildWeeks()
    day.BuildPayLoad()
