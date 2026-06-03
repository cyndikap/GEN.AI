from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential

class AzureKB:
    def __init__(self, endpoint, index_name, api_key):
        self.client = SearchClient(
            endpoint=endpoint,
            index_name=index_name,
            credential=AzureKeyCredential(api_key)
        )

    def search(self, query, top_k=3):
        results = self.client.search(
            search_text=query,
            top=top_k
        )

        chunks = []
        for doc in results:
            content = doc.get("content") or doc.get("chunk") or ""
            if content:
                chunks.append(content)

        return chunks
