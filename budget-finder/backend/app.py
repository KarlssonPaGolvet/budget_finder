from flask import Flask
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)