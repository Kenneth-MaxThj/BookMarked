import os
from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
db = SQLAlchemy(app)

class ToDo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    tags = db.Column(db.Text, nullable=True)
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

        if not item_title or not item_description or not item_content:
            return redirect('/')

        new_item = ToDo(title=item_title, description=item_description, content=item_content)

        try:
            db.session.add(new_item)
            db.session.commit()
            return redirect('/')
        except Exception:
            db.session.rollback()
            return "ERROR: There was an issue adding the item"
    else:
        return render_template('create.html')

@app.route('/view/<int:id>', methods=['GET'])
def view(id):
    items = ToDo.query.get_or_404(id)
    return render_template('view.html', items=items)
    
if __name__ == "__main__":
    app.run(debug=True)