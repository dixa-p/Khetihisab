from models import db
from models.baseline_budget import BaselineBudget, BaselineBudgetComponent
from models.budget import Budget

HECTARE_TO_ACRE = 2.47105

def acres_to_hectares(acres):
    return round(float(acres) / HECTARE_TO_ACRE, 4)

def calculate_season_budget(crop, state, land_area_acres, year="2021-22"):
    hectares = acres_to_hectares(land_area_acres)
    
    baseline = BaselineBudget.query.filter(
        BaselineBudget.crop.ilike(crop.strip()),
        BaselineBudget.state.ilike(state.strip())
    ).first()

    if not baseline:
        crop_baselines = BaselineBudget.query.filter(
            BaselineBudget.crop.ilike(crop.strip())
        ).all()
        if crop_baselines:
            avg_a1 = sum(b.a1_cost_per_hectare for b in crop_baselines) / len(crop_baselines)
            a1_cost_per_hectare = round(avg_a1, 2)
            source_info = f"Government DA&FW Average for {crop} across recorded states (2021-22)"
            matched_baseline_id = None
        else:
            return None
    else:
        a1_cost_per_hectare = baseline.a1_cost_per_hectare
        source_info = baseline.source
        matched_baseline_id = baseline.id

    total_estimated_budget = round(a1_cost_per_hectare * hectares, 2)
    category_estimates = {}
    
    if matched_baseline_id:
        components = BaselineBudgetComponent.query.filter_by(baseline_budget_id=matched_baseline_id).all()
        for comp in components:
            cat = comp.category
            comp_cost = round(comp.cost_per_hectare * hectares, 2)
            if cat not in category_estimates:
                category_estimates[cat] = {
                    "category": cat,
                    "estimated_amount": 0.0,
                    "source_labels": []
                }
            category_estimates[cat]["estimated_amount"] += comp_cost
            category_estimates[cat]["source_labels"].append(comp.source_category)
            
        for cat in category_estimates:
            category_estimates[cat]["estimated_amount"] = round(category_estimates[cat]["estimated_amount"], 2)

    return {
        "crop": crop,
        "state": state,
        "land_area_acres": float(land_area_acres),
        "hectares": hectares,
        "a1_cost_per_hectare": a1_cost_per_hectare,
        "total_estimated_budget": total_estimated_budget,
        "source": source_info,
        "has_category_components": len(category_estimates) > 0,
        "category_estimates": category_estimates
    }

def create_and_save_season_budget(season):
    calc = calculate_season_budget(season.crop, season.state, season.land_area_acres)
    if not calc:
        return None

    Budget.query.filter_by(season_id=season.id).delete()

    budget_record = Budget(
        season_id=season.id,
        a1_cost_per_hectare=calc["a1_cost_per_hectare"],
        hectares=calc["hectares"],
        initial_estimated_budget=calc["total_estimated_budget"],
        source=calc["source"]
    )

    db.session.add(budget_record)
    db.session.commit()
    return {"budget_record": budget_record, "calculation_details": calc}

def get_budget_status_indicator(actual_spent, expected_budget):
    if expected_budget <= 0:
        return {"status": "GREEN", "badge": "🟢 Within budget", "message": "Spending recorded."}

    ratio = actual_spent / expected_budget

    if ratio <= 0.90:
        return {"status": "GREEN", "badge": "🟢 Within expected range", "message": "Your spending is on track."}
    elif ratio <= 1.05:
        return {"status": "YELLOW", "badge": "🟡 Approaching limit", "message": "You are getting close to your expected limit."}
    else:
        over = round(actual_spent - expected_budget, 2)
        return {"status": "RED", "badge": "🔴 Above expected range", "message": f"You're spending ₹{over:,.0f} more than expected."}