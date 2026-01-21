import os
from openai import OpenAI

# Initialize OpenAI client
# Assumes OPENAI_API_KEY is set in environment variables
_client = None

def get_openai_client() -> OpenAI:
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("Warning: OPENAI_API_KEY not set. LLM calls will fail.")
        _client = OpenAI(api_key=api_key)
    return _client

def generate_answer(query: str, context: str, context_metadata: dict = None) -> str:
    """
    Generate an answer using the LLM based on the provided context.
    
    Args:
        query: User's question
        context: Retrieved context from knowledge base
        context_metadata: Optional metadata about context quality
    
    Returns:
        Generated answer string
    """
    client = get_openai_client()
    
    system_prompt = (
        "You are a helpful AI assistant with access to a knowledge base. "
        "Answer questions based ONLY on the provided context below. "
        "If the context doesn't contain enough information to answer the question:\n"
        "1. Acknowledge the question politely\n"
        "2. Explain that the information isn't available in the current knowledge base\n"
        "3. If there's some related information in the context, share what you can\n"
        "4. Suggest what type of information would help answer their question\n\n"
        "Be conversational, helpful, and honest. Never invent or assume information not in the context."
    )
    
    # Handle empty or low-quality context
    if not context or (context_metadata and not context_metadata.get("has_any_context", False)):
        user_message = f"Question: {query}\n\nNote: No relevant information was found in the knowledge base."
    else:
        user_message = f"Context:\n{context}\n\nQuestion: {query}"
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo", # Or gpt-4o if available
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.0, # Low temperature for factual answers
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error calling LLM: {e}")
        return f"Error generating answer: {str(e)}"
