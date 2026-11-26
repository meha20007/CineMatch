import heapq

def top_k(items, k, key):
    """Return the k highest-scoring dictionaries using a min-heap."""
    if k<=0: return []
    heap=[]
    for index,item in enumerate(items):
        score=key(item)
        entry=(score,index,item)
        if len(heap)<k: heapq.heappush(heap,entry)
        elif score>heap[0][0]: heapq.heapreplace(heap,entry)
    return [entry[2] for entry in sorted(heap,reverse=True)]
