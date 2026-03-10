"""Nutrition and diet planning service for Indian dietary context."""
from dataclasses import dataclass, field
from typing import List, Dict, Optional


# Region-specific nutrition data (Indian foods)
INDIAN_FOODS_NUTRITION = {
    # Cereals & Millets
    "roti": {"cal": 120, "protein": 3.5, "iron": 1.2, "fiber": 2.0, "category": "cereal"},
    "rice": {"cal": 130, "protein": 2.7, "iron": 0.2, "fiber": 0.4, "category": "cereal"},
    "bajra_roti": {"cal": 110, "protein": 3.3, "iron": 2.8, "fiber": 3.5, "category": "millet"},
    "jowar_roti": {"cal": 105, "protein": 3.1, "iron": 2.6, "fiber": 3.0, "category": "millet"},
    "ragi_mudde": {"cal": 100, "protein": 2.2, "iron": 3.9, "fiber": 3.6, "category": "millet"},
    "daliya": {"cal": 120, "protein": 4.0, "iron": 1.5, "fiber": 5.0, "category": "cereal"},

    # Pulses & Legumes
    "dal_moong": {"cal": 100, "protein": 7.0, "iron": 1.5, "fiber": 3.0, "category": "pulse"},
    "dal_masoor": {"cal": 110, "protein": 8.0, "iron": 2.2, "fiber": 3.5, "category": "pulse"},
    "chana_dal": {"cal": 130, "protein": 7.5, "iron": 2.0, "fiber": 4.0, "category": "pulse"},
    "rajma": {"cal": 120, "protein": 8.0, "iron": 2.5, "fiber": 5.0, "category": "pulse"},
    "chole": {"cal": 140, "protein": 6.0, "iron": 2.1, "fiber": 4.5, "category": "pulse"},

    # Vegetables
    "palak": {"cal": 25, "protein": 2.0, "iron": 3.5, "fiber": 2.5, "category": "vegetable"},
    "methi_leaves": {"cal": 30, "protein": 2.5, "iron": 4.2, "fiber": 3.0, "category": "vegetable"},
    "lauki": {"cal": 15, "protein": 0.5, "iron": 0.2, "fiber": 0.5, "category": "vegetable"},
    "bhindi": {"cal": 35, "protein": 2.0, "iron": 0.6, "fiber": 3.0, "category": "vegetable"},
    "gajar": {"cal": 40, "protein": 0.9, "iron": 0.3, "fiber": 2.8, "category": "vegetable"},

    # Fruits
    "banana": {"cal": 90, "protein": 1.1, "iron": 0.3, "fiber": 2.6, "category": "fruit"},
    "guava": {"cal": 70, "protein": 2.6, "iron": 0.3, "fiber": 5.0, "category": "fruit"},
    "amla": {"cal": 44, "protein": 0.9, "iron": 0.3, "fiber": 4.3, "category": "fruit"},
    "papaya": {"cal": 43, "protein": 0.5, "iron": 0.3, "fiber": 1.7, "category": "fruit"},

    # Dairy & Protein
    "paneer": {"cal": 265, "protein": 18.0, "iron": 0.2, "fiber": 0, "category": "dairy"},
    "dahi": {"cal": 60, "protein": 3.5, "iron": 0.1, "fiber": 0, "category": "dairy"},
    "egg": {"cal": 75, "protein": 6.5, "iron": 1.2, "fiber": 0, "category": "protein"},
    "chach": {"cal": 30, "protein": 2.0, "iron": 0.1, "fiber": 0, "category": "dairy"},

    # Nuts & Seeds
    "peanuts": {"cal": 160, "protein": 7.0, "iron": 1.3, "fiber": 2.4, "category": "nuts"},
    "til": {"cal": 170, "protein": 5.0, "iron": 4.5, "fiber": 3.3, "category": "seeds"},
    "jaggery": {"cal": 80, "protein": 0.2, "iron": 3.0, "fiber": 0, "category": "sweetener"},
}

# Condition-specific diet plans
DIET_PLANS = {
    "anemia": {
        "title": "Anemia Prevention Diet",
        "title_hi": "एनीमिया रोकथाम आहार",
        "foods_to_eat": [
            "Palak (spinach), methi, bathua — iron-rich greens",
            "Ragi mudde/roti — highest iron among millets",
            "Jaggery (gur) with sesame seeds (til laddoo)",
            "Dates (khajur) and black raisins (munakka)",
            "Amla/lime with meals — vitamin C boosts iron absorption",
            "Rajma, chole, moong dal — plant-based iron",
        ],
        "foods_to_avoid": [
            "Tea/coffee with meals — blocks iron absorption",
            "Excess milk/dairy during iron-rich meals",
        ],
        "tips": [
            "Eat citrus fruits or amla with iron-rich foods to boost absorption",
            "Cook in iron kadhai/tawa for extra dietary iron",
            "Take iron supplements on empty stomach if prescribed",
        ],
    },
    "diabetes": {
        "title": "Diabetic Diet Plan",
        "title_hi": "मधुमेह आहार योजना",
        "foods_to_eat": [
            "Bajra, jowar, ragi roti instead of wheat roti",
            "Brown rice or hand-pound rice in limited quantity",
            "Moong dal, masoor dal, tovar dal — low glycemic",
            "Bitter gourd (karela), fenugreek (methi)",
            "Guava, jamun, apple — low GI fruits",
            "Flaxseeds, almonds, walnuts",
        ],
        "foods_to_avoid": [
            "White rice, maida products (naan, white bread)",
            "Sugar, jaggery, honey, sweetened drinks",
            "Mango, banana, chikoo, grapes in excess",
            "Fried snacks, samosa, pakora",
            "Fruit juices (eat whole fruits instead)",
        ],
        "tips": [
            "Eat 5-6 small meals instead of 3 large ones",
            "Don't skip meals — keep blood sugar stable",
            "Eat salad/vegetables before carbs",
            "Walk 15-20 minutes after every meal",
        ],
    },
    "hypertension": {
        "title": "Heart-Healthy Diet (Low Sodium)",
        "title_hi": "हृदय-स्वस्थ आहार (कम नमक)",
        "foods_to_eat": [
            "Banana, coconut water, potato — potassium rich",
            "Palak, lauki, turai — low sodium vegetables",
            "Oats, daliya — whole grains",
            "Low-fat dahi, chach — probiotics",
            "Garlic, tulsi, flaxseeds — heart-healthy",
        ],
        "foods_to_avoid": [
            "Pickle (achaar), papad, chutney — very high sodium",
            "Processed foods, chips, namkeen",
            "Excessive salt — use less than 1 teaspoon/day",
            "Red meat, organ meats",
            "Excessive tea/coffee (max 2 cups/day)",
        ],
        "tips": [
            "Use herbs and lemon for flavoring instead of salt",
            "Read food labels for sodium content",
            "Practice DASH diet approach",
        ],
    },
    "pregnancy": {
        "title": "Pregnancy Nutrition Plan",
        "title_hi": "गर्भावस्था पोषण योजना",
        "foods_to_eat": [
            "Palak, methi, bathua — iron and folate rich",
            "Milk, paneer, dahi — calcium (1000mg/day needed)",
            "Eggs, dal, soybean — protein (extra 25g/day)",
            "Sweet potato, carrot — vitamin A",
            "Almonds, walnuts — omega-3 and DHA",
            "Amla, guava — vitamin C",
        ],
        "foods_to_avoid": [
            "Raw papaya — may cause uterine contractions",
            "Raw/undercooked meat, fish — infection risk",
            "Excess caffeine (limit to 200mg/day)",
            "Ajinomoto (MSG) and processed foods",
            "Alcohol and smoking — strictly avoid",
        ],
        "tips": [
            "Take iron + folic acid supplements as prescribed",
            "Eat small, frequent meals to manage nausea",
            "Stay hydrated — 10-12 glasses water daily",
            "Include iodized salt for thyroid health",
        ],
    },
    "child_nutrition": {
        "title": "Child Growth Nutrition (6m-5y)",
        "title_hi": "बच्चों का विकास पोषण (6 माह-5 वर्ष)",
        "foods_to_eat": [
            "Mashed dal-rice khichdi — protein + carbs (from 6 months)",
            "Ragi porridge, suji halwa — iron and calcium",
            "Mashed banana, boiled egg yolk — easy first foods",
            "Paneer, dahi — calcium for bones",
            "Sattu drink — protein-rich traditional supplement",
            "Seasonal fruits — vitamins and fiber",
        ],
        "foods_to_avoid": [
            "Salt and sugar before 1 year",
            "Honey before 1 year (botulism risk)",
            "Cow's milk as main drink before 1 year",
            "Whole nuts (choking hazard) — use powdered",
            "Packaged juices and biscuits",
        ],
        "tips": [
            "Continue breastfeeding until 2 years along with solid foods",
            "Introduce one new food at a time (wait 3 days for allergies)",
            "Feed in a calm, positive environment",
            "ICDS/Anganwadi can provide supplementary nutrition",
        ],
    },
}


@dataclass
class NutritionPlan:
    condition: str
    title: str
    title_hi: str
    foods_to_eat: List[str]
    foods_to_avoid: List[str]
    tips: List[str]
    sample_meal_plan: Optional[Dict[str, List[str]]] = None
    calorie_target: Optional[int] = None


def get_diet_plan(
    condition: str,
    include_meal_plan: bool = True,
) -> NutritionPlan:
    """Get condition-specific diet plan."""
    plan_data = DIET_PLANS.get(condition)
    if not plan_data:
        # Default general healthy diet
        plan_data = {
            "title": "Balanced Indian Diet",
            "title_hi": "संतुलित भारतीय आहार",
            "foods_to_eat": [
                "2-3 servings of dal/pulses daily",
                "5 servings of fruits and vegetables",
                "Whole grains: roti, brown rice, millets",
                "Low-fat dairy: dahi, chach",
                "Nuts and seeds in moderation",
            ],
            "foods_to_avoid": [
                "Excessive oil and fried foods",
                "Refined sugar and maida products",
                "Processed and packaged foods",
            ],
            "tips": [
                "Eat seasonal and locally available foods",
                "Drink 8-10 glasses of water daily",
                "Don't skip breakfast",
            ],
        }

    meal_plan = None
    if include_meal_plan:
        meal_plan = {
            "morning_6am": ["Warm water with lemon", "5 soaked almonds"],
            "breakfast_8am": ["2 roti/paratha + dahi", "OR Poha/Upma + fruit"],
            "mid_morning_11am": ["Seasonal fruit", "Buttermilk/chach"],
            "lunch_1pm": ["2 roti + dal + sabzi + salad", "OR Rice + dal + sabzi"],
            "evening_4pm": ["Green tea + roasted chana", "OR Sprouts chaat"],
            "dinner_8pm": ["2 roti + light sabzi + dal", "OR Khichdi + dahi"],
        }

    return NutritionPlan(
        condition=condition,
        title=plan_data["title"],
        title_hi=plan_data["title_hi"],
        foods_to_eat=plan_data["foods_to_eat"],
        foods_to_avoid=plan_data["foods_to_avoid"],
        tips=plan_data["tips"],
        sample_meal_plan=meal_plan,
    )


def calculate_bmi(weight_kg: float, height_cm: float) -> Dict:
    """Calculate BMI with Indian-specific interpretation."""
    height_m = height_cm / 100
    bmi = round(weight_kg / (height_m ** 2), 1)

    # Asian/Indian BMI categories (lower thresholds per WHO Asia-Pacific)
    if bmi < 18.5:
        category = "Underweight"
        category_hi = "कम वज़न"
        advice = "Increase calorie-dense nutritious foods: ghee, nuts, paneer, banana shake."
    elif bmi < 23.0:
        category = "Normal"
        category_hi = "सामान्य"
        advice = "Maintain balanced diet and regular physical activity."
    elif bmi < 25.0:
        category = "Overweight"
        category_hi = "अधिक वज़न"
        advice = "Reduce oil, sweets, fried foods. Increase walking to 45 min/day."
    else:
        category = "Obese"
        category_hi = "मोटापा"
        advice = "Consult doctor. Reduce portions, avoid processed food, exercise daily."

    return {
        "bmi": bmi,
        "category": category,
        "category_hi": category_hi,
        "advice": advice,
        "ideal_weight_range": f"{round(18.5 * height_m**2, 1)} - {round(23.0 * height_m**2, 1)} kg",
    }
