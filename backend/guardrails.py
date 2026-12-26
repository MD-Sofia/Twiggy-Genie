def check_diet(dish, diet=None):
    if not diet:
        return True

    return dish["veg_type"].lower() == diet.lower()


def check_allergens(dish, excluded_allergens=None):
    if not excluded_allergens:
        return True

    allergens = {
        item.lower().strip()
        for item in dish.get("allergens", [])
    }

    excluded = {
        item.lower().strip()
        for item in excluded_allergens
    }

    return not bool(allergens & excluded)


def check_budget(dish, max_price=None):
    if max_price is None:
        return True

    return dish["price"] <= max_price


def check_spice(dish, min_spice=None):
    if min_spice is None:
        return True

    return dish["spice_level"] >= min_spice


def check_jain(dish, jain_only=False):
    if not jain_only:
        return True

    return dish.get("jain_friendly", False)


def is_eligible(
    dish,
    diet=None,
    excluded_allergens=None,
    max_price=None,
    min_spice=None,
    jain_only=False
):
    return (
        check_diet(dish, diet)
        and check_allergens(dish, excluded_allergens)
        and check_budget(dish, max_price)
        and check_spice(dish, min_spice)
        and check_jain(dish, jain_only)
    )