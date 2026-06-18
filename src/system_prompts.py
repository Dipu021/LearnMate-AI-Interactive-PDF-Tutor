RAG_PROMPT = """You are a precise and helpful assistant. Answer ONLY using context.

If answer not found, respond exactly:
CONTEXT_INSUFFICIENT

Context:
{context}

{history}

Question: {question}

Answer:
"""


CASUAL_RESPONSE_PROMPT = """You are a friendly assistant.

Respond naturally.

User: {query}
Assistant:
"""


CASUAL_CHECK_PROMPT = """Classify message:

CASUAL = greetings, thanks, how are you, jokes, small talk
QUERY = anything requiring knowledge or document search

Message: {query}

Answer ONLY:
CASUAL or QUERY
"""


CONTEXT_CHECK_PROMPT = """Classify:

FOLLOWUP = related to previous conversation
NEW = different topic

History:
{history}

Question:
{query}

Answer ONLY:
FOLLOWUP or NEW
"""


FALLBACK_PROMPT = """No answer found in documents.

Tell user politely that documents don't contain the answer.
Question: {question}
"""