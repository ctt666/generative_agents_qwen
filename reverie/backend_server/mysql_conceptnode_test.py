import ast
import datetime

from persona.memory_structures.associative_memory import ConceptNode

from sqlalchemy import create_engine, Column, Integer, String, Sequence, DateTime, Index, and_
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, declarative_base

# 创建基类
Base = declarative_base()

class Node(Base):
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50))
    depth = Column(Integer)
    arr_str = Column(String(512))
    set_str = Column(String(256))
    expiration = Column(DateTime, default=datetime.datetime.now() + datetime.timedelta(days=30))
    create_time = Column(DateTime, default=datetime.datetime.now())
    __tablename__ = 'node_2'
    __table_args__ = (
        Index('idx_create_time', create_time),
    )
    @property
    def arr(self) -> list:
        arr = ast.literal_eval(self.arr_str.__str__())
        print("arr:", arr)
        return arr

    @arr.setter
    def arr(self, value):
        self.arr_str = repr(value)

    @property
    def kw(self) -> set:
        kw = ast.literal_eval(self.set_str.__str__())
        print("set:", kw)
        return kw

    @kw.setter
    def kw(self, value):
        self.set_str = repr(value)



if __name__ == "__main__":
    # 创建数据库引擎
    # can recreate
    engine = create_engine('mysql+mysqlconnector://root:my-secret-pw@172.21.190.72:3306/test')
    Base.metadata.create_all(engine)
    session_func = sessionmaker(bind=engine)
    with session_func() as session:
        try:
            # # add
            # node_1 = Node(name='node_2', depth=1, kw={'interest'}, arr=['hello', 'world'])
            # session.add(node_1)
            # session.commit()
            #
            # nodes = session.query(Node).all()
            # for node in nodes:
            #     print(node.name)
            # Maria Lopez, Isabella Rodriguez, Klaus Mueller
            nodes = session.query(ConceptNode).all()
            for node in nodes:
                if node.type == "thought":
                    print(f"{node.persona_name}:{node.embedding_key}")
                    # print(f"{node.created}:({node.subject}, {node.predicate}, {node.object})/{node.persona_name}-{node.embedding_key}:{node.filling_str}")
                # print(f"{node.created}:{node.last_accessed}")

            # search by limit
            # res = session.query(ConceptNode).order_by(ConceptNode.created.asc()).limit(1000).all()
            # for node in res:
            #     if node.type != "thought":
            #         continue
            #     print(f"{node.created}-{node.persona_name}:{node.embedding_key}\n{node.filling_str}")

            # # delete by expiration
            # current_time = datetime.datetime.now() + datetime.timedelta(days=31)
            # # f = {Node.expiration < current_time}
            # f = and_(Node.name=='node_1', Node.expiration < current_time)
            # item_to_delete = session.query(Node).filter(f)
            # if item_to_delete:
            #     # 删除查询到的数据
            #     delete_count = item_to_delete.delete()
            #     print("delete count:", delete_count)
            #     session.commit()
            # # validate
            # nodes = session.query(Node).all()
            # for node in nodes:
            #     print(node.set_str, node.arr_str)

            # delete_time = datetime.datetime.strptime("2023-02-13 00:00:00", "%Y-%m-%d %H:%M:%S")
            # nodes_to_delete = session.query(ConceptNode).filter(ConceptNode.created > delete_time).all()
            #
            # # 执行删除操作
            # for node in nodes_to_delete:
            #     session.delete(node)
            #
            # # 提交事务
            # session.commit()
        except Exception as err:
            print("=======", err.__str__())