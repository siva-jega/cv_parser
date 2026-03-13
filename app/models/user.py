from config import db

# from alembic import op

# mysql comment for creating table

# CREATE TABLE user (id int not null primary key auto_increment,
# email varchar(100) not null default '',
# password varchar(1024) not null default '',
# status varchar(10) not null default 'INACTIVE',
# is_admin int not null default 0);


class User(db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String, unique=True, nullable=False)
    password = db.Column(db.String, nullable=False)
    status = db.Column(db.String, nullable=False)
    is_admin = db.Column(db.Integer, nullable=False)


# mysql comment for creating table

# CREATE TABLE multi_uploads(
#     id int not null primary key auto_increment,
#     uuid_unique varchar(1024) not null default '',
#     job_id varchar(1024) not null default '',
#     total_files varchar(1024) not null default '',
#     file_name varchar(1024) not null default '',
#     file_size int not null default 0,
#     file_type varchar(100) not null default '',
#     emails TEXT,
#     skills TEXT,
#     status TEXT
#     );


class Resumes(db.Model):
    __tablename__ = "multi_uploads"
    id = db.Column(db.Integer, primary_key=True)
    uuid_unique = db.Column(db.String, nullable=False)
    job_id = db.Column(db.String, nullable=False)
    total_files = db.Column(db.String, nullable=False)
    file_name = db.Column(db.String, nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    file_type = db.Column(db.String, nullable=False)
    emails = db.Column(db.String, nullable=False)
    skills = db.Column(db.String, nullable=False)
    db_file_status = db.Column(db.String, nullable=False)
