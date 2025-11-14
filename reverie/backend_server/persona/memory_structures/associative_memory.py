"""
Author: Joon Sung Park (joonspk@stanford.edu)

File: associative_memory.py
Description: Defines the core long-term memory module for generative agents.

Note (May 1, 2023) -- this class is the Memory Stream module in the generative
agents paper. 
"""
import logging
import sys
from abc import ABC, abstractmethod

sys.path.append('../../')

import json
import datetime
import ast

from global_methods import *
from backend_server.util import milvus, mysql
from backend_server.utils import *

from sqlalchemy import create_engine, Column, Integer, String, Sequence, DateTime, Index, or_, and_


# TODO-13: add mysql orm
class ConceptNode(mysql.MysqlHelper.MYSQL_BASE):
  id = Column(Integer, primary_key=True, autoincrement=True)
  # TODOx: remember to add name
  persona_name = Column(String(50))
  node_id= Column(String(50))
  node_count = Column(Integer)
  type_count = Column(Integer)
  type = Column(String(50))
  depth = Column(Integer)
  expiration = Column(DateTime, default=datetime.datetime.now() + datetime.timedelta(days=30))
  created = Column(DateTime, default=datetime.datetime.now())
  last_accessed = Column(DateTime, default=datetime.datetime.now())
  subject = Column(String(60))
  predicate = Column(String(60))
  object = Column(String(256))
  description = Column(String(1024))
  embedding_key = Column(String(2048))
  poignancy = Column(Integer)
  keywords_str = Column(String(256))
  filling_str = Column(String(4096))
  __tablename__ = 'concept_nodes'
  __table_args__ = (
    Index('idx_create_time', created),
    Index('idx_persona', persona_name),
    Index('idx_subject', subject),
    Index('idx_object', object),
    Index('idx_predicate', predicate)
  )

  @property
  def filling(self) -> list:
    return  ast.literal_eval(self.filling_str.__str__())

  @filling.setter
  def filling(self, value):
    if value:
      self.filling_str = repr(value[:1024])

  @property
  def keywords(self) -> set:
    return ast.literal_eval(self.keywords_str.__str__())

  @keywords.setter
  def keywords(self, value):
    self.keywords_str = repr(value)

  # TODOx: update ConceptNode init
  # def __init__(self,
  #              node_id, node_count, type_count, node_type, depth,
  #              created, expiration,
  #              s, p, o,
  #              description, embedding_key, poignancy, keywords, filling):
  #   self.node_id = node_id
  #   self.node_count = node_count
  #   self.type_count = type_count
  #   self.type = node_type # thought / event / chat
  #   self.depth = depth
  #
  #   self.created = created
  #   self.expiration = expiration
  #   self.last_accessed = self.created
  #
  #   self.subject = s
  #   self.predicate = p
  #   self.object = o
  #
  #   self.description = description
  #   self.embedding_key = embedding_key
  #   self.poignancy = poignancy
  #   self.keywords = keywords
  #   self.filling = filling


  def spo_summary(self): 
    return (self.subject, self.predicate, self.object)

  def __eq__(self, other):
    if isinstance(other, ConceptNode):
      return self.embedding_key == other.embedding_key
    return False

  def __hash__(self):
    return hash(self.embedding_key)

# TODO-1: add milvus_client and mysql_client; update load
class AssociativeMemory: 
  def __init__(self, f_saved, name):
    self.id_to_node = dict()

    self.seq_event = []
    self.seq_thought = []
    self.seq_chat = []

    self.kw_to_event = dict()
    self.kw_to_thought = dict()
    self.kw_to_chat = dict()

    self.kw_strength_event = dict()
    self.kw_strength_thought = dict()

    # self.embeddings = json.load(open(f_saved + "/embeddings.json"))

    # init embeddings transformer
    self.embeddings_transformer = EmbeddingsMilvusTransformer(milvus.MilvusHelper(milvus_url, milvus_token), 3)

    # init nodes transformer
    self.nodes_transformer = ConceptNodesMysqlTransformer(mysql.MysqlHelper(mysql_root_passwd, mysql_url), 3)

    nodes_load = self.nodes_transformer.load(name)
    # nodes_load = json.load(open(f_saved + "/nodes.json"))
    for count, node in enumerate(nodes_load):
      if node.type == "event":
        self.init_event(node)
      if node.type == "thought":
        self.init_thought(node)
      if node.type == "chat":
        self.init_chat(node)

    kw_strength_load = json.load(open(f_saved + "/kw_strength.json"))
    if kw_strength_load["kw_strength_event"]: 
      self.kw_strength_event = kw_strength_load["kw_strength_event"]
    if kw_strength_load["kw_strength_thought"]: 
      self.kw_strength_thought = kw_strength_load["kw_strength_thought"]

  def refresh(self):
    self.seq_event = self.seq_event[:event_cache_num]
    self.seq_thought = self.seq_thought[:thought_cache_num]
    self.seq_chat = self.seq_chat[:chat_cache_num]

  # TODO-15: delete nodes and embeddings
  def save(self, out_json): 
    r = dict()
    r["kw_strength_event"] = self.kw_strength_event
    r["kw_strength_thought"] = self.kw_strength_thought
    with open(out_json+"/kw_strength.json", "w") as outfile:
      json.dump(r, outfile)

  def init_event(self, node):
    # Creating various dictionary cache for fast access.
    self.seq_event[0:0] = [node]
    for kw in node.keywords:
      if kw in self.kw_to_event:
        self.kw_to_event[kw][0:0] = [node]
      else:
        self.kw_to_event[kw] = [node]

    self.id_to_node[node.node_id] = node

  def init_thought(self, node):
    # Creating various dictionary cache for fast access.
    self.seq_thought[0:0] = [node]
    for kw in node.keywords:
      if kw in self.kw_to_thought:
        self.kw_to_thought[kw][0:0] = [node]
      else:
        self.kw_to_thought[kw] = [node]

    self.id_to_node[node.node_id] = node

  def init_chat(self, node):
    self.seq_chat[0:0] = [node]
    for kw in node.keywords:
      if kw in self.kw_to_chat:
        self.kw_to_chat[kw][0:0] = [node]
      else:
        self.kw_to_chat[kw] = [node]
    self.id_to_node[node.node_id] = node

    # TODO-5: add writing mysql, update embedding;
  def add_event(self, persona_name, created, expiration, s, p, o,
                      description, keywords, poignancy, 
                      embedding_pair, filling):
    # Setting up the node ID and counts.
    node_count = len(self.id_to_node.keys()) + 1
    type_count = len(self.seq_event) + 1
    node_type = "event"
    node_id = f"node_{str(node_count)}"
    depth = 0

    # Node type specific clean up. 
    if "(" in description: 
      description = (" ".join(description.split()[:3]) 
                     + " " 
                     +  description.split("(")[-1][:-1])

    # Creating the <ConceptNode> object.
    node = ConceptNode(persona_name=persona_name, node_id=node_id, node_count=node_count, type_count=type_count, type=node_type, depth=depth,
                       subject=s, predicate=p, object=o, created=created, expiration=expiration,
                       description=description, embedding_key=embedding_pair[0],
                       poignancy=poignancy, keywords=keywords, filling=filling, last_accessed = created)

    # Creating various dictionary cache for fast access. 
    self.seq_event[0:0] = [node]
    keywords = [i.lower() for i in keywords]
    for kw in keywords: 
      if kw in self.kw_to_event: 
        self.kw_to_event[kw][0:0] = [node]
      else: 
        self.kw_to_event[kw] = [node]
    self.id_to_node[node_id] = node 

    # Adding in the kw_strength
    if f"{p} {o}" != "is idle":  
      for kw in keywords: 
        if kw in self.kw_strength_event: 
          self.kw_strength_event[kw] += 1
        else: 
          self.kw_strength_event[kw] = 1
    self.embeddings_transformer.insert(embedding_pair[0], embedding_pair[1])
    self.nodes_transformer.add_node(node)

    return node

  # TODO-6: add writing mysql; update embedding
  def add_thought(self, persona_name, created, expiration, s, p, o,
                        description, keywords, poignancy, 
                        embedding_pair, filling):
    print(f'thought: {description}, s: {s}, p:{p}, o:{o}')
    # Setting up the node ID and counts.
    node_count = len(self.id_to_node.keys()) + 1
    type_count = len(self.seq_thought) + 1
    node_type = "thought"
    node_id = f"node_{str(node_count)}"
    depth = 1
    if filling:
      depth += max([self.id_to_node[i].depth for i in filling])

    # Creating the <ConceptNode> object.
    # depth貌似没有发挥作用
    node = ConceptNode(persona_name=persona_name, node_id=node_id, node_count=node_count, type_count=type_count, type=node_type, depth=depth,
                       subject=s, predicate=p, object=o, created=created, expiration=expiration,
                       description=description, embedding_key=embedding_pair[0], poignancy=poignancy, keywords=keywords, filling=filling, last_accessed = created)

    # Creating various dictionary cache for fast access. 
    self.seq_thought[0:0] = [node]
    keywords = [i.lower() for i in keywords]
    for kw in keywords: 
      if kw in self.kw_to_thought: 
        self.kw_to_thought[kw][0:0] = [node]
      else: 
        self.kw_to_thought[kw] = [node]
    self.id_to_node[node_id] = node 

    # Adding in the kw_strength
    # 貌似没有什么作用
    if f"{p} {o}" != "is idle":  
      for kw in keywords: 
        if kw in self.kw_strength_thought: 
          self.kw_strength_thought[kw] += 1
        else: 
          self.kw_strength_thought[kw] = 1
    self.embeddings_transformer.insert(embedding_pair[0], embedding_pair[1])
    self.nodes_transformer.add_node(node)

    return node

  # TODO-7: add daemon writing mysql; update embedding
  def add_chat(self, persona_name, created, expiration, s, p, o,
                     description, keywords, poignancy, 
                     embedding_pair, filling):
    # Setting up the node ID and counts.
    node_count = len(self.id_to_node.keys()) + 1
    type_count = len(self.seq_chat) + 1
    node_type = "chat"
    node_id = f"node_{str(node_count)}"
    depth = 0

    # Creating the <ConceptNode> object.
    node = ConceptNode(persona_name=persona_name, node_id=node_id, node_count=node_count, type_count=type_count, type=node_type, depth=depth,
                       subject=s, predicate=p, object=o, created=created, expiration=expiration,
                       description=description, embedding_key=embedding_pair[0], poignancy=poignancy, keywords=keywords, filling=filling, last_accessed = created)
    logging.info(f"add chat node start: {node.embedding_key}")
    # Creating various dictionary cache for fast access. 
    self.seq_chat[0:0] = [node]
    keywords = [i.lower() for i in keywords]
    for kw in keywords: 
      if kw in self.kw_to_chat: 
        self.kw_to_chat[kw][0:0] = [node]
      else: 
        self.kw_to_chat[kw] = [node]
    self.id_to_node[node_id] = node 
    self.embeddings_transformer.insert(embedding_pair[0], embedding_pair[1])
    self.nodes_transformer.add_node(node)
    logging.info(f"add chat node end: {node.embedding_key}")
    return node

  def get_summarized_latest_events(self, retention): 
    ret_set = set()
    for e_node in self.seq_event[:retention]: 
      ret_set.add(e_node.spo_summary())
    return ret_set

  def get_str_seq_events(self): 
    ret_str = ""
    for count, event in enumerate(self.seq_event): 
      ret_str += f'{"Event", len(self.seq_event) - count, ": ", event.spo_summary(), " -- ", event.description}\n'
    return ret_str

  def get_str_seq_thoughts(self): 
    ret_str = ""
    for count, event in enumerate(self.seq_thought): 
      ret_str += f'{"Thought", len(self.seq_thought) - count, ": ", event.spo_summary(), " -- ", event.description}'
    return ret_str

  def get_str_seq_chats(self): 
    ret_str = ""
    for count, event in enumerate(self.seq_chat): 
      ret_str += f"with {event.object.content} ({event.description})\n"
      ret_str += f'{event.created.strftime("%B %d, %Y, %H:%M:%S")}\n'
      for row in event.filling: 
        ret_str += f"{row[0]}: {row[1]}\n"
    return ret_str

  # TODO-10: replace by mysql search: index(s, o)
  def retrieve_relevant_thoughts(self, s_content, p_content, o_content): 
    conditions = and_(
      ConceptNode.type == 'thought',
      or_(
      ConceptNode.subject == s_content,
      ConceptNode.object == s_content,
      ConceptNode.subject == o_content,
      ConceptNode.object == o_content,
      ConceptNode.predicate == p_content,
    ))
    nodes = self.nodes_transformer.search(conditions)

    return set(nodes)

  # TODO-9: replace with mysql search
  def retrieve_relevant_events(self, s_content, p_content, o_content):
    conditions = and_(
      ConceptNode.type == 'event',
      or_(
        ConceptNode.subject == s_content,
        ConceptNode.object == s_content,
        ConceptNode.subject == o_content,
        ConceptNode.object == o_content,
        ConceptNode.predicate == p_content,
      ))
    nodes = self.nodes_transformer.search(conditions)

    return set(nodes)

  def get_last_chat(self, target_persona_name): 
    if target_persona_name.lower() in self.kw_to_chat: 
      return self.kw_to_chat[target_persona_name.lower()][0]
    else: 
      return False

class ConceptNodesTransformer(ABC):
      @abstractmethod
      def load(self, persona_name):
        pass

      @abstractmethod
      def add_node(self, node: ConceptNode):
        pass

      @abstractmethod
      def delete_expiration(self):
        pass

      @abstractmethod
      def search(self, conditions):
        pass

class ConceptNodesMysqlTransformer(ConceptNodesTransformer):
  def __init__(self, mysql_helper: mysql.MysqlHelper, retry_count: int):
    self.mysql_helper = mysql_helper
    self.retry_count = retry_count

  def search(self, conditions):
    for i in range(self.retry_count):
      try:
        session_func = self.mysql_helper.get_session_func()
        with session_func() as session:
          nodes = session.query(ConceptNode).filter(conditions).all()
        logging.info(f"load nodes, count: {len(nodes)}, {conditions}")
        return nodes
      except Exception as ex:
        logging.error(f"load error: {ex.__str__()}")

  def add_node(self, node: ConceptNode):
    for i in range(self.retry_count):
      try:
        session_func = self.mysql_helper.get_session_func()
        with session_func() as session:
          session.add(node)
          session.expire_on_commit = False
          session.commit()
        break
      except Exception as ex:
        logging.error(f"add_node error: {ex.__str__()}, {node.type}-node: {node.embedding_key}")

  def load(self, persona_name):
    for i in range(self.retry_count):
      try:
        session_func = self.mysql_helper.get_session_func()
        with session_func() as session:
          nodes = session.query(ConceptNode).filter_by(persona_name=persona_name).order_by(ConceptNode.created.desc()).limit(load_limit).all()
        logging.info(f"load nodes, count: {len(nodes)}")
        return nodes
      except Exception as ex:
        logging.error(f"load error: {ex.__str__()}")

  def delete_expiration(self):
    for i in range(self.retry_count):
      try:
        session_func = self.mysql_helper.get_session_func()
        with session_func() as session:
          current_time = datetime.datetime.now()
          item_to_delete = session.query(ConceptNode).filter(ConceptNode.expiration < current_time)
          if item_to_delete:
            # 删除查询到的数据
            delete_count = item_to_delete.delete()
            print("delete count:", delete_count)
            session.commit()
        logging.info(f"delete expiration nodes, count: {len(item_to_delete)}")
        break
      except Exception as ex:
        logging.error(f"load error: {ex.__str__()}")

class EmbeddingsTransformer(ABC):
  @abstractmethod
  def get(self, embedding_key):
    pass

  @abstractmethod
  def insert(self, embedding_key, embedding_value):
    pass

  @abstractmethod
  def delete(self, embedding_key):
    pass

  @abstractmethod
  def search_top_k(self, embedding_value, top_k):
    pass

  @abstractmethod
  def exist(self, embedding_key):
    pass

class EmbeddingsMilvusTransformer(EmbeddingsTransformer):
  def __init__(self, milvus_helper: milvus.MilvusHelper, retry_count):
    self.milvus_helper = milvus_helper
    self.retry_count = retry_count
    self.milvus_helper.create_embeddings()

  def get(self, embedding_key):
    ek = embedding_key.replace("'", "")
    for i in range(self.retry_count):
      try:
        res = self.milvus_helper.search_embedding_by_key([ek])
        if len(res) > 0:
          return res[0]["embedding_value"]
        break
      except Exception as ex:
        logging.error(f"get embedding '{embedding_key}' err: {ex.__str__()}")

  def insert(self, embedding_key, embedding_value):
    ek = embedding_key.replace("'", "")
    for i in range(self.retry_count):
      try:
        self.milvus_helper.insert_data_to_embeddings([{"embedding_key": ek, "embedding_value": embedding_value}])
        break
      except Exception as ex:
        logging.error(f"insert embedding '{embedding_key}' err: {ex.__str__()}")

  def delete(self, embedding_key):
    ek = embedding_key.replace("'", "")
    for i in range(self.retry_count):
      try:
        self.milvus_helper.delete_data_from_embeddings(ek)
        break
      except Exception as ex:
        logging.error(f"delete embedding '{embedding_key}' err: {ex.__str__()}")

  def search_top_k(self, embedding_value, top_k):
    for i in range(self.retry_count):
      try:
        res = self.milvus_helper.search_top_k_embeddings(embedding_value, top_k)
        return [item["embedding_key"] for item in res]
      except Exception as ex:
        logging.error(f"search_top_k embedding err: {ex.__str__()}")

  def exist(self, embedding_key):
    ek = embedding_key.replace("'", "")
    for i in range(self.retry_count):
      try:
        res = self.milvus_helper.search_embedding_by_key([ek])
        return len(res) > 0
      except Exception as ex:
        logging.error(f"get embedding '{embedding_key}' exist err: {ex.__str__()}")