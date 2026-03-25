import azure.functions as func
import azure.durable_functions as df
import os
from azure.storage.blob import BlobServiceClient

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)
df_bp = df.Blueprint()

@app.route(route="orchestrators/master_orchestrator")
@app.durable_client_input(client_name="client")
async def http_start(req: func.HttpRequest, client):
    instance_id = await client.start_new("master_orchestrator", None)
    return client.create_check_status_response(req, instance_id)

# ORCHESTRATOR
@df_bp.orchestration_trigger(context_name="context")
def master_orchestrator(context: df.DurableOrchestrationContext):
    
    input_data = yield context.call_activity("GetInputDataFn", "mrinput")

    # MAP
    mapper_tasks = []
    for line_tuple in input_data:
        mapper_tasks.append(context.call_activity("Mapper", line_tuple))
    
    map_results = yield context.task_all(mapper_tasks)

    # SHUFFLE
    shuffled_data = yield context.call_activity("Shuffler", map_results)

    # REDUCE 
    reducer_tasks = []
    for k, v in shuffled_data.items():
        reducer_tasks.append(context.call_activity("Reducer", (k, v)))
    
    final_results = yield context.task_all(reducer_tasks)

    return dict(final_results)

@df_bp.activity_trigger(input_name="containerName")
def GetInputDataFn(containerName: str) -> list:
    connect_str = os.getenv("BlobStorageConnection")
    
    if not connect_str:
        raise ValueError("BlobStorageConnection not found")

    blob_service_client = BlobServiceClient.from_connection_string(connect_str)
    container_client = blob_service_client.get_container_client(containerName)

    all_lines = []
    line_offset = 0

    blob_list = container_client.list_blobs()
    for blob in blob_list:
        blob_client = container_client.get_blob_client(blob)
        downloader = blob_client.download_blob()
        content = downloader.readall().decode("utf-8") 
        lines = content.splitlines()
        
        for line in lines:
            if line.strip(): 
                all_lines.append((line_offset, line))
                line_offset += 1

    return all_lines

@df_bp.activity_trigger(input_name="info")
def Mapper(info: tuple):
    _, line = info
    import string
    line = line.translate(str.maketrans('', '', string.punctuation))
    words = line.split()
    return [(word.lower(), 1) for word in words]

@df_bp.activity_trigger(input_name="mapOutputs")
def Shuffler(mapOutputs: list):
    from collections import defaultdict
    grouped = defaultdict(list)
    for mapper_result in mapOutputs:
        for key, value in mapper_result:
            grouped[key].append(value)
    return dict(grouped)

@df_bp.activity_trigger(input_name="item")
def Reducer(item: tuple):
    key, values = item
    return (key, sum(values))

app.register_functions(df_bp)
