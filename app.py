import os
from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from processWork import processDocument

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
db = SQLAlchemy(app)

class ToDo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    characters = db.Column(db.Text, nullable=True)
    vibe = db.Column(db.String(30), nullable=True)
    maturity = db.Column(db.String(30), nullable=True)
    content = db.Column(db.Text, nullable=False)
    word_count = db.Column(db.Integer, nullable=True)
    date_created = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return '<Item %r>' % self.id

with app.app_context():
    # db.drop_all()
    db.create_all()

@app.route('/', methods=['POST', 'GET'])
def index():
    items = ToDo.query.order_by(ToDo.date_created).all()
    return render_template('index.html', items=items)

@app.route('/create', methods=['POST', 'GET'])
def create():
    if request.method == "POST":
        item_title = request.form['title']
        item_description = request.form['description']
        item_content = request.form['content']
        item_word_count = request.form['word_count']
        item_characters = request.form['characters']
        item_maturity = request.form['maturity']
        item_vibe = request.form['vibe']

        if not item_title or not item_description or not item_content or not item_word_count or not item_characters or not item_maturity or not item_vibe:
            return redirect('/')

        new_item = ToDo(title=item_title, description=item_description, content=item_content, word_count=item_word_count, characters=item_characters, maturity=item_maturity, vibe=item_vibe)

        try:
            db.session.add(new_item)
            db.session.commit()
            return redirect('/')
        except Exception:
            db.session.rollback()
            return "ERROR: There was an issue adding the item"
    else:
        return render_template('create.html')

@app.route('/process', methods=['POST', 'GET'])
def process():
    document = request.form['content']
    characters, word_count, vibe, maturity_level = processDocument(document)
    print(characters, word_count, vibe, maturity_level)
    return render_template('create.html', characters=characters, word_count=word_count, vibe=vibe, maturity_level=maturity_level, document=document)

@app.route('/view/<int:id>', methods=['GET'])
def view(id):
    items = ToDo.query.get_or_404(id)
    return render_template('view.html', items=items)
    
if __name__ == "__main__":
    app.run(debug=True)