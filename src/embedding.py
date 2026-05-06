from langchain_openai import AzureOpenAIEmbeddings
from .config import AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_VERSION, AZURE_DEPLOYMENT_NAME

def get_embeddings_model():
    """
    Initializes and returns the Azure OpenAI Embeddings model.
    """
    return AzureOpenAIEmbeddings(
        azure_deployment=AZURE_DEPLOYMENT_NAME,
        openai_api_key=AZURE_OPENAI_API_KEY,
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        openai_api_version=AZURE_OPENAI_API_VERSION,
        chunk_size=1000,
        max_retries=5
    )

def embed_texts(texts: list[str], model=None):
    """
    Generates embeddings for a list of texts.
    """
    if model is None:
        model = get_embeddings_model()
    return model.embed_documents(texts)
