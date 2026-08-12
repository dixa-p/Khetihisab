from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db
from models.season import Season
from models.expense import Expense
from services.budget_engine import calculate_season_budget, get_budget_status_indicator
from datetime import datetime

expense_bp = Blueprint('expense', __name__)

PHASES = ["Land Preparation", "Sowing / Planting", "Fertilization", "Irrigation / Crop Care", "Crop Protection", "Harvest", "Post-Harvest", "Other"]
CATEGORIES = ["Seeds", "Fertilizer", "Labour", "Machinery", "Irrigation", "Crop Protection", "Harvest", "Other"]

@expense_bp.route('/season/<int:season_id>/expenses', methods=['GET', 'POST'])
def list_add_expenses(season_id):
    season = Season.query.get_or_404(season_id)
    
    if request.method == 'POST':
        category = request.form.get('category', '').strip()
        phase = request.form.get('phase', '').strip()
        amount_str = request.form.get('amount', '').strip()
        date_str = request.form.get('date', '').strip()
        unusual = True if request.form.get('unusual') == 'on' else False
        notes = request.form.get('notes', '').strip()

        try:
            amount = float(amount_str)
            if amount <= 0:
                flash("Please enter an expense amount greater than zero.", "danger")
                return redirect(url_for('expense.list_add_expenses', season_id=season.id))
        except (ValueError, TypeError):
            flash("Invalid expense amount entered.", "danger")
            return redirect(url_for('expense.list_add_expenses', season_id=season.id))

        if not category or not phase:
            flash("Please select both a category and a phase.", "danger")
            return redirect(url_for('expense.list_add_expenses', season_id=season.id))

        exp_date = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else datetime.utcnow().date()

        expense = Expense(
            season_id=season.id,
            category=category,
            phase=phase,
            amount=amount,
            date=exp_date,
            unusual=unusual,
            notes=notes if notes else None
        )
        db.session.add(expense)
        db.session.commit()
        flash("Expense recorded successfully!", "success")
        return redirect(url_for('expense.list_add_expenses', season_id=season.id))

    expenses = Expense.query.filter_by(season_id=season.id).order_by(Expense.date.desc()).all()
    total_spent = sum(e.amount for e in expenses)

    calc = calculate_season_budget(season.crop, season.state, season.land_area_acres)
    a1_total_budget = calc["total_estimated_budget"] if calc else 0.0
    overall_indicator = get_budget_status_indicator(total_spent, a1_total_budget)

    category_totals = {}
    for cat in CATEGORIES:
        category_totals[cat] = sum(e.amount for e in expenses if e.category == cat)

    category_comparisons = []
    if calc and calc["has_category_components"]:
        gov_cats = calc["category_estimates"]
        for cat in CATEGORIES:
            spent = category_totals[cat]
            if cat in gov_cats:
                gov_est = gov_cats[cat]["estimated_amount"]
                diff = spent - gov_est
                category_comparisons.append({
                    "category": cat,
                    "spent": spent,
                    "gov_est": gov_est,
                    "diff": diff,
                    "has_gov_est": True,
                    "indicator": get_budget_status_indicator(spent, gov_est)
                })
            elif spent > 0:
                category_comparisons.append({"category": cat, "spent": spent, "gov_est": None, "diff": 0, "has_gov_est": False, "indicator": None})
    else:
        for cat in CATEGORIES:
            spent = category_totals[cat]
            if spent > 0:
                category_comparisons.append({"category": cat, "spent": spent, "gov_est": None, "diff": 0, "has_gov_est": False, "indicator": None})

    return render_template(
        'expense.html',
        season=season,
        expenses=expenses,
        total_spent=total_spent,
        a1_total_budget=a1_total_budget,
        overall_indicator=overall_indicator,
        category_comparisons=category_comparisons,
        phases=PHASES,
        categories=CATEGORIES,
        calc=calc
    )

@expense_bp.route('/expense/<int:expense_id>/delete', methods=['POST'])
def delete_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    season_id = expense.season_id
    db.session.delete(expense)
    db.session.commit()
    flash("Expense removed.", "info")
    return redirect(url_for('expense.list_add_expenses', season_id=season_id))
