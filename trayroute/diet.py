"""Diet rules by condition.

A patient can have several conditions. A meal is allowed only when it
satisfies every one of them.
"""

CONDITIONS = (
    "diabetes",
    "kidney",
    "heart",
    "coeliac",
    "soft_diet",
    "nut_allergy",
    "dairy_allergy",
)

REQUIRED_TAGS = {
    "diabetes": ("low_sugar",),
    "kidney": ("low_potassium", "low_salt"),
    "heart": ("low_salt", "low_fat"),
    "coeliac": ("gluten_free",),
    "soft_diet": ("soft",),
}

FORBIDDEN_ALLERGENS = {
    "nut_allergy": "nuts",
    "dairy_allergy": "dairy",
}

MEAL_TAGS = ("low_sugar", "low_potassium", "low_salt", "low_fat", "gluten_free", "soft")
ALLERGENS = ("nuts", "dairy")


def broken_rules(patient, meal):
    broken = []
    for condition in sorted(patient.conditions):
        if condition not in CONDITIONS:
            broken.append("Unknown condition %s." % condition)
            continue
        for tag in REQUIRED_TAGS.get(condition, ()):
            if tag not in meal.tags:
                broken.append("%s needs %s, %s is not." % (condition, tag, meal.name))
        allergen = FORBIDDEN_ALLERGENS.get(condition)
        if allergen and allergen in meal.allergens:
            broken.append("%s: %s contains %s." % (condition, meal.name, allergen))
    return broken


def meal_allowed(patient, meal):
    return not broken_rules(patient, meal)


def allowed_meals(patient, menu):
    return [meal for meal in menu if meal_allowed(patient, meal)]
