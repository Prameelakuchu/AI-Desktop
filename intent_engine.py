import re
import logging
from typing import Dict, Any, Optional

try:
    from sentence_transformers import SentenceTransformer, util
    _HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    _HAS_SENTENCE_TRANSFORMERS = False

try:
    from config import settings
except ImportError:
    # Fallback for mocking/testing without config
    class DummySettings:
        INTENT_TEMPLATES = {}
        SEMANTIC_CONFIDENCE_THRESHOLD = 0.6
    settings = DummySettings()

logger = logging.getLogger(__name__)

class IntentEngine:
    """
    Brain of the agent. Implements 2-tier NLP for intent recognition.
    Tier 1: Regex pattern matching
    Tier 2: Semantic similarity (if sentence-transformers is available)
    """

    PATTERNS = [
        # (regex_string, intent_name, entity_group_index_or_None)
        (r'^(?:open|launch|start|run)\s+(.+)$', 'OPEN_APP', 1),
        (r'^close\s+(.+)$', 'CLOSE_WINDOW', 1),
        (r'^(?:minimize all|show desktop|hide all|clear desktop).*$', 'MINIMIZE_ALL', None),
        (r'^(?:maximize|max|fullscreen)\s+(.+)$', 'MAXIMIZE_WINDOW', 1),
        (r'^(?:minimize|min|shrink)\s+(.+)$', 'MINIMIZE_WINDOW', 1),
        (r'^(?:switch to|focus|bring up|go to|change to)\s+(.+)$', 'SWITCH_WINDOW', 1),
        (r'^(?:search|search for|google|look up|find)\s+(.+?)(?:\s+on\s+(google|bing|youtube|duckduckgo))?$', 'SEARCH_WEB', 1),  # group 1=query, group 2=engine
        (r'^(?:open|go to|visit|navigate to)\s+(https?://\S+|\S+\.(?:com|org|net|io|dev|edu|gov)\S*)$', 'OPEN_URL', 1),
        (r'^(?:open|show|browse)\s+(?:my\s+)?(downloads|documents|desktop|pictures|music|videos|home)(?:\s+folder)?$', 'OPEN_FOLDER', 1),
        (r'^(?:lock|lock screen|lock computer|lock my pc)$', 'LOCK_SCREEN', None),
        (r'^(?:volume up|increase volume|louder)$', 'VOLUME_UP', None),
        (r'^(?:volume down|decrease volume|quieter|softer)$', 'VOLUME_DOWN', None),
        (r'^(?:mute|unmute|toggle mute|silence)$', 'VOLUME_MUTE', None),
        (r'^(?:take\s+)?(?:a\s+)?screenshot$', 'SCREENSHOT', None),
        (r'^(?:list|show|what)\s+(?:open\s+)?(?:windows|apps|applications|programs)(?:\s+are\s+(?:open|running))?\??$', 'LIST_WINDOWS', None),
        (r'^(?:shut\s*down|power off|turn off)(?:\s+(?:the\s+)?(?:computer|pc|system))?$', 'SHUTDOWN', None),
        (r'^(?:restart|reboot)(?:\s+(?:the\s+)?(?:computer|pc|system))?$', 'RESTART', None),
        (r'^(?:log\s*off|sign\s*out|log\s*out)$', 'LOG_OFF', None),
    ]

    def __init__(self):
        """Initializes the IntentEngine, compiles regex patterns and loads the semantic model if available."""
        self._compiled_patterns = []
        for pattern_str, intent_name, group_index in self.PATTERNS:
            self._compiled_patterns.append((re.compile(pattern_str, re.IGNORECASE), intent_name, group_index))
        
        self._semantic_available = False
        self._model = None
        self._intent_embeddings = {}
        self._threshold = getattr(settings, 'SEMANTIC_CONFIDENCE_THRESHOLD', 0.6)

        if _HAS_SENTENCE_TRANSFORMERS:
            try:
                self._model = SentenceTransformer('all-MiniLM-L6-v2')
                self._semantic_available = True
                self._precompute_embeddings()
            except Exception as e:
                logger.warning(f"Could not load semantic model: {e}")
        else:
            logger.warning("sentence-transformers not installed. Semantic search unavailable.")

    def _precompute_embeddings(self):
        """Precomputes embeddings for INTENT_TEMPLATES defined in config."""
        templates = getattr(settings, 'INTENT_TEMPLATES', {})
        for intent, phrases in templates.items():
            if phrases:
                self._intent_embeddings[intent] = self._model.encode(phrases, convert_to_tensor=True)

    def parse(self, text: str) -> Dict[str, Any]:
        """
        Parses user input text to determine the intent and associated entities.
        
        Args:
            text (str): The input text from the user.
            
        Returns:
            dict: Parsed data containing intent, entity, confidence, raw_text, and optionally engine.
        """
        normalized_text = text.strip().lower()

        # Tier 1: Regex Match
        for pattern, intent, group_index in self._compiled_patterns:
            match = pattern.match(normalized_text)
            if match:
                result = {
                    'intent': intent,
                    'confidence': 1.0,
                    'raw_text': text,
                    'entity': None
                }
                
                if group_index is not None:
                    result['entity'] = match.group(group_index)
                
                # Special handling for SEARCH_WEB which has an optional engine group
                if intent == 'SEARCH_WEB':
                    engine_group = match.group(2) if len(match.groups()) >= 2 else None
                    if engine_group:
                        result['engine'] = engine_group
                        
                return result

        # Tier 2: Semantic Match
        if self._semantic_available and self._intent_embeddings:
            query_emb = self._model.encode(normalized_text, convert_to_tensor=True)
            best_intent = 'UNKNOWN'
            best_score = 0.0

            for intent, embs in self._intent_embeddings.items():
                cosine_scores = util.cos_sim(query_emb, embs)[0]
                max_score = float(cosine_scores.max())
                if max_score > best_score:
                    best_score = max_score
                    best_intent = intent

            if best_score >= self._threshold:
                entity = self._extract_entity_semantic(normalized_text, best_intent)
                return {
                    'intent': best_intent,
                    'confidence': best_score,
                    'raw_text': text,
                    'entity': entity
                }

        # Tier 3: Unknown
        return {
            'intent': 'UNKNOWN',
            'confidence': 0.0,
            'raw_text': text,
            'entity': None
        }

    def _extract_entity_semantic(self, text: str, intent: str) -> Optional[str]:
        """
        Attempts to extract an entity by stripping known intent verbs/phrases from the text.
        
        Args:
            text (str): The normalized input text.
            intent (str): The matched intent.
            
        Returns:
            Optional[str]: The extracted entity, or None if extraction fails.
        """
        verbs = {
            'OPEN_APP': ['please', 'launch', 'open', 'start', 'run'],
            'CLOSE_WINDOW': ['please', 'close', 'quit', 'exit'],
            'SEARCH_WEB': ['please', 'search for', 'search', 'google', 'look up', 'find'],
            'OPEN_URL': ['please', 'go to', 'visit', 'navigate to', 'open']
        }
        
        if intent not in verbs:
            return None
            
        result = text
        for word in verbs[intent]:
            if result.startswith(word + ' '):
                result = result[len(word)+1:].strip()
            elif result.endswith(' ' + word):
                result = result[:-len(word)-1].strip()
                
        return result if result != text else None
