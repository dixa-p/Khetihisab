from models import db
from models.season import Season
from models.expense import Expense
from services.budget_engine import calculate_season_budget

def generate_personalized_profile(farmer_id):
    seasons = Season.query.filter_by(farmer_id=farmer_id).order_by(Season.year.asc(), Season.id.asc()).all()

    if not seasons:
        return {
            "has_history": False,
            "message": "No season data recorded yet.",
            "completed_seasons_count": 0,
            "category_patterns": {},
            "overall_spending_trend": None
        }

    season_summaries = []
    category_diff_accumulator = {}

    for season in seasons:
        expenses = Expense.query.filter_by(season_id=season.id).all()
        total_actual = sum(e.amount for e in expenses)

        calc = calculate_season_budget(season.crop, season.state, season.land_area_acres)
        a1_total = calc["total_estimated_budget"] if calc else 0.0
        
        diff_from_a1 = round(total_actual - a1_total, 2)
        actual_per_acre = round(total_actual / season.land_area_acres, 2) if season.land_area_acres > 0 else 0.0

        cat_summaries = {}
        if calc and calc["has_category_components"]:
            for cat_name, cat_info in calc["category_estimates"].items():
                cat_actual = sum(e.amount for e in expenses if e.category == cat_name)
                cat_gov = cat_info["estimated_amount"]
                diff = round(cat_actual - cat_gov, 2)

                cat_summaries[cat_name] = {"actual": cat_actual, "gov_est": cat_gov, "diff": diff}

                if cat_name not in category_diff_accumulator:
                    category_diff_accumulator[cat_name] = []
                category_diff_accumulator[cat_name].append(diff)

        season_summaries.append({
            "season_id": season.id,
            "crop": season.crop,
            "year": season.year,
            "land_area_acres": season.land_area_acres,
            "total_actual": total_actual,
            "a1_total": a1_total,
            "diff_from_a1": diff_from_a1,
            "actual_per_acre": actual_per_acre,
            "category_summaries": cat_summaries
        })

    category_insights = {}
    for cat_name, diffs in category_diff_accumulator.items():
        avg_diff = sum(diffs) / len(diffs)
        if avg_diff > 500:
            category_insights[cat_name] = {
                "pattern": "HIGHER",
                "message": f"You historically spend about ₹{abs(avg_diff):,.0f} more on {cat_name} than the general government estimate."
            }
        elif avg_diff < -500:
            category_insights[cat_name] = {
                "pattern": "LOWER",
                "message": f"You historically spend about ₹{abs(avg_diff):,.0f} less on {cat_name} than the general government estimate."
            }
        else:
            category_insights[cat_name] = {
                "pattern": "ALIGNED",
                "message": f"Your spending on {cat_name} closely matches government estimates."
            }

    total_actuals = [s["total_actual"] for s in season_summaries]
    avg_actual_spending = round(sum(total_actuals) / len(total_actuals), 2)

    return {
        "has_history": True,
        "message": f"Based on your past {len(seasons)} season(s) of recorded farm history.",
        "completed_seasons_count": len(seasons),
        "season_summaries": season_summaries,
        "avg_actual_spending": avg_actual_spending,
        "category_insights": category_insights
    }