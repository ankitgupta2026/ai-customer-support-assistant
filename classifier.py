def classify_complaint(question):
    text=question.lower()
    for category,words in [('Refund',['refund','money back']),('Payment',['payment','transaction','deducted']),('Technical',['error','download','login','password','not working','hacked'])]:
        if any(w in text for w in words): return category
    return 'General'
def detect_priority(question):
    text=question.lower()
    if any(w in text for w in ['money deducted','payment deducted','fraud','unauthorized','hacked']): return 'High'
    if any(w in text for w in ['refund','failed','not working','unable','error']): return 'Medium'
    return 'Low'
