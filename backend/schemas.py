from marshmallow import Schema, fields, validate

class UserRegistrationSchema(Schema):
    username = fields.String(
        required=True, 
        validate=validate.Length(min=3, max=50, error="Username must be between 3 and 50 characters."),
        error_messages={"required": "Username is required."}
    )
    password = fields.String(
        required=True, 
        validate=validate.Length(min=6, error="Password must be at least 6 characters long."),
        error_messages={"required": "Password is required."}
    )

user_schema = UserRegistrationSchema()