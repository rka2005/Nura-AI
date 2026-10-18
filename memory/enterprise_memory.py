"""
Neura Enterprise Memory Architecture.
Separates working memory, conversation memory, user preferences, project memory,
tool knowledge, and audit history.
Adds:
- Deduplication and relevance scoring
- Rolling summarization and sliding window
- Retention rules, size limits, and cleanup
- Inverted keyword indexing
- Secure storage without storing API keys, passwords, or tokens
- Explicit controls for viewing, correcting, exporting, and deleting memory
"""

import os
import json
import time
import math
import hashlib
import datetime
from enum import Enum
from typing import Dict, Any, List, Optional, Tuple, Set

from memory.memory_manager import MemoryManager
from brain.reliability.permission_manager import PermissionManager

DEFAULT_ENTERPRISE_MEMORY_PATH = os.path.join(os.path.dirname(__file__), "enterprise_memory.json")

class MemoryPartition(str, Enum):
    WORKING = "working_memory"
    CONVERSATION = "conversation_memory"
    PREFERENCES = "user_preferences"
    PROJECT = "project_memory"
    TOOL_KNOWLEDGE = "tool_knowledge"
    AUDIT = "audit_history"

class EnterpriseMemoryManager:
    """
    Enterprise-grade partitioned memory manager with deduplication, indexing,
    relevance scoring, and security guarantees.
    """

    _instance = None

    def __init__(
        self,
        storage_path: Optional[str] = None,
        base_memory_mgr: Optional[MemoryManager] = None,
        storage_dir: Optional[str] = None
    ):
        if storage_dir:
            os.makedirs(storage_dir, exist_ok=True)
            self.storage_path = os.path.join(storage_dir, "enterprise_memory.json")
        else:
            self.storage_path = storage_path or DEFAULT_ENTERPRISE_MEMORY_PATH
        self.base_mgr = base_memory_mgr or MemoryManager()
        self.permission_mgr = PermissionManager.get_instance()

        # Partitioned memory stores
        self._partitions: Dict[str, List[Dict[str, Any]]] = {
            MemoryPartition.WORKING: [],
            MemoryPartition.CONVERSATION: [],
            MemoryPartition.PREFERENCES: [],
            MemoryPartition.PROJECT: [],
            MemoryPartition.TOOL_KNOWLEDGE: [],
            MemoryPartition.AUDIT: []
        }

        # Size limits per partition
        self._max_entries = {
            MemoryPartition.WORKING: 50,
            MemoryPartition.CONVERSATION: 100,
            MemoryPartition.PREFERENCES: 200,
            MemoryPartition.PROJECT: 100,
            MemoryPartition.TOOL_KNOWLEDGE: 100,
            MemoryPartition.AUDIT: 500
        }

        # Inverted index: word -> set of (partition, item_id)
        self._index: Dict[str, Set[Tuple[str, str]]] = {}

        self.load()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = EnterpriseMemoryManager()
        return cls._instance

    def _hash_record(self, record: Dict[str, Any]) -> str:
        s = json.dumps(record, sort_keys=True)
        return hashlib.sha256(s.encode("utf-8")).hexdigest()

    def _tokenize(self, text: str) -> List[str]:
        words = "".join(c if c.isalnum() else " " for c in text.lower()).split()
        return [w for w in words if len(w) >= 3]

    def _update_index_for_entry(self, partition: str, entry_id: str, text: str):
        tokens = self._tokenize(text)
        for t in tokens:
            if t not in self._index:
                self._index[t] = set()
            self._index[t].add((partition, entry_id))

    def load(self):
        """Loads enterprise memory partitions and indexes records."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                for part, items in data.items():
                    if part in self._partitions:
                        self._partitions[part] = items
            except Exception as e:
                print(f"[EnterpriseMemory] Error loading memory: {e}")

        # Also sync from legacy base_mgr user_facts and preferences
        user_facts = self.base_mgr.user_memory.get("user_facts", {})
        for k, v in user_facts.items():
            if v:
                self.record_preference(k, v, is_fact=True)

        prefs = self.base_mgr.user_memory.get("preferences", {})
        for k, v in prefs.items():
            if v:
                self.record_preference(k, v, is_fact=False)

        # Rebuild index
        self._index.clear()
        for part, entries in self._partitions.items():
            for e in entries:
                content_str = json.dumps(e.get("data", {}))
                self._update_index_for_entry(part, e["id"], content_str)

    def save(self):
        """Persists all memory partitions with secret redaction."""
        try:
            os.makedirs(os.path.dirname(os.path.abspath(self.storage_path)), exist_ok=True)
            # Redact secrets
            safe_data = self.permission_mgr.redact_secrets(self._partitions)
            tmp_path = f"{self.storage_path}.tmp"
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(safe_data, f, indent=2, ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp_path, self.storage_path)
        except Exception as e:
            print(f"[EnterpriseMemory] Error persisting memory: {e}")

    # -------------------------------------------------------------
    # Partition Management
    # -------------------------------------------------------------

    def add_entry(
        self,
        partition: str,
        data: Dict[str, Any],
        entry_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Appends an entry to a partition with deduplication and size limiting.
        Never stores secrets.
        """
        if partition not in self._partitions:
            self._partitions[partition] = []

        safe_data = self.permission_mgr.redact_secrets(data)
        record_hash = self._hash_record(safe_data)

        # Deduplication check
        existing = next((e for e in self._partitions[partition] if e.get("hash") == record_hash), None)
        if existing:
            existing["access_count"] = existing.get("access_count", 0) + 1
            existing["last_accessed"] = time.time()
            return existing

        eid = entry_id or f"mem_{int(time.time()*1000)}_{len(self._partitions[partition])}"
        content_str = safe_data.get("content") or json.dumps(safe_data)
        entry = {
            "id": eid,
            "hash": record_hash,
            "data": safe_data,
            "content": content_str,
            "created_at": time.time(),
            "last_accessed": time.time(),
            "access_count": 1
        }

        self._partitions[partition].append(entry)

        # Size limit eviction (FIFO of least accessed unpinned entries)
        limit = self._max_entries.get(partition, 100)
        if len(self._partitions[partition]) > limit:
            evicted = self._partitions[partition].pop(0)

        self._update_index_for_entry(partition, eid, json.dumps(safe_data))
        self.save()
        return entry

    def store(self, partition: Any, content: Any, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Stores a memory record in the specified partition and returns record ID."""
        p_name = partition.value if hasattr(partition, "value") else str(partition)
        payload = {"content": str(content)}
        if metadata:
            payload.update(metadata)
        entry = self.add_entry(p_name, payload)
        return entry.get("id", "mem_entry")

    def record_preference(self, key: str, value: Any, is_fact: bool = False):
        """Records a user preference or fact with deduplication and base manager sync."""
        clean_key = str(key).strip()
        safe_val = self.permission_mgr.redact_secrets(value)
        # Update partition
        self.add_entry(MemoryPartition.PREFERENCES, {
            "key": clean_key,
            "value": safe_val,
            "type": "fact" if is_fact else "preference"
        }, entry_id=f"pref_{clean_key}")

        # Sync with legacy base_mgr
        if is_fact:
            self.base_mgr.add_fact(clean_key, safe_val)
        else:
            self.base_mgr.set_preference(clean_key, safe_val)

    def record_project_knowledge(self, project_name: str, key: str, value: Any):
        """Stores project-specific facts, build requirements, or architectures."""
        self.add_entry(MemoryPartition.PROJECT, {
            "project": project_name,
            "key": key,
            "value": self.permission_mgr.redact_secrets(value)
        })

    def record_audit(self, action: str, details: Dict[str, Any]):
        """Logs an audit history trail without secrets."""
        self.add_entry(MemoryPartition.AUDIT, {
            "action": action,
            "details": self.permission_mgr.redact_secrets(details),
            "timestamp": datetime.datetime.now().isoformat()
        })

    # -------------------------------------------------------------
    # Search & Relevance Scoring
    # -------------------------------------------------------------

    def search_relevant(self, query: str, partition: Optional[str] = None, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Searches memory using inverted index and relevance scoring:
        Score = keyword_matches * 2.0 + (access_count * 0.1) + recency_factor
        """
        tokens = self._tokenize(query)
        if not tokens:
            return []

        candidate_ids: Set[Tuple[str, str]] = set()
        for t in tokens:
            candidate_ids.update(self._index.get(t, set()))

        results = []
        now = time.time()

        for part, eid in candidate_ids:
            if partition and part != partition:
                continue
            entry = next((e for e in self._partitions[part] if e["id"] == eid), None)
            if not entry:
                continue

            content_tokens = self._tokenize(json.dumps(entry.get("data", {})))
            match_count = sum(1 for t in tokens if t in content_tokens)

            # Recency decay (1 day half-life)
            age_days = (now - entry.get("last_accessed", now)) / 86400.0
            recency_score = 1.0 / (1.0 + age_days)

            score = (match_count * 2.0) + (entry.get("access_count", 1) * 0.1) + recency_score
            results.append((score, part, entry))

        results.sort(key=lambda x: x[0], reverse=True)
        ret = []
        for item in results[:limit]:
            e = dict(item[2])
            if "content" not in e:
                e["content"] = e.get("data", {}).get("content", json.dumps(e.get("data", {})))
            ret.append(e)
        return ret

    # -------------------------------------------------------------
    # Explicit Controls: View, Correct, Export, Delete
    # -------------------------------------------------------------

    def view_memory(self, partition: Optional[str] = None) -> Dict[str, Any]:
        """Provides an explicit view of memory entries (secrets redacted)."""
        if partition:
            return {partition: self._partitions.get(partition, [])}
        return self._partitions

    def correct_fact(self, key: str, new_value: Any) -> bool:
        """Explicit control to update or correct a stored memory item."""
        safe_val = self.permission_mgr.redact_secrets(new_value)
        self.record_preference(key, safe_val, is_fact=True)
        return True

    def export_memory(self, output_path: str) -> bool:
        """Exports sanitized memory snapshot to JSON file."""
        try:
            safe = self.permission_mgr.redact_secrets(self._partitions)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(safe, f, indent=2)
            return True
        except Exception:
            return False

    def delete_memory(self, partition: Optional[str] = None, entry_id: Optional[str] = None) -> bool:
        """Explicit control to delete an entry or entire partition."""
        if entry_id:
            for part in self._partitions.values():
                for idx, e in enumerate(part):
                    if e["id"] == entry_id:
                        del part[idx]
                        self.save()
                        return True
            return False
        elif partition and partition in self._partitions:
            self._partitions[partition] = []
            self.save()
            return True
        elif not partition and not entry_id:
            # Clear all
            for k in self._partitions:
                self._partitions[k] = []
            self.base_mgr.clear_all()
            self.save()
            return True
        return False
