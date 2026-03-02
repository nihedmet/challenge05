from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User

app = Flask(__name__)
app.config['SECRET_KEY'] = 'votre-cle-secrete-tres-secrete-123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shopping.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = "Veuillez vous connecter pour accéder à cette page."
login_manager.login_message_category = "info"
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.context_processor
def inject_user():
    from flask_login import current_user
    return dict(current_user=current_user)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    db.create_all()

produits = [
    {
        'id': 1,
        'nom': 'MacBook Pro',
        'prix': 999.99,
        'categorie': 'Informatique',
        'description': 'Ordinateur puissant avec processeur i7, 16GB RAM, SSD 512GB',
        'stock': True,
        'image': 'computador.jpg'
    },
    {
        'id': 2,
        'nom': 'iPhone 17 pro max',
        'prix': 699.99,
        'categorie': 'Téléphonie',
        'description': 'Écran 6.1", appareil photo 50MP, batterie 4000mAh',
        'stock': True,
        'image': 'phone.jpg'
    },
    {
        'id': 3,
        'nom': 'AirPods Max',
        'prix': 89.99,
        'categorie': 'Audio',
        'description': 'Casque sans fil avec réduction de bruit active, 30h d\'autonomie',
        'stock': False,
        'image': 'AirPods Max.jpg'
    },
    {
        'id': 4,
        'nom': 'iPad',
        'prix': 299.99,
        'categorie': 'Informatique',
        'description': 'Tablette 10 pouces, 64GB, idéale pour le divertissement',
        'stock': True,
        'image': 'ipad.jpg'
    },
    {
        'id': 5,
        'nom': 'JBL',
        'prix': 59.99,
        'categorie': 'Audio',
        'description': 'Enceinte portable résistante à l\'eau, son puissant',
        'stock': True,
        'image': 'bluetooth.jpg'
    }
]
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        

        if not username or not email or not password:
            flash('Tous les champs sont obligatoires', 'error')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Les mots de passe ne correspondent pas', 'error')
            return redirect(url_for('register'))
        
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Ce nom d\'utilisateur est déjà pris', 'error')
            return redirect(url_for('register'))
        
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            flash('Cet email est déjà utilisé', 'error')
            return redirect(url_for('register'))
        

        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Inscription réussie ! Vous pouvez maintenant vous connecter.', 'success')
            return redirect(url_for('login'))
        except:
            flash('Une erreur est survenue lors de l\'inscription', 'error')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash(f'Bienvenue {user.username} !', 'success')
            return redirect(url_for('accueil'))
        else:
            flash('Nom d\'utilisateur ou mot de passe incorrect', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Vous avez été déconnecté', 'info')
    return redirect(url_for('accueil'))

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)

@app.route('/')
def accueil():
    return render_template('accueil.html', 
                         produits=produits[:3],
                         user=current_user)

@app.route('/produits')
def liste_produits():
    return render_template('produits.html', 
                         produits=produits,
                         titre="Tous nos produits",
                         user=current_user)

@app.route('/produit/<int:produit_id>')
def detail_produit(produit_id):
    produit = None
    for p in produits:
        if p['id'] == produit_id:
            produit = p
            break
    
    if produit:
        return render_template('detail.html', produit=produit, user=current_user)
    else:
        return "Produit non trouvé", 404

@app.route('/categorie/<categorie>')
def produits_par_categorie(categorie):
    produits_filtres = [p for p in produits if p['categorie'].lower() == categorie.lower()]
    return render_template('produits.html', 
                         produits=produits_filtres,
                         titre=f"Catégorie : {categorie}",
                         user=current_user)

if __name__ == '__main__':
    app.run(debug=True)