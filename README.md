# flask-blog-api
# Flask Blog API

Simple blog API using Flask and MySQL.

## Features

* Register & Login (JWT)
* Create, Read, Update, Delete posts

## Run

```bash
pip install flask mysql-connector-python bcrypt pyjwt
python app.py
```

## Endpoints

* POST /register
* POST /login
* GET /posts
* POST /posts
* GET /posts/<id>
* PUT /posts/<id>
* DELETE /posts/<id>

## Note

Use token in header:
Authorization: Bearer <token>
