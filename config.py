import os

class Config:
    SECRET_KEY = "B6LP72u/BhNRseVg7Bexr3yG1OQCzk6Wb5uJZkU0kJM="
    SQLALCHEMY_DATABASE_URI = ("mysql+pymysql://root:inhlmldy3(P)@localhost/institute_db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"hide_parameters" : True}

