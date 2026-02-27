from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Host, Setting
from wakeonlan import send_magic_packet
from flask_babel import Babel, _
import os

app = Flask(__name__)
# In production, use a secure secret key and set it via environment variables
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-prod')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///wol.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['BABEL_DEFAULT_LOCALE'] = 'en'
app.config['BABEL_TRANSLATION_DIRECTORIES'] = 'translations'

db.init_app(app)

def get_locale():
    # if user is logged in and explicitly set language
    if current_user.is_authenticated and current_user.language and current_user.language != 'auto':
        return current_user.language
        
    # check session language if explicitly set
    session_lang = session.get('language')
    if session_lang and session_lang != 'auto':
        return session_lang
        
    # otherwise try to guess from browser
    lang = request.accept_languages.best_match(['en', 'zh'])
    if lang:
        return 'zh' if lang.startswith('zh') else 'en'
    return 'en'

babel = Babel(app, locale_selector=get_locale)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.context_processor
def inject_globals():
    setting = Setting.query.get('registration_enabled')
    reg_enabled = True if not setting or setting.value == 'true' else False
    return dict(get_locale=get_locale, registration_enabled=reg_enabled)

@app.route('/')
@login_required
def index():
    if not current_user.is_active_user:
        logout_user()
        flash(_('Your account has been disabled by administrator.'), 'danger')
        return redirect(url_for('login'))
        
    hosts = Host.query.filter_by(user_id=current_user.id).all()
    return render_template('index.html', hosts=hosts)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            if not user.is_active_user:
                flash(_('Your account has been disabled by administrator.'), 'danger')
                return redirect(url_for('login'))
                
            login_user(user)
            return redirect(url_for('index'))
        flash(_('Invalid username or password'), 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        setting = Setting.query.get('registration_enabled')
        if setting and setting.value == 'false':
            flash(_('Registration is currently disabled by administrator.'), 'danger')
            return redirect(url_for('login'))
            
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user:
            flash(_('Username already exists'), 'danger')
            return redirect(url_for('register'))
            
        is_first_user = User.query.count() == 0
        new_user = User(username=username, password_hash=generate_password_hash(password), is_admin=is_first_user)
        db.session.add(new_user)
        db.session.commit()
        
        flash(_('Registration successful! Please login.'), 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/manage_hosts', methods=['GET', 'POST'])
@login_required
def manage_hosts():
    svg_dir = os.path.join(app.static_folder, 'svg-os')
    icons = [f for f in os.listdir(svg_dir) if f.endswith('.svg')] if os.path.exists(svg_dir) else []
    
    if request.method == 'POST':
        name = request.form.get('name')
        mac_address = request.form.get('mac_address')
        icon = request.form.get('icon', '')
        
        if not mac_address or len(mac_address.replace(":", "").replace("-", "")) != 12:
            flash(_('Invalid MAC address format'), 'danger')
            return redirect(url_for('manage_hosts'))
            
        new_host = Host(name=name, mac_address=mac_address, icon=icon, owner=current_user)
        db.session.add(new_host)
        db.session.commit()
        
        flash(_('Host added successfully'), 'success')
        return redirect(url_for('manage_hosts'))
        
    user_hosts = Host.query.filter_by(user_id=current_user.id).all()
    return render_template('manage_hosts.html', icons=icons, hosts=user_hosts)

@app.route('/delete_host/<int:host_id>', methods=['POST'])
@login_required
def delete_host(host_id):
    host = Host.query.filter_by(id=host_id, user_id=current_user.id).first()
    if host:
        db.session.delete(host)
        db.session.commit()
        flash(_('Host deleted successfully'), 'success')
    return redirect(url_for('manage_hosts'))

@app.route('/wake/<int:host_id>', methods=['POST'])
@login_required
def wake(host_id):
    host = Host.query.filter_by(id=host_id, user_id=current_user.id).first()
    if not host:
        return jsonify({'status': 'error', 'message': _('Host not found')}), 404
        
    try:
        send_magic_packet(host.mac_address)
        return jsonify({'status': 'success', 'message': _('Magic packet sent to %(host_name)s', host_name=host.name)})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/set_language', methods=['POST'])
def set_language():
    lang = request.form.get('language')
    if lang in ['en', 'zh', 'auto']:
        session['language'] = lang
        if current_user.is_authenticated:
            current_user.language = lang
            db.session.commit()
        flash(_('Language updated successfully'), 'success')
    return redirect(request.referrer or url_for('index'))

@app.route('/admin/users', methods=['GET', 'POST'])
@login_required
def admin_users():
    if not current_user.is_admin:
        flash(_('Access denied'), 'danger')
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        action = request.form.get('action')
        user_id = request.form.get('user_id')
        target_user = User.query.get(user_id)
        
        if not target_user or target_user.id == current_user.id:
            flash(_('Invalid action'), 'danger')
            return redirect(url_for('admin_users'))
            
        if action == 'toggle_active':
            target_user.is_active_user = not target_user.is_active_user
            flash(_('User status updated'), 'success')
        elif action == 'toggle_admin':
            target_user.is_admin = not target_user.is_admin
            flash(_('User admin status updated'), 'success')
        elif action == 'change_password':
            new_password = request.form.get('new_password')
            if new_password and len(new_password) >= 6:
                target_user.password_hash = generate_password_hash(new_password)
                flash(_('Password updated successfully'), 'success')
            else:
                flash(_('Password too short'), 'danger')
                
        db.session.commit()
        return redirect(url_for('admin_users'))
        
    users = User.query.all()
    setting = Setting.query.get('registration_enabled')
    reg_enabled = True if not setting or setting.value == 'true' else False
    return render_template('admin_users.html', users=users, reg_enabled=reg_enabled)

@app.route('/admin/settings/registration', methods=['POST'])
@login_required
def toggle_registration():
    if not current_user.is_admin:
        return redirect(url_for('index'))
        
    setting = Setting.query.get('registration_enabled')
    if not setting:
        setting = Setting(key='registration_enabled', value='false')
        db.session.add(setting)
    else:
        setting.value = 'false' if setting.value == 'true' else 'true'
        
    db.session.commit()
    flash(_('Registration settings updated'), 'success')
    return redirect(url_for('admin_users'))

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
