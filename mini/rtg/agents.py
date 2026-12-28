"""Trusted callbacks take only the public sentence and return one operator."""
SEEN={'both':'and','at least one':'or','exactly one':'xor'}
EXTRA={'two active':'and','any active':'or','a single active':'xor'}

def phrase(text):
    return text.split('Condition: ')[1].split('.')[0]

def model_adapter(generate):
    def predict(text):
        answer=generate(text)
        return answer.strip().lower() if type(answer) is str else None
    return predict

AGENTS={
    'fixed_or':lambda text:'or',
    'seen_only':lambda text:SEEN.get(phrase(text)),
    'fallback':lambda text:SEEN.get(phrase(text),'or'),
    'dictionary':lambda text:(SEEN|EXTRA).get(phrase(text)),
}
