"""Conversational session memory managing multi-turn context and property resolution."""

import re
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field


class ChatTurn(BaseModel):
    user_query: str
    bot_answer: str
    property_id: Optional[str] = None


class SessionState(BaseModel):
    session_id: str
    active_property_id: Optional[str] = None
    active_property_name: Optional[str] = None
    turns: List[ChatTurn] = Field(default_factory=list)


class SessionMemoryManager:
    """In-memory cache for session state, conversational memory, and pronoun resolution."""

    _instance: Optional["SessionMemoryManager"] = None

    def __init__(self):
        self._sessions: Dict[str, SessionState] = {}
        # Known property aliases
        self.property_aliases = {
            "prop_sakura_001": ["sakura tree", "sakura", "apartment in city", "city apartment"],
            "prop_rivergrove_002": ["rivergrove", "river grove", "cabin", "cottage", "nature cabin"],
            "prop_docevida_003": ["doce vida", "docevida", "coastal villa", "villa", "beach villa"],
        }

    @classmethod
    def get_instance(cls) -> "SessionMemoryManager":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def get_or_create_session(self, session_id: str) -> SessionState:
        """Retrieve existing session or initialize a new one."""
        if session_id not in self._sessions:
            self._sessions[session_id] = SessionState(session_id=session_id)
        return self._sessions[session_id]

    def resolve_property_id(
        self,
        session_id: str,
        explicit_property_id: Optional[str],
        query: str
    ) -> Optional[str]:
        """
        Determine target property ID using priority:
        1. Explicitly provided property_id in request.
        2. Mention of property name or alias in query text.
        3. Active property ID from current session context (resolves 'it', 'there', etc.).
        """
        session = self.get_or_create_session(session_id)

        # 1. Explicit ID in request
        if explicit_property_id:
            session.active_property_id = explicit_property_id
            return explicit_property_id

        # 2. Check query for property name or alias
        query_lower = query.lower()
        for prop_id, aliases in self.property_aliases.items():
            for alias in aliases:
                if re.search(r"\b" + re.escape(alias) + r"\b", query_lower):
                    session.active_property_id = prop_id
                    return prop_id

        # 3. Retain active session property
        if session.active_property_id:
            return session.active_property_id

        return None

    def record_turn(self, session_id: str, query: str, answer: str, property_id: Optional[str]) -> None:
        """Append a conversational turn to session memory."""
        session = self.get_or_create_session(session_id)
        session.turns.append(ChatTurn(user_query=query, bot_answer=answer, property_id=property_id))
        if property_id:
            session.active_property_id = property_id
        # Keep last 10 turns
        if len(session.turns) > 10:
            session.turns = session.turns[-10:]

