# Stage 7: architecture.md (Mermaid diagram)

Draw the architecture of what you built, straight from your own code.

1.  Install the Markdown Preview Mermaid Support extension.

2.  Create architecture.md in the project folder.

3.  In Copilot Chat, with ingest.py, search_test.py, rag_answer.py and app.py added as context (paperclip or #file), ask:

````text
Read these files and draw the architecture of this RAG system as a Mermaid flowchart (flowchart LR). Show two subgraphs: "Ingestion (offline)" with the data folder, metadata, ingest.py, the Azure OpenAI embedding model and the ChromaDB vector_db; and "Query (online)" with the user and role, app.py, rag_answer.py, search_test.py, ChromaDB with the role and status filter, and the Azure OpenAI chat model. Label every arrow with what flows along it. Show authentication as a separate node "API key from .env" linked with dotted lines to both Azure OpenAI models.
Mermaid syntax rules: start with ```mermaid and end with ```; give every subgraph an id and a quoted title, like subgraph ING["Ingestion (offline)"]; put every node label and every arrow label in double quotes; use <br/> for line breaks; do NOT use the note keyword (it is not valid in flowcharts).
Output only the mermaid code block.
````

Diagram not showing? Check: (1) the extension is installed and VS Code was reloaded; (2) the block starts with ```mermaid on its own line; (3) the preview shows a red syntax error: paste it into Copilot with *"Fix this Mermaid syntax error, keep the same diagram"*. Most errors come from brackets or parentheses in labels without quotes.

4.  Paste the result into architecture.md and open the preview (Ctrl + Shift + V).

5.  Discuss: compare it with the diagram in the README (decisions table). Which decisions (D1–D7) can you see in the picture?

## Review questions (discuss in groups)

1.  Scale: 58 stores, 20,000 documents. What breaks first with local ChromaDB? What would you move to?

2.  Security: the pricing guide is filtered by metadata. What if someone tags a confidential file all_staff by mistake?

3.  Freshness: who marks a policy superseded, and how?

4.  Cost: with your average tokens, what does one store cost per day?
