class DeliveryShift:
    SUPPORTED_PLATFORMS = {"Zomato", "Zepto", "Swiggy", "Rapido", "Instamart", "Shadowfax"}

    def __init__(self , platform, zone, orders_count, base_pay, tips=0.0):
        self.platform = platform
        self.zone = zone
        self.orders_count = int(orders_count)
        self.base_pay = float(base_pay)
        self.tips = float(tips)

    def calculate_gross_earnings(self):
        return round (self.base_pay + self.tips,2)

    def calculate_target_bonus(self):
        if self.orders_count >= 15:
            return 300.0
        return 0.0

class EVShiftSummary(DeliveryShift):

    def __init__(self, platform, zone, orders_count, base_pay, tips=0.0, ev_rent=0.0, battery_swap=0.0):
        super().__init__(platform, zone, orders_count, base_pay, tips)
        self.ev_rent = float(ev_rent)
        self.battery_swap =  float(battery_swap)

    def calculate_ev_deductions(self):
        return round(self.ev_rent + self.battery_swap, 2)

    def calculate_net_profit(self):
        gross = self.calculate_gross_earnings()
        bonus = self.calculate_target_bonus()
        deductions = self.calculate_ev_deductions()
        return round((gross+bonus)-deductions, 2)