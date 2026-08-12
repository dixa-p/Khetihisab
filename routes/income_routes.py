from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db
from models.season import Season
from models.income import Income
from datetime import datetime

income_bp = Blueprint('income', __name__)

@income_bp.route('/season/<int:season_id>/income', methods=['GET', 'POST'])
def list_add_income(season_id):
    season = Season.query.get_or_404(season_id)

    if request.method == 'POST':
        product = request.form.get('product', '').strip()
        quantity = request.form.get('quantity', '').strip()
        amount_str = request.form.get('amount', '').strip()
        date_str = request.form.get('date', '').strip()
        notes = request.form.get('notes', '').strip()

        try:
            amount = float(amount_str)
            if amount <= 0:
                flash("Please enter an amount received greater than zero.", "danger")
                return redirect(url_for('income.list_add_income', season_id=season.id))
        except (ValueError, TypeError):
            flash("Invalid income amount entered.", "danger")
            return redirect(url_for('income.list_add_income', season_id=season.id))

        if not product:
            flash("Please enter the crop/product name sold.", "danger")
            return redirect(url_for('income.list_add_income', season_id=season.id))

        inc_date = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else datetime.utcnow().date()

        income = Income(
            season_id=season.id,
            product=product,
            quantity=quantity if quantity else None,
            amount=amount,
            date=inc_date,
            notes=notes if notes else None
        )
        db.session.add(income)
        db.session.commit()
        flash("Crop sale recorded successfully!", "success")
        return redirect(url_for('income.list_add_income', season_id=season.id))

    incomes = Income.query.filter_by(season_id=season.id).order_by(Income.date.desc()).all()
    total_income = sum(i.amount for i in incomes)

    return render_template('income.html', season=season, incomes=incomes, total_income=total_income)

@income_bp.route('/income/<int:income_id>/delete', methods=['POST'])
def delete_income(income_id):
    income = Income.query.get_or_404(income_id)
    season_id = income.season_id
    db.session.delete(income)
    db.session.commit()
    flash("Crop sale record removed.", "info")
    return redirect(url_for('income.list_add_income', season_id=season_id))