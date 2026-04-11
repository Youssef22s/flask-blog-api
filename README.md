# Flask Blog (API & Frontend)

A simple, modular blog application built with a **Flask + MySQL backend** and a **JavaScript/HTML frontend**.

---

## Features

- JS / HTML frontend
- Modular API structure using Flask Blueprints
- User authentication (JWT)
- Input validation with Marshmallow
- Full CRUD operations for posts
- Pagination support
- Comment system

---

## Backend Setup

```bash
pip install flask mysql-connector-python bcrypt pyjwt marshmallow flask-cors
python app.py
```

---

## Frontend Setup

- Open `index.html` directly in your browser  
- Or use **Live Server** (recommended)

---

## API Endpoints

### Authentication

- `POST /register`
- `POST /login`

---

### Posts

- `GET /posts?page=1&limit=10`
- `POST /posts`
- `GET /posts/<id>`
- `PUT /posts/<id>`
- `DELETE /posts/<id>`

---

### Comments

- `POST /posts/<id>/comments`
- `GET /posts/<id>/comments`

---

## Authorization

For protected routes, include the token in headers:

```bash
Authorization: Bearer <your_token>
```