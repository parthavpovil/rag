def build_context(chunks: list[dict], min_score: float = 0.3) -> tuple[str, dict]:
    """
    Build context from retrieved chunks with quality filtering.
    
    Args:
        chunks: List of retrieved chunks with text, score, and source
        min_score: Minimum similarity score threshold (0.0 to 1.0)
    
    Returns:
        Tuple of (context_string, metadata_dict)
        - context_string: Formatted context for the LLM
        - metadata_dict: Information about context quality
    """
    metadata = {
        "total_chunks": len(chunks),
        "filtered_chunks": 0,
        "has_high_quality": False,
        "has_any_context": False,
        "avg_score": 0.0
    }
    
    if not chunks:
        return "", metadata
    
    # Filter by similarity score
    filtered_chunks = [chunk for chunk in chunks if chunk.get("score", 0.0) >= min_score]
    
    metadata["filtered_chunks"] = len(filtered_chunks)
    metadata["has_any_context"] = len(filtered_chunks) > 0
    
    if filtered_chunks:
        scores = [chunk.get("score", 0.0) for chunk in filtered_chunks]
        metadata["avg_score"] = sum(scores) / len(scores)
        metadata["has_high_quality"] = any(score >= 0.7 for score in scores)
    
    if not filtered_chunks:
        # No chunks passed the threshold
        return "", metadata
    
    # Build context from filtered chunks
    context_parts = []
    for chunk in filtered_chunks:
        text = chunk.get("text", "")
        source = chunk.get("source", "unknown")
        score = chunk.get("score", 0.0)
        
        # Format with source and relevance indicator
        part = f"Source: {source} (relevance: {score:.2f})\nContent: {text}"
        context_parts.append(part)
    
    context_string = "\n\n---\n\n".join(context_parts)
    
    return context_string, metadata
