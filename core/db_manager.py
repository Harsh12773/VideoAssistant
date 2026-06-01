import uuid
from datetime import datetime
from core.vector_store import get_chroma_client, MEETINGS_COLLECTION

class DatabaseManager:
    def __init__(self):
        self._collection = None

    @property
    def collection(self):
        if self._collection is None:
            client = get_chroma_client()
            self._collection = client.get_or_create_collection(MEETINGS_COLLECTION)
        return self._collection

    def save_meeting(self, meeting_id: str, title: str, source: str, language: str, summary: str, action_items: str, decisions: str, questions: str, transcript: str):
        metadata = {
            "title": title,
            "source": source,
            "language": language,
            "summary": summary,
            "action_items": action_items,
            "key_decisions": decisions,
            "open_questions": questions,
            "created_at": datetime.utcnow().isoformat(),
            "transcript": transcript[:1000] # snippet fallback
        }
        # Chroma stores a document text and its associated metadata
        self.collection.add(
            ids=[meeting_id],
            documents=[transcript], # Store full transcript as the primary document
            metadatas=[metadata]
        )

    def get_past_meetings(self):
        try:
            results = self.collection.get(include=["metadatas"])
            meetings = []
            if results and "metadatas" in results:
                for idx, mid in enumerate(results["ids"]):
                    meta = results["metadatas"][idx]
                    meetings.append({
                        "id": mid,
                        "title": meta.get("title", "Untitled"),
                        "created_at": meta.get("created_at", "")
                    })
            # Sort by creation date descending
            meetings.sort(key=lambda x: x["created_at"], reverse=True)
            return meetings
        except Exception as e:
            print("Error loading past meetings:", e)
            return []

    def get_meeting_by_id(self, meeting_id: str):
        try:
            results = self.collection.get(ids=[meeting_id], include=["metadatas", "documents"])
            if results and results["ids"]:
                meta = results["metadatas"][0]
                # Merge document and metadata back
                meta["transcript"] = results["documents"][0]
                meta["id"] = meeting_id
                return meta
        except Exception as e:
            print("Error loading meeting by ID:", e)
        return None
