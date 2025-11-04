from src.db.session import SessionLocal, init_db
from src.db.models import Repository
init_db()
db = SessionLocal()
r = db.get(Repository, 6)
print("Before:", r.git_url if r else None)
if r:
    r.git_url = "https://github.com/pallets/flask.git"
    db.commit()
    print("After :", r.git_url)
db.close()
