# Copy and paste your OpenAI API Key
openai_api_key = "sk-a9b82db264024f37bb5054b48cb799be"
# openai_api_base = "http://127.0.0.1:11434/v1"
openai_api_base = "https://dashscope.aliyuncs.com/compatible-mode/v1"
model = "qwen3-235b-a22b"
# model = "qwen2.5-coder:14b"
# Put your name
key_owner = "ctt"

maze_assets_loc = "../../environment/frontend_server/static_dirs/assets"
env_matrix = f"{maze_assets_loc}/the_ville/matrix"
env_visuals = f"{maze_assets_loc}/the_ville/visuals"

fs_storage = "../../environment/frontend_server/storage"
fs_temp_storage = "../../environment/frontend_server/temp_storage"

collision_block_id = "32125"

# Verbose
debug = True

# mysql
load_limit = 3000
mysql_root_passwd = "my-secret-pw"
mysql_url = "172.21.190.72:3306/test"

# milvus
milvus_url = "http://172.21.190.72:19530"
milvus_token = "root:Milvus"

# a_mem
event_cache_num = 1000
thought_cache_num = 1000
chat_cache_num = 100