from .models_oop import DeliveryShift,EVShiftSummary

def validate_and_create_shift(platform, zone, orders_count, base_pay, tips=0.0, ev_rent=0.0, battery_swap=0.0):
    try:
        platform = str(platform).strip()
        zone = str(zone).strip()

        if platform not in DeliveryShift.SUPPORTED_PLATFORMS:
            raise ValueError(f"Unsupported platform '{platform}'. Choose from {sorted(DeliveryShift.SUPPORTED_PLATFORMS)}.")

        if not zone:
            raise ValueError("Delivery zone cannot be empty.")

        oreders_val = int(orders_count)
        base_val = float(base_pay)
        tips_val = float(tips or 0.0)
        rent_val = float(ev_rent or 0.0)
        swap_val = float(battery_swap or 0.0)

        if oreders_val < 0 or base_val < 0 or tips_val < 0 or rent_val < 0 or swap_val < 0:
            raise ValueError("Oredrs count and monetary amounts cannot be negative.")

        return EVShiftSummary(
            platform=platform,
            zone=zone,
            orders_count=oreders_val,
            base_pay=base_val,
            tips=tips_val,
            ev_rent=rent_val,
            battery_swap=swap_val,
        )

    except (ValueError,TypeError) as exc:
        raise ValueError(f"Invalid Shift Data: {exc}") from exc


def filter_high_profit_shifts(shifts,min_profit=500.0):
    return list(filter(lambda s: float(s.net_profit) >= float(min_profit),shifts))

def get_unique_zones(shifts):
    return sorted({s.zone.strip().title() for s in shifts if s.zone})

def get_platform_summary(shifts):

    summary = {}
    for shift in shifts:
        plat = shift.platform
        if plat not in summary:
           summary[plat] = {"platform": plat, "shifts": 0, "orders": 0, "net_profit": 0.0}
        summary[plat]["shifts"] += 1
        summary[plat]["orders"] += int(shift.orders_count)
        summary[plat]["net_profit"] = round(summary[plat]["net_profit"] + float(shift.net_profit), 2)
    return list(summary.values())

