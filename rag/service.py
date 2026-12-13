from dataclasses import asdict


def answer_question(index, generator, question, limit=5):
    hits = index.search(question, limit)
    if not hits:
        return {"answer": "No matching evidence.", "citations": [], "mode": "abstain"}
    if generator is None:
        return {"answer": hits[0].text, "citations": [asdict(hits[0])], "mode": "extractive"}
    result = generator.answer(question, hits)
    if not isinstance(result, dict):
        raise ValueError("invalid generator output")
    answer, ids = result.get("answer"), result.get("citations")
    if not isinstance(answer, str) or not answer.strip() or not isinstance(ids, list):
        raise ValueError("invalid generator output")
    valid = {hit.id: hit for hit in hits}
    if any(type(i) is not int or i not in valid for i in ids):
        raise ValueError("unknown citation")
    if not ids:
        return {"answer": "Insufficient evidence.", "citations": [], "mode": "abstain"}
    return {"answer": answer, "citations": [asdict(valid[i]) for i in dict.fromkeys(ids)], "mode": "generated"}
