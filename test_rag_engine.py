import traceback

try:
    from rag_engine import SupportRAG

    print("Loading RAG Engine...")
    rag = SupportRAG()

    print("RAG Engine Loaded Successfully")

    question = "How can I download my notes?"

    print("\nQuestion:", question)

    print("\nTesting Retrieval...")
    sources = rag.retrieve(question)
    print(sources)

    print("\nTesting AI Response...")
    result = rag.ask(question)
    print(result)

except Exception:
    traceback.print_exc()