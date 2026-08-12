from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db
from models.farmer import Farmer
from models.season import Season
from models.baseline_budget import BaselineBudget
from services.budget_engine import calculate_season_budget, create_and_save_season_budget

farm_bp = Blueprint('farm', __name__)

@farm_bp.route('/')
def home():
    farmers = Farmer.query.all()
    return render_template('home.html', farmers=farmers)

@farm_bp.route('/farmer/new', methods=['GET', 'POST'])
def new_farmer():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        state = request.form.get('state', '').strip()

        if not name or not state:
            flash("Please enter both your name and state.", "danger")
            return redirect(url_for('farm.new_farmer'))

        farmer = Farmer(name=name, state=state)
        db.session.add(farmer)
        db.session.commit()

        return redirect(url_for('farm.setup_season', farmer_id=farmer.id))

    states = [s[0] for s in db.session.query(BaselineBudget.state).distinct().order_by(BaselineBudget.state).all()]
    return render_template('farm_setup.html', mode='farmer', states=states)

@farm_bp.route('/farmer/<int:farmer_id>/season/new', methods=['GET', 'POST'])
def setup_season(farmer_id):
    farmer = Farmer.query.get_or_404(farmer_id)

    if request.method == 'POST':
        crop = request.form.get('crop', '').strip()
        season_name = request.form.get('season_name', '').strip()
        year = int(request.form.get('year', 2026))
        land_area_acres = float(request.form.get('land_area_acres', 1.0))

        if not crop or not season_name or land_area_acres <= 0:
            flash("Please fill in all details correctly.", "danger")
            return redirect(url_for('farm.setup_season', farmer_id=farmer.id))

        season = Season(
            farmer_id=farmer.id,
            crop=crop,
            season_name=season_name,
            year=year,
            state=farmer.state,
            land_area_acres=land_area_acres,
            status='ACTIVE'
        )
        db.session.add(season)
        db.session.commit()

        create_and_save_season_budget(season)

        return redirect(url_for('farm.view_season_budget', season_id=season.id))

    crops = [c[0] for c in db.session.query(BaselineBudget.crop).distinct().order_by(BaselineBudget.crop).all()]
    return render_template('farm_setup.html', mode='season', farmer=farmer, crops=crops)

@farm_bp.route('/season/<int:season_id>/budget')
def view_season_budget(season_id):
    season = Season.query.get_or_404(season_id)
    calc = calculate_season_budget(season.crop, season.state, season.land_area_acres)

    if not calc:
        flash("Could not find government baseline data for your crop/state combination.", "warning")

    return render_template('budget.html', season=season, calc=calc)
