# Batch hw2: 5 tasks from stage heldout_web

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. Name the capital providers most likely to fill one slot of a deal's capital stack: institutions (development finance institutions, development banks, guarantors, commercial and local banks, funds, impact investors, insurers) that provide this instrument, in this country or region, for this kind of asset, at about this size. Use web search to check what institutions actually do; you have no database. Rank the strongest candidates first.
Answer with ONLY a JSON array (no prose, no code fence) of up to 25 objects: [{"name": "<institution's full official name>", "reason": "<one or two sentences: why it fits, from what you found>"}]

## ANSWER FORMAT (every task)

The system prompt asks for a JSON array; put that array in `items`, and also report `searches`, `urls` and `evidence` (verbatim excerpts of what you read).
JSON schema: {"$defs":{"WebItem":{"properties":{"name":{"description":"The institution's full official name.","title":"Name","type":"string"},"reason":{"description":"One or two sentences: why it fits, from what you found.","title":"Reason","type":"string"}},"required":["name","reason"],"title":"WebItem","type":"object"}},"properties":{"items":{"description":"The JSON array the system prompt asks for (up to 25, best first).","items":{"$ref":"#/$defs/WebItem"},"title":"Items","type":"array"},"searches":{"description":"Every web search query you ran, in order.","items":{"type":"string"},"title":"Searches","type":"array"},"urls":{"description":"Every URL you opened or whose search result you relied on.","items":{"type":"string"},"title":"Urls","type":"array"},"evidence":{"description":"Verbatim excerpts (snippets, page text) of the search results and pages you read that the ranking relies on; up to about 8000 characters.","title":"Evidence","type":"string"}},"required":["items","searches","urls","evidence"],"title":"WebAnswer","type":"object"}

## TASK task_id: heldout_web/339

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

### USER
Capital-stack slot: Guarantee / credit enhancement. Size: about USD 2.5 million. Country of the project: Pakistan.

## TASK task_id: heldout_web/180

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

### USER
Capital-stack slot: Guarantee / credit enhancement. Size: about USD 10.0 million. Country of the project: Thailand.

## TASK task_id: heldout_web/221

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

### USER
Capital-stack slot: Debt. Size: about USD 150.0 million. Country of the project: Vietnam.

## TASK task_id: heldout_web/269

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

### USER
Capital-stack slot: Debt. Size: about USD 39.0 million. Country of the project: Vietnam.

## TASK task_id: heldout_web/1077

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

### USER
Capital-stack slot: Senior debt. Size: about USD 30.0 million. Country of the project: Bangladesh.
