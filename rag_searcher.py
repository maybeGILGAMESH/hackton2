from collections import defaultdict

import clip
import numpy as np
import torch
from langchain.vectorstores import FAISS
from langchain_core.embeddings import Embeddings
from PIL import Image


class CLIPImageEmbeddings(Embeddings):
    def __init__(self, device):
        self.device = device
        self.model, self.preprocess = clip.load("ViT-B/16", device=self.device)

    def embed_documents(self, texts):
        # Not needed for this use case since we are only doing query embedding
        raise NotImplementedError

    def embed_query(self, image_path):
        # Use the provided `vectorize_img` function
        return self.vectorize_img(image_path)

    def vectorize_img(self, img_path):
        # Preprocess image and get embedding
        img = self.preprocess(Image.open(img_path)).unsqueeze(0).to(self.device)
        with torch.no_grad():
            embedding = self.model.encode_image(img)
        embedding /= np.linalg.norm(embedding)
        return embedding.cpu().numpy()


class RAGSearcher:
    def __init__(self, device, vectorstore_path: str):
        self.embedder = CLIPImageEmbeddings(device)
        self.vectorstore = FAISS.load_local(vectorstore_path, embedder)

    def search(self, query_path):
        query_vector = self.embedder.embed_query(query_path)
        results = self.vectorstore.similarity_search_with_score_by_vector(
            query_vector.flatten(), k=5
        )
        final_class = self._find_best_class_id(results)
        if final_class > 0.7:
            return final_class
        else:
            return "There are no related object."

    def _find_best_class_id(results):
        """
        Analyzes search results to find the class with the lowest cumulative distance.

        This version assumes every filename is correctly formatted as 'OXXXX_YYYYYY.jpg',
        where the class ID is the numeric part 'XXXX'.

        Args:
            results (list): A list of tuples, where each tuple contains a
                            langchain Document object and a distance score.

        Returns:
            int: The integer ID of the class with the least cumulative distance.
                Returns None if the input list is empty.
        """
        class_scores = defaultdict(float)

        for doc, score in results:
            # Directly parse the class ID from the guaranteed filename format
            class_id_str = doc.page_content.split("_")[0][1:]
            class_id = int(class_id_str)

            # Add the score to the cumulative total for that class ID
            class_scores[class_id] += score

        # Find and return the class ID with the minimum cumulative score
        best_id = min(class_scores, key=class_scores.get)
        return best_id
