from flask import Blueprint, render_template
from models import db
from models.season import Season
from models.expense import Expense
from models.income import Income
from models.farmer import Farmer
from services.budget_engine import calculate_season_budget, get_budget_status_indicator
from services.personalization import generate_personalized_profile
from services.prediction import predict_next_season_spending

dashboard_bp = Blueprint('dashboard', __name__)

CATEGORIES = ["Seeds", "Fertilizer", "Labour", "Machinery", "Irrigation", "Crop Protection", "Harvest", "Other"]

@dashboard_bp.route('/season/<int:season_id>/dashboard')
def season_dashboard(season_id):
    season = Season.query.get_or_404(season_id)
    expenses = Expense.query.filter_by(season_id=season.id).all()
    
    total_spent = sum(e.amount for e in expenses)
    unusual_expenses_count = sum(1 for e in expenses if e.unusual)

    calc = calculate_season_budget(season.crop, season.state, season.land_area_acres)
    a1_total_budget = calc["total_estimated_budget"] if calc else 0.0
    overall_indicator = get_budget_status_indicator(total_spent, a1_total_budget)

    percent_used = round((total_spent / a1_total_budget * 100), 1) if a1_total_budget > 0 else 0.0
    remaining_balance = round(a1_total_budget - total_spent, 2)

    category_data = []
    chart_labels = []
    chart_actuals = []
    chart_estimates = []

    for cat in CATEGORIES:
        actual = sum(e.amount for e in expenses if e.category == cat)
        gov_est = None
        has_gov_est = False
        indicator = None

        if calc and calc["has_category_components"]:
            if cat in calc["category_estimates"]:
                gov_est = calc["category_estimates"][cat]["estimated_amount"]
                has_gov_est = True
                indicator = get_budget_status_indicator(actual, gov_est)

        category_data.append({
            "category": cat,
            "actual": actual,
            "gov_est": gov_est,
            "has_gov_est": has_gov_est,
            "indicator": indicator,
            "diff": round(actual - gov_est, 2) if has_gov_est else 0.0
        })

        if actual > 0 or has_gov_est:
            chart_labels.append(cat)
            chart_actuals.append(actual)
            chart_estimates.append(gov_est if has_gov_est else 0)

    return render_template(
        'dashboard.html',
        season=season,
        total_spent=total_spent,
        a1_total_budget=a1_total_budget,
        overall_indicator=overall_indicator,
        percent_used=percent_used,
        remaining_balance=remaining_balance,
        unusual_expenses_count=unusual_expenses_count,
        category_data=category_data,
        chart_labels=chart_labels,
        chart_actuals=chart_actuals,
        chart_estimates=chart_estimates,
        calc=calc
    )

@dashboard_bp.route('/season/<int:season_id>/summary')
def season_summary(season_id):
    season = Season.query.get_or_404(season_id)
    expenses = Expense.query.filter_by(season_id=season.id).all()
    incomes = Income.query.filter_by(season_id=season.id).all()

    total_expenses = sum(e.amount for e in expenses)
    total_income = sum(i.amount for i in incomes)
    net_remaining = round(total_income - total_expenses, 2)
    unusual_count = sum(1 for e in expenses if e.unusual)

    calc = calculate_season_budget(season.crop, season.state, season.land_area_acres)
    a1_total_budget = calc["total_estimated_budget"] if calc else 0.0

    category_summary = []
    for cat in CATEGORIES:
        spent = sum(e.amount for e in expenses if e.category == cat)
        if spent > 0:
            category_summary.append({"category": cat, "spent": spent})

    return render_template(
        'summary.html',
        season=season,
        total_expenses=total_expenses,
        total_income=total_income,
        net_remaining=net_remaining,
        unusual_count=unusual_count,
        a1_total_budget=a1_total_budget,
        category_summary=category_summary,
        calc=calc
    )

@dashboard_bp.route('/farmer/<int:farmer_id>/insights')
def farmer_insights(farmer_id):
    farmer = Farmer.query.get_or_404(farmer_id)
    profile = generate_personalized_profile(farmer.id)
    prediction_data = predict_next_season_spending(farmer.id)
    
    return render_template('prediction.html', farmer=farmer, profile=profile, prediction=prediction_data)
