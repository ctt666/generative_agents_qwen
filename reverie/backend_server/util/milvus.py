import logging

from pymilvus import MilvusClient, DataType


class MilvusHelper:
    EMBEDDINGS_COLLECTION_NAME = "a_mem_embeddings"

    def __init__(self, uri, token):
        self.client = MilvusClient(
            uri=uri,
            token=token
        )

    def create_embeddings(self):
        try:
            schema = MilvusClient.create_schema(
                enable_dynamic_field=True,
            )
            schema.add_field(field_name="embedding_key", datatype=DataType.VARCHAR, max_length=2048, is_primary=True)
            schema.add_field(field_name="embedding_value", datatype=DataType.FLOAT_VECTOR, dim=1024)
            index_params = self.client.prepare_index_params()
            index_params.add_index(
                field_name="embedding_value",
                index_type="AUTOINDEX",
                metric_type="COSINE"
            )
            self.client.create_collection(
                collection_name=self.EMBEDDINGS_COLLECTION_NAME,
                schema=schema,
                index_params=index_params
            )
            return True
        except Exception as ex:
            logging.error(f"Failed to create collection: a_mem_embeddings, {ex.__str__()}")
            return False

    def get_embeddings(self):
        return self.client.get_load_state(
            collection_name=self.EMBEDDINGS_COLLECTION_NAME
        )

    # reinsert not throw error: replace or just return
    def insert_data_to_embeddings(self, datas):
        return self.client.insert(
            collection_name=self.EMBEDDINGS_COLLECTION_NAME,
            data=datas
        )

    def delete_data_from_embeddings(self, embedding_key):
        return self.client.delete(
            collection_name=self.EMBEDDINGS_COLLECTION_NAME,
            filter=f"embedding_key=='{embedding_key}'"
        )

    def search_embedding_by_key(self, embedding_keys: list):
        return self.client.get(
            collection_name=self.EMBEDDINGS_COLLECTION_NAME,
            ids=embedding_keys,
            output_fields=["embedding_key", "embedding_value"]
        )

    def search_top_k_embeddings(self, embedding_value, top_k):
        return self.client.search(
            collection_name=self.EMBEDDINGS_COLLECTION_NAME,
            anns_filed="embedding_value",
            data=[embedding_value],
            limit=top_k,
            output_fields=["embedding_key"]
        )



