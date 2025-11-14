from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker


class MysqlHelper:
    MYSQL_BASE = declarative_base()
    def __init__(self, root_passwd, url):
        self.engine = create_engine(f'mysql+mysqlconnector://root:{root_passwd}@{url}')
        self.MYSQL_BASE.metadata.create_all(self.engine)

    def get_session_func(self):
        return sessionmaker(bind=self.engine)